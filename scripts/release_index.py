"""完整快照先上传草稿并回读校验，再发布和清理旧版；最终只保留一个 Release。"""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlparse
from urllib.request import Request, urlopen

import access_report
import account_patrol as accounts
import cloud_audit as audit

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = {"main": "index.json", "extended": "extended.json", "mods": "mods.json"}
ASSETS = tuple(CHANNELS.values())
EVIDENCE = (
    *ASSETS, "sources.lock.json", "sources.zh.csv",
    "client-compatibility.zh.csv", "audit-status.json", "RESULTS.md",
    "CLIENT_RESULTS.md", "ACCOUNT_RESULTS.md", "ACCESS_RESULTS.md",
    "official-exclusions.json",
)


def gh(*args):
    result = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
    return result.stdout


def releases(repository):
    pages = json.loads(gh("api", "--paginate", "--slurp", f"repos/{repository}/releases"))
    return [release for page in pages for release in page]


def validate(root, check_latest=False):
    for name in EVIDENCE:
        if not audit.generated_path(root, name).is_file():
            raise ValueError(f"发布证据缺失：{name}")
    catalog = audit.validate_catalog(audit.load(root / "monitor/catalog.json"))
    items = {item["id"]: item for item in catalog["sources"]}
    community = audit.community_keys(items.values())
    state = audit.load(root / "data/audit-status.json")
    exclusions = audit.official_policy(root)
    assert state["officialExclusionsSha256"] == audit.sha(
        (root / "data/official-exclusions.json").read_bytes()), "官方排除集合哈希不匹配"
    assert state["officialBaselineKeys"] == len(exclusions["keys"])
    assert state["officialExcludedBuilds"] == sum(
        audit.excluded_official(item, exclusions, community) for item in items.values()), \
        "官方排除构建数与审阅清单不匹配"
    latest_exclusions = audit.refresh_official_policy(root) if check_latest else exclusions
    assert state["catalogSha256"] == audit.sha((root / "monitor/catalog.json").read_bytes())
    assert state["builds"] == len(items)
    clients = audit.load(root / "data/client-results.json")
    assert state["runUrl"] == clients["runUrl"] and state["cli"] == clients["cli"]
    records = {(r["id"], r["runtimeProfile"]): r for r in clients["records"]}
    expected = {(build_id, "venerax") for build_id in items}
    assert len(records) == len(clients["records"]) == len(expected) and set(records) == expected
    for record in records.values():
        audit.validate_client_record(record, items[record["id"]], {"cli": state["cli"]})
    subscriptions = {channel: audit.load(root / "subscriptions" / name)
                     for channel, name in CHANNELS.items()}
    entries = [entry for rows in subscriptions.values() for entry in rows]
    locks = audit.load(root / "data/sources.lock.json")
    note_config = audit.load(root / "monitor/source-notes.json")
    assert note_config["schemaVersion"] == 1 and isinstance(note_config["notes"], dict)
    assert set(note_config["notes"]) <= set(items)
    assert all(items[build_id].get("repository") in ("BB-CHICKEN/venera-jm", "laincat/vensrc")
               for build_id in note_config["notes"])
    evidence = audit.jm_records(root, items.values(), refresh=check_latest)
    note_config["jmEvidence"] = evidence
    assert not any(audit.excluded_wnacg(row) for row in entries + locks), "绅士漫画含其他来源"
    assert not any(audit.excluded_official(row, latest_exclusions, community)
                   for row in entries + locks), "订阅含官方原版或未高于官方版本的同 key 源"
    assert state["officialOverrides"] == sum(
        row["key"] in exclusions["versions"] and not audit.is_official_item(row)
        for row in locks), "社区升级源数量不匹配，官方原版不得计入"
    by_key = {row["key"]: row for row in locks}
    assert len(by_key) == len(locks) == len(entries) > 0
    assert {row["key"] for row in entries} == set(by_key), "订阅 key 重复或与锁定清单不一致"
    for channel, rows in subscriptions.items():
        assert state[channel] == len(rows)
        for entry in rows:
            assert set(entry) == {
                "name", "key", "version", "fileName", "url", "minAppVersion", "description",
            }, "公开订阅含白名单以外字段"
            locked = by_key[entry["key"]]
            item = items[locked["buildId"]]
            assert not audit.excluded_official(item, latest_exclusions, community), \
                "禁止收录不符合官方版本规则的构建"
            assert locked.get("officialOriginal", False) == audit.is_official_item(item), \
                "官方原版标记与审阅来源不匹配"
            if item["key"] in exclusions["versions"]:
                assert locked["officialVersion"] == exclusions["versions"][item["key"]]
            record = records[(item["id"], "venerax")]
            if item["key"] in exclusions["versions"]:
                assert record["source"]["version"] == item["version"], "CLI 实际版本与社区升级版不符"
            assert locked["runtimeProfile"] == "venerax" and locked["channel"] == channel
            assert locked["sha256"] == item["sha256"] == record["source"]["sourceSha256"]
            assert locked["checkedAt"] == state["checkedAt"]
            assert locked["cliCommit"] == state["cli"]["commit"]
            assert locked["status"] == record["source"]["status"] and audit.eligible_read(item, record["source"])
            assert record["source"]["key"] == item["key"]
            assert audit.channel_for(item, root) == channel, "订阅通道与审阅构建不一致"
            assert entry["description"] == audit.subscription_description(channel, item, note_config), "订阅描述与审阅文案不一致"
            if audit.reserved_jm(item):
                assert audit.author_jm(item) and locked["repository"] == audit.JM_REPO
                assert locked["authorNotesSha256"] == {
                    file: evidence[item["id"]][file]["sha256"] for file in ("index.json", "version.json")}
            if channel == "mods":
                assert locked["repository"] == item["repository"], "MOD 锁定仓库与固定来源不一致"
                assert locked["sourceNote"] == audit.source_annotation(item, note_config["notes"]), \
                    "MOD 锁定清单的来源备注与审阅记录不一致"
                assert all(entry[field] == record["source"].get(field) for field in ("name", "version")), \
                    "MOD 订阅显示名或版本与实际加载的源码声明不一致"
            for key, value in entry.items():
                assert locked[key] == value
            for key in ("key", "name", "version", "url", "minAppVersion", "fileName"):
                assert entry[key] == item[key]
            for key, value in item["sample"].items():
                assert locked["sample"][key] == value
    eligible = [item for item in items.values()
                if not audit.excluded_official(item, exclusions, community)
                and audit.eligible_read(item, records[(item["id"], "venerax")]["source"])]
    assert set(by_key) == {item["key"] for item in eligible}, "锁定清单与本轮通过核心阅读的 key 不一致"
    assert {entry["key"] for entry in subscriptions["mods"]} == {
        item["key"] for item in eligible if audit.channel_for(item, root) == "mods"
    }, "通过核心阅读的维护版必须优先进入 MOD 订阅"
    account = audit.load(root / "data/account-results.json")
    plan = accounts.validate_plan(audit.load(root / "monitor/accounts.json"), catalog)
    assert account["catalogSha256"] == state["catalogSha256"]
    assert account["accountPlanSha256"] == audit.sha((root / "monitor/accounts.json").read_bytes())
    assert account["runUrl"] == state["runUrl"]
    assert [(s["site"], s["key"]) for s in account["sites"]] == [
        (s["site"], s["key"]) for s in plan["sites"]]
    for site, expected_site in zip(account["sites"], plan["sites"], strict=True):
        assert len(site["records"]) <= 1
        for record in site["records"]:
            assert record["runtimeProfile"] == "venerax"
            assert record == accounts.sanitized(record), "账号结果含非公开字段"
            assert record["id"] == expected_site["buildId"]
            assert record["inputs"] == items[record["id"]]["sample"]
    access = audit.load(root / "data/access-results.json")
    assert access["catalogSha256"] == state["catalogSha256"]
    assert access["patrolRunUrl"] == state["runUrl"], "诊断与订阅不是同轮结果，暂不发布"
    assert access["diagnosticRunUrl"]
    assert access["cli"]["commit"] == state["cli"]["commit"]
    access_report.validate_rows(access["rows"])
    assert all(row["id"] in items for row in access["rows"])
    assert account["cli"]["commit"] == state["cli"]["commit"]
    return state, access


