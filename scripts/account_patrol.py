"""按站点隔离账号巡检；公开产物只保留状态、固定样本和受信任的标识。"""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from datetime import datetime, timezone

import cloud_audit as audit
import account_relationship as evidence
import picacg_login_diagnostic as login_diagnostic

ROOT = Path(__file__).resolve().parents[1]


CLI_URL = 'https://github.com/Gandum2077/venera-patrol-cli.git'
DIAGNOSTIC_CLI = 'dd6ded39844e56902d3880b1fc1c201a6d1d1fda'
DIAGNOSTIC_SOURCE = 'a404719b7f3f338911dd0a8a77a73fc50c6aa22048cf6458413f7b5a5a9d152b'
STAGE_PATHS = set('''runtime.load source.load worker.start authentication.state configuration.apply
configuration.capabilities init settings category account.login account.logout account.reLogin
account.loginWithCookies.validate account.loginWithWebview.checkStatus account.loginWithWebview.onLoginSuccess
search.load search.loadNext categoryComics.load categoryComics.optionLoader categoryComics.ranking.load
categoryComics.ranking.loadWithNext comic.idMatch comic.likeComic comic.likeComment comic.loadChapterComments
comic.loadComments comic.loadEp comic.loadInfo comic.loadThumbnails comic.onClickTag comic.onImageLoad
comic.onThumbnailLoad comic.sendChapterComment comic.sendComment comic.archive.getArchives comic.archive.getDownloadUrl
comic.link.linkToId favorites.addFolder favorites.addOrDelFavorite favorites.deleteFolder favorites.loadComics
favorites.loadFolders favorites.loadNext image.decode image.download thumbnail.decode thumbnail.download other'''.split())


def public_stage(stage):
    path = stage['path']
    if path not in STAGE_PATHS and not re.fullmatch(r'explore\[[0-9]{1,2}\]\.load(?:Next)?', path):
        path = 'other'
    result = {'path': path, 'status': stage['status'] if stage['status'] in audit.LABELS else 'failed'}
    if 'category' in stage:
        result['category'] = stage['category'] if stage['category'] in audit.CATEGORIES else 'other'
    if type(stage.get('durationMs')) is int and 0 <= stage['durationMs'] <= 200000:
        result['durationMs'] = stage['durationMs']
    if (result['status'] == 'failed' and result.get('category') in ('auth_required', 'config_error')
            and (stage.get('reason') == 'Not logged in' or stage.get('loginRequired') is True)):
        result['loginRequired'] = True
    return result


def sanitized(record):
    """不发布源返回值、异常文本、网络追踪或账号状态。"""
    return {
        "id": record["id"], "runtimeProfile": record["runtimeProfile"],
        "inputs": record["inputs"],
        **({'readingReceipt': evidence.clean_receipt(record['readingReceipt'])}
           if 'readingReceipt' in record else {}),
        **({'loginDiagnostic': login_diagnostic.clean(record['loginDiagnostic'])}
           if isinstance(record.get('loginDiagnostic'), dict) and login_diagnostic.login_stage(record) else {}),
        "source": {
            "key": record["source"]["key"],
            "sourceSha256": record["source"].get("sourceSha256"),
            **({'version': record['source']['version']} if 'version' in record['source'] else {}),
            "status": record["source"]["status"] if record['source']['status'] in audit.LABELS else 'failed',
            "stages": [public_stage(stage) for stage in record['source']['stages']],
        },
    }


def validate_plan(plan, catalog):
    assert plan["schemaVersion"] == 1
    items = {i["id"]: i for i in catalog["sources"]}
    seen = set()
    for site in plan["sites"]:
        assert re.fullmatch(r"PATROL_AUTH_[A-Z0-9_]+", site["secret"])
        assert site["secret"] not in seen
        seen.add(site["secret"])
        if site.get("buildId"):
            item = items[site["buildId"]]
            assert item["key"] == site["key"]
            assert item["runtimeProfile"] == "venerax"
            assert site["loginReviewed"] is True
        if "credentialKey" in site:
            # 站点改名后可以继续沿用旧 Secret 里的凭据；口令本身由 Actions Secret 保存，不写入仓库。
            assert re.fullmatch(r"[\w.-]{1,120}", site["credentialKey"])
            assert site.get("buildId")
        assert site.get("authMode", "password") in ("password", "browser_cookie")
        if site.get("authMode") == "browser_cookie":
            assert site.get("buildId") and site["key"] == "wnacg"
    return plan


