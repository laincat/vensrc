"""汇总固定的社区升级构建和三个自用仓库；账号结果必须匹配同轮、同构建。"""

import argparse
from pathlib import Path

import cloud_audit as audit
from account_patrol import has_venerax_scope, login_stage

ROOT = Path(__file__).resolve().parents[1]


def login_label(records, build_id):
    record = records.get(build_id)
    if record is None:
        return "未对该构建执行账号巡检"
    stage = login_stage(record["source"])
    stages = [stage] if stage else []
    if not stages:
        return "登录未执行"
    if all(s["status"] in ("passed", "recovered") for s in stages):
        return "通过"
    return "；".join(audit.LABELS.get(s["status"], s["status"]) +
                    ("／" + audit.CATEGORIES.get(s["category"], s["category"])
                     if s.get("category") else "") for s in stages)


def publish(root, destination=None):
    destination = root if destination is None else destination
    catalog = audit.validate_catalog(audit.load(root / "monitor/catalog.json"))
    config = audit.load(root / "monitor/focus.json")
    assert config["schemaVersion"] == 1
    items = {item["id"]: item for item in catalog["sources"]}
    assert len(set(config["buildIds"])) == len(config["buildIds"])
    assert set(config["buildIds"]) <= items.keys()
    clients = audit.load(destination / "data/client-results.json")
    accounts = audit.load(destination / "data/account-results.json")
    state = audit.load(destination / "data/audit-status.json")
    assert clients["runUrl"] == accounts["runUrl"] == state["runUrl"]
    assert clients["cli"]["commit"] == accounts["cli"]["commit"] == state["cli"]["commit"]
    assert accounts["catalogSha256"] == state["catalogSha256"] == audit.sha(
        (root / "monitor/catalog.json").read_bytes())
    assert all(set(payload["cli"]["clientProfiles"]) == {"venerax"} for payload in (state, clients))
    assert clients.get("clientRecords", []) == []
    assert all(r["runtimeProfile"] == "venerax" for r in clients["records"])
    assert has_venerax_scope(accounts), "账号产物必须仅包含 VeneraX 证据"
    records = {r["id"]: r for r in clients["records"]}
    assert len(records) == len(clients["records"]) and records.keys() == items.keys()
    account_records = [r for site in accounts["sites"] for r in site["records"]]
    auth = {r["id"]: r for r in account_records}
    assert len(auth) == len(account_records) and auth.keys() <= items.keys()
    locks = {r["buildId"]: r for r in audit.load(destination / "data/sources.lock.json")}
    assert all(r["runtimeProfile"] == "venerax" for r in locks.values())
    policy = audit.official_policy(root, snapshot=audit.load(destination / "data/official-exclusions.json"))
    lines = [
        "# 社区替代源与自用仓库重点复测", "",
        f"核验时间：{state['checkedAt']}（UTC）；CLI：`{state['cli']['commit']}`。",
        "表内“核心／整次”分别表示 VeneraX 阅读链路和报告总状态。登录只采用完全相同构建的独立账号任务证据。",
        "未执行、跳过、缺少凭据和未触发回调均不计通过。", "",
    ]

    def table(builds):
        lines.extend([
            "| key | 版本／官方基线 | 来源仓库 | 订阅 | VeneraX 核心／整次 | VeneraX 登录 |",
            "| --- | --- | --- | --- | --- | --- |",
        ])
        channels = {"main": "主订阅", "extended": "扩展订阅", "mods": "MOD 订阅"}
        for item in builds:
            source = records[item["id"]]["source"]
            result = ("通过" if audit.core(source) else "未通过") + "／" + audit.LABELS[source["status"]]
            locked = locks.get(item["id"])
            channel = channels[locked["channel"]] if locked else "未收录"
            lines.append("| " + " | ".join(audit.text(v) for v in (
                item["key"], item["version"] + "／" + policy["versions"].get(item["key"], "无"),
                item["repository"], channel, result, login_label(auth, item["id"]),
            )) + " |")
        lines.append("")

    lines += ["## 七个社区替代构建", "",
              "固定跟踪原先恢复的七个构建；本轮失败或未被选中时仍在此列出，不以其他版本替换证据。", ""]
    table([items[build_id] for build_id in config["buildIds"]])
    for repository in catalog["priorityRepositories"]:
        lines += [f"## {repository}", ""]
        table([item for item in items.values() if repository in item.get("trackedBy", [])])
    lines += [
        "## 完整证据", "",
        "- [VeneraX 客户端巡检](CLIENT_RESULTS.md)",
        "- [账号登录失败、未验证与跳过项](ACCOUNT_RESULTS.md)",
        "- [反爬与人工验证](ACCESS_RESULTS.md)",
        "- [源码哈希及固定样本](../data/sources.lock.json)",
        "- [全部已审阅构建](../monitor/catalog.json)", "",
        f"巡检 Actions：{state['runUrl']}", "",
    ]
    (destination / "reports").mkdir(parents=True, exist_ok=True)
    (destination / "reports/FOCUS_RESULTS.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(".work/candidate"))
    publish(ROOT, parser.parse_args().output)
