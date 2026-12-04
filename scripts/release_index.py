"""完整快照先上传草稿并回读校验，再发布和清理旧版；最终只保留一个 Release。"""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlparse
from urllib.request import Request, urlopen

import account_evidence
import account_patrol as accounts
import cloud_audit as audit

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = (
    "index.json", "extended.json", "sources.lock.json", "sources.zh.csv",
    "client-compatibility.zh.csv", "audit-status.json", "RESULTS.md",
    "CLIENT_RESULTS.md", "ACCOUNT_RESULTS.md", "ACCESS_RESULTS.md",
    "official-exclusions.json",
)
ASSETS = ("index.json", "extended.json")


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
    assert set(state["cli"]["clientProfiles"]) == {"venerax"}
    assert clients.get("clientRecords", []) == []
    assert all(r["runtimeProfile"] == "venerax" for r in clients["records"])
    records = {r["id"]: r for r in clients["records"]}
    assert len(records) == len(clients["records"]) and records.keys() == items.keys()
    for record in records.values():
        audit.validate_client_record(record, items[record["id"]], {"cli": state["cli"]}, root=root)
    main, extended = audit.load(root / "subscriptions/index.json"), audit.load(root / "subscriptions/extended.json")
    mods_path = audit.generated_path(root, "mods.json")
    mods = audit.load(mods_path) if mods_path.is_file() else []
    entries_by_channel = {"main": main, "extended": extended, "mods": mods}
    all_entries = main + extended + mods
    locks = audit.load(root / "data/sources.lock.json")
    account = audit.load(root / "data/account-results.json")
    assert accounts.has_venerax_scope(account), "账号产物必须仅包含 VeneraX 证据"
    note_config = audit.load(root / "monitor/source-notes.json")
    assert note_config["schemaVersion"] == 1 and isinstance(note_config["notes"], dict)
    assert set(note_config["notes"]) <= set(items)
    assert all(items[build_id].get("repository") in ("BB-CHICKEN/venera-jm", "laincat/vensrc")
               for build_id in note_config["notes"])
    jm_evidence = audit.jm_records(root, items.values(), refresh=check_latest)
    assert not any(audit.excluded_wnacg(row) for row in all_entries + locks), "绅士漫画含其他来源"
    assert not any(audit.excluded_official(row, latest_exclusions, community)
                   for row in all_entries + locks), "订阅含官方原版或未高于官方版本的同 key 源"
    assert state["officialOverrides"] == sum(
        row["key"] in exclusions["versions"] and not audit.is_official_item(row)
        for row in locks), "社区升级源数量不匹配，官方原版不得计入"
    by_key = {row["key"]: row for row in locks}
    assert len(by_key) == len(locks) == len(all_entries) > 0
    assert len({row["key"] for row in all_entries}) == len(locks)
    assert all(state.get(channel, 0) == len(entries) for channel, entries in entries_by_channel.items())
    for channel, entries in entries_by_channel.items():
        for entry in entries:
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
            assert not audit.excluded_jm(item), "jm 只允许指定作者的固定源码"
            author_jm = audit.author_jm(item)
            description = audit.source_annotation(item, note_config["notes"], jm_evidence)
            if author_jm:
                assert locked["repository"] == audit.JM_REPO
                assert locked["authorNotesSha256"] == {
                    file: jm_evidence[item["id"]][file]["sha256"] for file in audit.JM_DOCUMENTS}
            record = records[item["id"]]
            if author_jm or item["key"] in exclusions["versions"]:
                assert record["source"]["version"] == item["version"], "CLI 实际版本与社区升级版不符"
            assert locked["runtimeProfile"] == "venerax" and locked["channel"] == channel
            assert locked["sha256"] == item["sha256"] == record["source"]["sourceSha256"]
            assert locked["checkedAt"] == state["checkedAt"]
            assert locked["cliCommit"] == state["cli"]["commit"]
            assert locked["status"] == record["source"]["status"]
            if "readingProof" in locked:
                assert clients.get("checkedAt") == state["checkedAt"] and clients.get("runAttempt") == state.get("runAttempt")
                proof = account_evidence.proof(root, catalog, state, account, item, record)
                assert proof and locked["readingProof"] == proof and channel == proof["channel"]
                assert not audit.core(record["source"])
                assert locked["sample"] == item["sample"]
                if not author_jm:
                    description = account_evidence.description(root, item, note_config["notes"], channel)
                for candidate in items.values():
                    if (candidate["key"] != item["key"] or candidate["id"] == item["id"]
                            or audit.excluded_jm(candidate)):
                        continue
                    other = records[candidate["id"]]["source"]
                    assert (audit.subscription_score(candidate, other, audit.excluded_official(
                        candidate, latest_exclusions, community), False)
                        <= audit.subscription_score(item, record["source"], False, True)), "已有更优的匿名构建"
            else:
                assert channel in ("main", "extended") and audit.core(record["source"])
                assert (locked["status"] == "passed") == (channel == "main")
            assert entry["description"] == description
            for key, value in entry.items():
                assert locked[key] == value
            for key in ("key", "name", "version", "url", "minAppVersion", "fileName"):
                assert entry[key] == item[key]
            for key, value in item["sample"].items():
                assert locked["sample"][key] == value
    plan = accounts.validate_plan(audit.load(root / "monitor/accounts.json"), catalog)
    assert account["catalogSha256"] == state["catalogSha256"]
    assert account["accountPlanSha256"] == audit.sha((root / "monitor/accounts.json").read_bytes())
    assert account["runUrl"] == state["runUrl"]
    assert [(s["site"], s["key"]) for s in account["sites"]] == [
        (s["site"], s["key"]) for s in plan["sites"]]
    for site, expected_site in zip(account["sites"], plan["sites"], strict=True):
        assert "anonymousRecords" not in site
        for record in site["records"]:
            assert record == accounts.sanitized(record), "账号结果含非公开字段"
            assert record["id"] == expected_site["buildId"]
            assert record["inputs"] == items[record["id"]]["sample"]
    access = audit.load(root / "data/access-results.json")
    assert access["catalogSha256"] == state["catalogSha256"]
    assert access["patrolRunUrl"] == state["runUrl"], "诊断与订阅不是同轮结果，暂不发布"
    assert access["diagnosticRunUrl"]
    assert set(access["cli"]["clientProfiles"]) == {"venerax"}
    assert all(row["runtimeProfile"] == "venerax" for row in access["rows"])
    assert access["cli"]["commit"] == state["cli"]["commit"]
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
            entry["name"] + ("（需登录）" if entry.get("description", "").endswith("；需登录") else ""),
            entry["version"], item["repository"])) + " |")
    if not entries:
        lines.append("| 暂无符合条件的源 | — | — |")
    return "\n".join(lines)