def subscription_table(title, entries, sources):
    lines = [
        f"## {title}（{len(entries)} 项）",
        "",
        "| 名称 | 版本 | 来源 |",
        "| --- | --- | --- |",
    ]
    for entry in entries:
        item = sources[entry["key"]]
        parsed = urlparse(item["url"])
        url_repository = "/".join(parsed.path.strip("/").split("/")[:2])
        assert parsed.hostname == "raw.githubusercontent.com"
        assert url_repository.casefold() == item["repository"].casefold(), \
            "订阅显示的来源仓库与固定源码地址不一致"
        assert (entry["name"], entry["version"], entry["url"]) == (
            item["name"], item["version"], item["url"])
        lines.append("| " + " | ".join(audit.text(value) for value in (
            entry["name"], entry["version"], item["repository"])) + " |")
    if not entries:
        lines.append("| 暂无符合条件的源 | — | — |")
    return "\n".join(lines)


def snapshot_checksums(directory):
    return "".join(f"{audit.sha((directory / name).read_bytes())}  {name}\n" for name in sorted(ASSETS))


def content_tag(checksums):
    return "rolling-" + audit.sha(checksums.encode("ascii"))[:16]


def stage(root, destination, repository, check_latest=False):
    state, access = validate(root, check_latest)
    destination.mkdir(parents=True)
    subscriptions = {channel: audit.load(root / "subscriptions" / name)
                     for channel, name in CHANNELS.items()}
    catalog = {item["id"]: item for item in audit.load(root / "monitor/catalog.json")["sources"]}
    locks = audit.load(root / "data/sources.lock.json")
    sources = {lock["key"]: catalog[lock["buildId"]] for lock in locks}
    assert set(sources) == {entry["key"] for rows in subscriptions.values() for entry in rows}
    for name in ASSETS:
        shutil.copyfile(audit.generated_path(root, name), destination / name)
    checksums = snapshot_checksums(destination)
    tag = content_tag(checksums)
    prefix = f"https://github.com/{repository}/releases/latest/download"
    notes = (
        "# Vensrc 最新订阅\n\n"
        f"内容标签：`{tag}`\n\n"
        f"巡检时间：{state['checkedAt']}（UTC）；已审阅构建 {state['builds']} 个。\n\n"
        f"主索引 **{state['main']}** 项；扩展索引 **{state['extended']}** 项；"
        f"MOD 索引 **{state['mods']}** 项。\n\n"
        f"官方版本基线 **{state['officialBaselineKeys']}** 个 key；"
        f"本次收录 **{state['officialOverrides']}** 个严格高于官方版本的社区替代源。"
        "官方原版仅在同一 key 没有社区构建时作为补充，并须通过相同阅读门槛；"
        "社区同版和低版继续排除。版本基线、上游提交和原始索引哈希见仓库 "
        f"[官方基线](https://github.com/{repository}/blob/main/data/official-exclusions.json)。\n\n"
        f"- [主订阅 index.json]({prefix}/index.json)：经审阅确认热度较高且核心阅读通过的原版。\n"
        f"- [扩展订阅 extended.json]({prefix}/extended.json)：其余核心阅读通过的原版。\n"
        f"- [MOD 订阅 mods.json]({prefix}/mods.json)：本仓库维护且核心阅读通过的修改版。\n"
        "\n"
        f"{subscription_table('主订阅', subscriptions['main'], sources)}\n\n"
        f"{subscription_table('扩展订阅', subscriptions['extended'], sources)}\n\n"
        f"{subscription_table('MOD 订阅', subscriptions['mods'], sources)}\n\n"
        "稳定订阅地址不随快照标签变化。先上传草稿并回读核验全部附件，发布后才清理旧版，"
        "最终只保留一个已发布 Release。\n\n"
        "附件严格只有三份订阅 JSON；中文报告与锁定清单保存在仓库 reports/、data/。"
        "JS 地址仍固定到已审阅的上游提交。"
        "不打包账号凭据、Cookie、Token、原始追踪、认证状态或漫画内容。\n\n"
        f"CLI：`{state['cli']['commit']}`（本轮巡检开始前获取的最新版本）。\n\n"
        f"[重点复测](https://github.com/{repository}/blob/main/reports/FOCUS_RESULTS.md) · "
        f"[VeneraX 巡检清单](https://github.com/{repository}/blob/main/reports/CLIENT_RESULTS.md) · "
        f"[账号登录结果](https://github.com/{repository}/blob/main/reports/ACCOUNT_RESULTS.md)\n\n"
        f"附件 SHA-256：\n\n```text\n{checksums}```\n\n"
        f"巡检 Actions：{state['runUrl']}\n\n诊断 Actions：{access['diagnosticRunUrl']}\n"
    )
    (destination / "release-notes.md").write_text(notes, encoding="utf-8", newline="\n")
    return tag