def credentials_from_secret(secret, site):
    """按本站授权契约解析 Secret；`credentialKey` 允许站点 key 改名后继续沿用旧凭据。"""
    payload = json.loads(secret)
    expected = site.get("credentialKey", site["key"])
    assert set(payload) == {expected}
    assert set(payload[expected]) == {"credentials"}
    credentials = payload[expected]["credentials"]
    assert set(credentials) == {"username", "password"}
    assert all(isinstance(v, str) and v for v in credentials.values())
    return credentials


def login_stage(source):
    stages = [stage for stage in source["stages"] if stage["path"] in (
        "account.login", "account.loginWithCookies.validate", "account.loginWithWebview.checkStatus")]
    return next((stage for stage in stages if stage["status"] == "failed"),
                next((stage for stage in stages if stage["status"] not in ("passed", "recovered")),
                     stages[0] if stages else {}))


def has_venerax_scope(payload):
    return set(payload['cli']['clientProfiles']) == {'venerax'} and all(
        [record['runtimeProfile'] for record in site.get(field, [])] in ([], ['venerax'])
        for site in payload['sites'] for field in ('records', 'anonymousRecords')
    )


def render(payload, destination):
    assert has_venerax_scope(payload), '账号产物必须仅包含 VeneraX 证据'
    (destination / "reports").mkdir(parents=True, exist_ok=True)
    destination.mkdir(parents=True, exist_ok=True)
    audit.save(destination / "data/account-results.json", payload)
    lines = [
        "# 隔离账号巡检结果", "",
        f"核验时间：{payload['checkedAt']}（UTC）。",
        f"最新 CLI 提交：`{payload['cli']['commit']}`。",
        "每个源只接收本站凭据；在 VeneraX 中使用已审阅的固定源码及样本。",
        "不发布用户名、密码、Cookie、Token、收藏内容、异常原文或原始追踪。",
        "登录通过表示源登录接口满足本次契约；阅读链路独立判断，不代替匿名订阅的收录结果。",
        "没有接入账号 Secret 的源、无登录接口的源及未登记站点均如实标记。",
        "绅士漫画只测试 Cookie 登录接口的缺凭据处理；本站密码不再注入，"
        "本人在客户端导入会话并完成会员页校验前，登录保持未验证。",
        "不启用签到、评论、点赞、收藏增删和设置按钮等写操作；不保存跨次会话。", "",
        "跳过和未执行不计入登录、核心阅读或整次通过。登录拒绝不等同于密码错误。", "",
        "## 登录失败项", "",
    ]
    login_failures = []
    login_unverified = []
    for entry in payload["sites"]:
        if not entry.get("records"):
            login_unverified.append(f"- {audit.text(entry['site'])}（`{audit.text(entry['key'])}`）：{audit.text(entry['note'])}。")
        for record in entry.get("records", []):
            login = login_stage(record["source"])
            label = f"{audit.text(entry['site'])}／{record['runtimeProfile']}"
            if login.get("status") == "failed":
                category = audit.CATEGORIES.get(login.get("category"), login.get("category", "未分类"))
                login_failures.append(f"- {label}：登录失败，{audit.text(category)}；需核对账号状态、权限及访问限制。")
            elif login.get("status") not in ("passed", "recovered"):
                login_unverified.append(f"- {label}：登录{audit.LABELS.get(login.get('status'), '未执行')}，不计通过。")
    lines += login_failures or ["本轮没有已执行且失败的登录接口；未执行项另列。"]
    notes = [f"- {audit.text(e['site'])}：{audit.text(e['note'])}"
             for e in payload["sites"] if e.get("records") and e.get("note")]
    if notes:
        lines += ["", "## 已核对的登录流程差异", "", *notes]
    lines += ["", "## 登录未验证／跳过项", ""]
    lines += login_unverified or ["无。"]
    lines += [
        "", "## 全部账号结果", "",
        "| 站点 | key | 环境 | 登录 | 核心阅读 | 整次 | 全部失败阶段及类别 | 跳过阶段数 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for entry in payload["sites"]:
        if not entry.get("records"):
            lines.append("| " + " | ".join(audit.text(v) for v in (
                entry["site"], entry["key"], "—", entry["note"], "未测试", "跳过", "", "未执行")) + " |")
        for record in entry.get("records", []):
            source = record["source"]
            login = login_stage(source)
            failures = [
                f"{s['path']}：{audit.CATEGORIES.get(s.get('category'), s.get('category', '未分类'))}"
                for s in source["stages"] if s["status"] == "failed"
            ]
            lines.append("| " + " | ".join(audit.text(v) for v in (
                entry["site"], entry["key"], record["runtimeProfile"],
                audit.LABELS.get(login.get("status"), "未执行"),
                "通过" if audit.core(source) else "未通过", audit.LABELS[source["status"]],
                "；".join(failures) or "无失败", sum(s["status"] == "skipped" for s in source["stages"]))) + " |")
    lines += ["", "固定源码哈希、客户端提交、依赖锁和样本输入见 ../data/account-results.json。",
              f"Actions：{payload.get('runUrl', '')}", ""]
    (destination / "reports/ACCOUNT_RESULTS.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def setup_diagnostic(work):
    work.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as directory:
        audit.run('git', 'init', '--bare', directory)
        audit.run('git', '-C', directory, 'fetch', '--depth=1', CLI_URL, DIAGNOSTIC_CLI)
        audit.run('git', '-C', directory, 'update-ref', 'HEAD', DIAGNOSTIC_CLI)
        # setup-cli checks HEAD on both sides of the clone. Resolve both to this verified object.
        environment = dict(os.environ, GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0=
                           'url.' + Path(directory).as_uri() + '.insteadOf', GIT_CONFIG_VALUE_0=CLI_URL)
        subprocess.run(['python3', str(ROOT / 'scripts/cloud_audit.py'), 'setup-cli', '--work', str(work)],
                       check=True, env=environment)


def patrol(work, phase=None):
    catalog = audit.validate_catalog(audit.load(ROOT / "monitor/catalog.json"))
    plan = validate_plan(audit.load(ROOT / "monitor/accounts.json"), catalog)
    metadata = audit.load(work / "cli.json")
    if os.environ.get('GITHUB_REF') != 'refs/heads/main':
        raise ValueError('账号巡检仅限 main')
    assert set(metadata['clientProfiles']) == {'venerax'}
    if phase:
        profile = metadata['clientProfiles']['venerax']
        assert metadata['commit'] == DIAGNOSTIC_CLI and profile['version'] == '3.0.8-beta.1'
        assert profile['commit'] == '786f1d8538d1a481f918ade9a548f80c7e92c508'
        assert profile['files']['assets/init.js'] == 'c1dd57f319b77ca2e32cd12a7b18b4acf1f460859a9dc15117ebf211f298b438'
    engine = work / 'account-engine.js'
    engine.write_text(evidence.instrument((work / 'latest-cli/src/engine.js').read_text(encoding='utf-8')),
                      encoding='utf-8', newline='\n')
    items = {i["id"]: i for i in catalog["sources"]}
    payload = {
        "schemaVersion": 1, "checkedAt": datetime.now(timezone.utc).isoformat(),
        "cli": metadata, "catalogSha256": audit.sha((ROOT / "monitor/catalog.json").read_bytes()),
        "accountPlanSha256": audit.sha((ROOT / "monitor/accounts.json").read_bytes()),
        "runUrl": os.environ['AUDIT_RUN_URL'], 'runAttempt': os.environ['GITHUB_RUN_ATTEMPT'],
        'ref': os.environ['GITHUB_REF'], "sites": [],
    }
    sites = plan['sites']
    if phase:
        site, = (entry for entry in sites if entry['key'] == 'picacg')
        assert site['buildId'] == DIAGNOSTIC_SOURCE and site['secret'] == 'PATROL_AUTH_PICACG'
        assert site.get('authMode', 'password') == 'password' and site.get('credentialKey', 'picacg') == 'picacg'
        sites = [site]
    baseline = work / 'anonymous.json'
    if phase == 'authenticated':
        previous = audit.load(baseline)
        for key in ('ref', 'runUrl', 'runAttempt', 'cli', 'catalogSha256', 'accountPlanSha256'):
            assert previous[key] == payload[key]
        anonymous_site, = previous['sites']
        anonymous_record, = anonymous_site['records']
        assert anonymous_site['key'] == sites[0]['key'] and anonymous_record == sanitized(anonymous_record)
        assert anonymous_record['id'] == DIAGNOSTIC_SOURCE and anonymous_record['runtimeProfile'] == 'venerax'
    for site in sites:
        entry = {"site": site["site"], "key": site["key"], "note": site.get("note", ""), "records": []}
        payload["sites"].append(entry)
        if not site.get("buildId"):
            continue
        browser_cookie = site.get("authMode") == "browser_cookie"
        anonymous = phase == 'anonymous' or browser_cookie
        secret = '' if anonymous else os.environ.get(site['secret'], '')
        if phase == 'authenticated' and not secret:
            raise ValueError('缺少本站 Secret')
        if not anonymous and not secret:
            entry["note"] = "未配置本站 Secret"
            continue
        # 错误信息不能包含 Secret 本身或解析异常中的片段。
        if not anonymous:
            try:
                credentials = credentials_from_secret(secret, site)
            except Exception:
                raise ValueError(f"{site['secret']} 格式不符合本站授权契约") from None
            expected = site.get("credentialKey", site["key"])
            if expected != site["key"]:
                # 源码 key 改过，但 Secret 里的键名还是旧的：按当前 key 重新封装后交给巡检容器。
                secret = json.dumps({site["key"]: {"credentials": credentials}}, ensure_ascii=False)
        item = items[site["buildId"]]
        data = audit.request(item["url"])
        if audit.sha(data) != item["sha256"]:
            raise ValueError("账号源源码哈希不匹配，停止执行")
        if not phase and audit.run('git', 'ls-remote', CLI_URL, 'HEAD', capture_output=True,
                                   text=True).stdout.split()[0] != metadata['commit']:
            raise ValueError("本站巡检前 CLI 已更新，停止并重新获取最新版本")
        with tempfile.TemporaryDirectory(prefix="account-", dir=work) as private:
            private = Path(private)
            (private / "source.js").write_bytes(data)
            audit.save(private / "index.json", [{"key": item["key"], "fileName": "/private/source.js"}])
            audit.save(private / "config.json", {
                "version": 1, "configPaths": ["/private/index.json"], "output": "/private/reports",
                "defaults": {**audit.POLICY, "concurrency": 1, "sourceTimeoutMs": 120000},
                "sources": {item["key"]: {
                    **({"auth": site["key"]} if secret else {}),
                    "inputs": item["sample"], "settings": item.get("settings", {}),
                    'allowMutations': False,
                }},
            })
            mounts = []
            if secret and login_diagnostic.eligible(item, site, 'venerax'):
                observer = private / 'account-observer.js'
                try:
                    original = (work / 'latest-cli/src/observer.js').read_text(encoding='utf-8')
                    observer.write_text(login_diagnostic.instrument(original), encoding='utf-8', newline='\n')
                except (OSError, ValueError):
                    # An unknown CLI layout affects only this optional diagnostic.
                    pass
                else:
                    mounts = ['--mount', f'type=bind,source={observer},target=/opt/patrol/src/observer.js,readonly']
            environment = {k: v for k, v in os.environ.items()
                           if not k.startswith("PATROL_AUTH") and k not in ("GH_TOKEN", "GITHUB_TOKEN")}
            if secret:
                environment["PATROL_AUTH"] = secret
            command = [
                "docker", "run", "--rm", "--read-only", "--cap-drop=ALL",
                "--security-opt=no-new-privileges", "--pids-limit=256", "--memory=3g", "--cpus=2",
                "--user", f"{os.getuid()}:{os.getgid()}", "--env", "HOME=/tmp",
                *(["--env", "PATROL_AUTH"] if secret else []),
                "--env", "VENERA_CLIENT_PROFILE=venerax",
                '--env', 'PATROL_WORKER=/usr/local/bin/patrol-worker',
                '--mount', f'type=bind,source={engine},target=/opt/patrol/src/engine.js,readonly',
                *mounts,
                "--tmpfs", "/tmp:rw,noexec,nosuid,size=1024m",
                "--mount", f"type=bind,source={private},target=/private",
                "--mount", f"type=bind,source={private / 'source.js'},target=/private/source.js,readonly",
                metadata["image"], "check-all", "--config", "/private/config.json", "--no-env",
            ]
            # 社区代码的 stdout/stderr 可能包含私密数据，绝不转发给 Actions 日志。
            result = subprocess.run(command, env=environment, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, timeout=200, check=False)
            if result.returncode not in (0, 1):
                raise ValueError("隔离账号巡检进程异常；原始输出已隐藏")
            reports = list((private / "reports").glob("*/report.json"))
            if len(reports) != 1:
                raise ValueError("隔离账号巡检未生成唯一报告；原始输出已隐藏")
            report = audit.load(reports[0])
            assert report["schemaVersion"] == 1 and len(report["sources"]) == 1
            source = report["sources"][0]
            assert source["key"] == item["key"]
            if source.get('sourceSha256') or audit.core(source):
                assert source['sourceSha256'] == item['sha256'] and source['version'] == item['version']
            else:
                assert 'version' not in source
            record = {"id": item["id"], "runtimeProfile": "venerax",
                      "inputs": item["sample"], "source": source}
            audit.validate_client_record(record, item, {"cli": metadata})
            trace = reports[0].parent / ("0-" + item['key'] + '.trace.jsonl')
            record['readingReceipt'] = evidence.relationship(source, trace, bool(secret))
            if mounts and (diagnostic := login_diagnostic.from_trace(record, trace)) is not None:
                record['loginDiagnostic'] = diagnostic
            entry["records"].append(sanitized(record))
        print(f"账号巡检完成：{site['site']}／venerax；私有运行目录已清理。", flush=True)
    payload["checkedAt"] = datetime.now(timezone.utc).isoformat()
    if phase:
        assert len(payload['sites']) == len(payload['sites'][0]['records']) == 1
        if phase == 'anonymous':
            audit.save(baseline, payload)
            return
        payload['anonymousCheckedAt'] = previous['checkedAt']
        payload['sites'][0]['anonymousRecords'] = [anonymous_record]
        audit.save(work / 'account-artifact/data/account-results.json', payload)
        return
    render(payload, work / "account-artifact")


def publish(path, destination=None):
    payload = audit.load(path)
    catalog = audit.validate_catalog(audit.load(ROOT / "monitor/catalog.json"))
    plan = validate_plan(audit.load(ROOT / "monitor/accounts.json"), catalog)
    assert payload["schemaVersion"] == 1
    assert payload['ref'] == os.environ['GITHUB_REF'] == 'refs/heads/main'
    assert payload['runAttempt'] == os.environ['GITHUB_RUN_ATTEMPT']
    assert payload['runUrl'] == os.environ['AUDIT_RUN_URL']
    assert payload["catalogSha256"] == audit.sha((ROOT / "monitor/catalog.json").read_bytes())
    assert payload["accountPlanSha256"] == audit.sha((ROOT / "monitor/accounts.json").read_bytes())
    assert [(e["site"], e["key"]) for e in payload["sites"]] == [
        (s["site"], s["key"]) for s in plan["sites"]]
    items = {i["id"]: i for i in catalog["sources"]}
    for site, expected in zip(payload["sites"], plan["sites"], strict=True):
        assert set(site) == {'site', 'key', 'note', 'records'}
        assert site['note'] in (expected.get('note', ''), '未配置本站 Secret')
        for record in site['records']:
            item = items[expected['buildId']]
            assert record['id'] == item['id'] and record['inputs'] == item['sample']
            assert record['source']['key'] == item['key']
            assert record['source']['sourceSha256'] in (None, item['sha256'])
            assert record['source'].get('version') in (None, item['version'])
            assert record == sanitized(record), '账号产物包含未允许字段'
    render(payload, ROOT if destination is None else destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=['patrol', 'publish', 'setup-diagnostic', 'anonymous', 'authenticated'])
    parser.add_argument("--work", type=Path)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path, default=Path(".work/candidate"))
    args = parser.parse_args()
    if args.command == "patrol":
        patrol(args.work.resolve())
    elif args.command == 'setup-diagnostic':
        setup_diagnostic(args.work.resolve())
    elif args.command in ('anonymous', 'authenticated'):
        patrol(args.work.resolve(), args.command)
    else:
        publish(args.input, args.output)