def stage(root, destination, repository, check_latest=False):
    state, access = validate(root, check_latest)
    locks = audit.load(root / "data/sources.lock.json")
    if any("readingProof" in lock for lock in locks):
        import publish_approved as frozen
        import stage_account_delta as overlay

        baseline = {name: (root / frozen.BATCH / name).read_bytes() for name in frozen.ASSETS}
        account = audit.load(root / "data/account-results.json")
        clients = audit.load(root / "data/client-results.json")
        patrol = {**state, "records": clients["records"]}
        files, report = overlay.stage(root, baseline, account, patrol)
        expected = {lock["key"]: overlay.CHANNELS[lock["channel"]] for lock in locks
                    if "readingProof" in lock and not audit.reserved_jm(lock)}
        assert {key: change["after"] for key, change in report["changes"].items()} == expected
        overlay.write_stage(destination, files, report)
        return report["tag"]
    destination.mkdir(parents=True)
    main = audit.load(root / "subscriptions/index.json")
    extended = audit.load(root / "subscriptions/extended.json")
    catalog = {item["id"]: item for item in audit.load(root / "monitor/catalog.json")["sources"]}
    sources = {lock["key"]: catalog[lock["buildId"]] for lock in locks}
    assert set(sources) == {entry["key"] for entry in main + extended}
    for name in ASSETS:
        shutil.copyfile(audit.generated_path(root, name), destination / name)
    checksums = "".join(
        f"{audit.sha((destination / name).read_bytes())}  {name}\n"
        for name in sorted(ASSETS))
    tag = "rolling-" + audit.sha(checksums.encode("ascii"))[:16]
    prefix = f"https://github.com/{repository}/releases/latest/download"
    notes = (
        "# Vensrc 最新订阅\n\n"
        f"巡检时间：{state['checkedAt']}（UTC）；已审阅构建 {state['builds']} 个。\n\n"
        f"主索引 **{state['main']}** 项；扩展索引 **{state['extended']}** 项。\n\n"
        f"官方版本基线 **{state['officialBaselineKeys']}** 个 key；"
        f"本次收录 **{state['officialOverrides']}** 个严格高于官方版本的社区替代源。"
        "官方原版仅在同一 key 没有社区构建时作为补充，并须通过相同阅读门槛；"
        "社区同版和低版继续排除。版本基线、上游提交和原始索引哈希见仓库 "
        f"[官方基线](https://github.com/{repository}/blob/main/data/official-exclusions.json)。\n\n"
        f"- [主订阅 index.json]({prefix}/index.json)：核心阅读及整次执行通过。\n"
        f"- [扩展订阅 extended.json]({prefix}/extended.json)：核心阅读通过，其他能力可能受限。\n"
        "\n"
        f"{subscription_table('主订阅', main, sources)}\n\n"
        f"{subscription_table('扩展订阅', extended, sources)}\n\n"
        "稳定订阅地址不随快照标签变化。先上传草稿并回读核验全部附件，发布后才清理旧版，"
        "最终只保留一个 Release。\n\n"
        "附件严格只有主订阅和扩展订阅两个 JSON；中文报告与锁定清单保存在仓库 reports/、data/。"
        "JS 地址仍固定到已审阅的上游提交。"
        "不打包账号凭据、Cookie、Token、原始追踪、认证状态或漫画内容。\n\n"
        f"CLI：`{state['cli']['commit']}`（本轮巡检开始前获取的最新版本）。\n\n"
        f"[重点复测](https://github.com/{repository}/blob/main/reports/FOCUS_RESULTS.md) · "
        f"[VeneraX 客户端清单](https://github.com/{repository}/blob/main/reports/CLIENT_RESULTS.md) · "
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
    for name in ("index.json", "extended.json"):
        request = Request(
            f"https://github.com/{repository}/releases/latest/download/{name}",
            headers={"User-Agent": "vensrc-release-check"})
        with urlopen(request, timeout=35) as response:
            assert response.status == 200
            assert audit.sha(response.read()) == audit.sha((destination / name).read_bytes())


def publish(repository, destination, tag):
    if (destination / "mods.json").exists() or (destination / "stage-report.json").exists():
        raise ValueError("三索引订阅必须通过已批准的发布入口")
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
        if release["tag_name"] != tag:
            gh("release", "delete", release["tag_name"], "--repo", repository,
               "--yes", "--cleanup-tag")
    remaining = releases(repository)
    assert len(remaining) == 1 and remaining[0]["tag_name"] == tag
    print(f"滚动 Release 发布完成：{tag}；{len(ASSETS)} 个附件，最终仅保留 1 个 Release。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repository):
        raise ValueError("仓库名称不合法")
    if args.publish:
        parser.error("旧双索引发布入口已停用，请从 main 手动发布已批准的三附件快照")
    release_tag = stage(ROOT, args.output.resolve(), args.repository)
    print(f"订阅快照已校验：{release_tag}。")