def verify(repository, tag, destination):
    with tempfile.TemporaryDirectory(prefix="vensrc-release-check-") as directory:
        gh("release", "download", tag, "--repo", repository, "--dir", directory)
        downloaded = Path(directory)
        assert {p.name for p in downloaded.iterdir()} == set(ASSETS), "远端附件缺失或多出未审阅文件"
        for name in ASSETS:
            assert audit.sha((downloaded / name).read_bytes()) == audit.sha(
                (destination / name).read_bytes()), f"远端附件哈希不匹配：{name}"


def verify_public(repository, destination):
    for name in ASSETS:
        request = Request(
            f"https://github.com/{repository}/releases/latest/download/{name}",
            headers={"User-Agent": "vensrc-release-check"})
        with urlopen(request, timeout=35) as response:
            assert response.status == 200
            assert audit.sha(response.read()) == audit.sha((destination / name).read_bytes())


def publish(repository, destination, tag, first_release_tag=""):
    latest = json.loads(gh("api", f"repos/{repository}/releases/latest"))
    if "mods.json" not in {asset["name"] for asset in latest["assets"]}:
        if (os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch"
                or os.environ.get("GITHUB_REF") != "refs/heads/main" or first_release_tag != tag):
            raise ValueError(f"首次发布 MOD 订阅须手动在 main 设置 first_release_tag={tag}")
        actor = os.environ["GITHUB_ACTOR"]
        if json.loads(gh("api", f"users/{actor}"))["type"] != "User":
            raise ValueError("首次发布 MOD 订阅须由用户手动确认")
    existing = releases(repository)
    current = next((r for r in existing if r["tag_name"] == tag), None)
    if current is None:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        gh("release", "create", tag, "--repo", repository, "--draft", "--target", commit,
           "--title", "Vensrc 最新订阅", "--notes-file", str(destination / "release-notes.md"))
    if current is None or current["draft"]:
        gh("release", "upload", tag, "--repo", repository, "--clobber",
           *[str(destination / name) for name in ASSETS])
    verify(repository, tag, destination)
    # 按标签校验附件后切换 Latest，再核对公开下载并清理旧版。切换后的失败不会自动回滚。
    gh("release", "edit", tag, "--repo", repository, "--draft=false", "--latest",
       "--notes-file", str(destination / "release-notes.md"))
    latest = json.loads(gh("api", f"repos/{repository}/releases/latest"))
    assert latest["tag_name"] == tag
    verify_public(repository, destination)
    for release in releases(repository):
        if not release["draft"] and release["tag_name"] != tag:
            gh("release", "delete", release["tag_name"], "--repo", repository,
               "--yes", "--cleanup-tag")
    published = [release for release in releases(repository) if not release["draft"]]
    assert [release["tag_name"] for release in published] == [tag]
    print(f"滚动 Release 发布完成：{tag}；{len(ASSETS)} 个附件，最终仅保留 1 个已发布 Release。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--first-release-tag", default="")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repository):
        raise ValueError("仓库名称不合法")
    release_tag = stage(ROOT, args.output.resolve(), args.repository, check_latest=args.publish)
    print(f"三份订阅快照已校验：{release_tag}。")
    if args.publish:
        publish(args.repository, args.output.resolve(), release_tag, args.first_release_tag)
