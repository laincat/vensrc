import copy
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import access_report as access
import account_patrol as accounts
import cloud_audit as audit
import release_index as release


def fixture(root, repository="example/source", official_version=None):
    item = {
        "id": "a" * 64, "sha256": "a" * 64, "key": "fixture", "name": "测试源",
        "url": f"https://raw.githubusercontent.com/{repository}/" + "b" * 40 + "/fixture.js",
        "repository": repository,
        "version": "1.0.0", "fileName": "fixture.js", "minAppVersion": "1.0.0",
        "sample": {"comicId": "1", "epId": "2", "keyword": "测试"},
        "runtimeProfile": "venerax", "verifyProfiles": [],
    }
    catalog = {"schemaVersion": 1, "priorityRepositories": [], "sources": [item]}
    audit.save(root / "monitor/catalog.json", catalog)
    audit.save(root / "monitor/accounts.json", {"schemaVersion": 1, "sites": []})
    audit.save(root / "monitor/source-notes.json", {"schemaVersion": 1, "notes": {}})
    exclusions = audit.load(audit.ROOT / "monitor/official-keys.json")
    if official_version is not None:
        exclusions["keys"] = sorted(exclusions["keys"] + [item["key"]])
        exclusions["versions"][item["key"]] = official_version
    audit.save(root / "monitor/official-keys.json", exclusions)
    audit.save(root / "data/official-exclusions.json", exclusions)
    runtime_stage, client_cli = audit.client_test_fixture(root, audit.ROOT)
    cli = {**client_cli, "commit": "c" * 40}
    run = "https://github.com/example/source/actions/runs/1"
    checked = "2026-10-24T00:00:00+00:00"
    stages = [runtime_stage, *({"path": path, "status": "passed"} for path in (
        "source.load", "search.load", "comic.loadInfo", "comic.loadEp", "image.download", "image.decode"
    ))]
    records = [{
        "id": item["id"], "runtimeProfile": "venerax", "inputs": item["sample"],
        "source": {"key": item["key"], "sourceSha256": item["sha256"],
                   "status": "passed", "stages": stages, "version": item["version"]},
    }]
    entry = {k: item[k] for k in ("name", "key", "version", "fileName", "url", "minAppVersion")}
    entry["description"] = audit.source_annotation(item, {})
    locked = {**entry, "buildId": item["id"], "sha256": item["sha256"], "channel": "main",
              "heatQualified": True,
              "runtimeProfile": "venerax", "status": "passed", "sample": item["sample"],
              "checkedAt": checked, "cliCommit": cli["commit"],
              "officialOriginal": audit.is_official_item(item)}
    if official_version is not None:
        locked["officialVersion"] = official_version
    state = {
        "main": 1, "extended": 0, "builds": 1, "checkedAt": checked, "runUrl": run, "cli": cli,
        "catalogSha256": audit.sha((root / "monitor/catalog.json").read_bytes()),
        "officialExclusionsSha256": audit.sha((root / "data/official-exclusions.json").read_bytes()),
        "officialBaselineKeys": len(exclusions["keys"]), "officialExcludedBuilds": 0,
        "officialOverrides": 0,
    }
    data = {
        "index.json": [entry], "extended.json": [], "sources.lock.json": [locked],
        "official-exclusions.json": exclusions,
        "audit-status.json": state, "client-results.json": {"runUrl": run, "cli": cli, "records": records},
        "account-results.json": {
            "runUrl": run, "cli": cli, "catalogSha256": state["catalogSha256"], "sites": [],
            "accountPlanSha256": audit.sha((root / "monitor/accounts.json").read_bytes()),
        },
        "access-results.json": {
            "patrolRunUrl": run, "diagnosticRunUrl": run + "2", "cli": cli,
            "catalogSha256": state["catalogSha256"], "rows": [],
        },
    }
    for name in release.EVIDENCE:
        if name not in data:
            target = audit.generated_path(root, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("测试公开文件\n", encoding="utf-8")
    for name, value in data.items():
        audit.save(audit.generated_path(root, name), value)
    return data


class ReleaseIndexTests(unittest.TestCase):
    def test_candidate_and_stage_without_previous_generated_files(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            root = workspace / 'checkout'
            data = fixture(root)
            for path in ('data', 'reports', 'subscriptions'):
                shutil.rmtree(root / path)
            candidate = workspace / 'candidate'
            state = data['audit-status.json']
            cli = {**state['cli'], 'version': 'fixture', 'packageLockSha256': 'd' * 64}
            payload = {'schemaVersion': 1, 'catalogSha256': state['catalogSha256'],
                       'checkedAt': state['checkedAt'], 'cli': cli, 'records': data['client-results.json']['records'],
                       'officialExclusions': data['official-exclusions.json']}
            audit.save(root / 'monitor/access-targets.json', {'targets': []})
            with patch.object(audit, 'ROOT', root), patch.object(access, 'ROOT', root), \
                 patch.dict(os.environ, {'AUDIT_RUN_URL': state['runUrl'], 'PATROL_RUN_URL': state['runUrl']}):
                accounts.render({**data['account-results.json'], 'checkedAt': state['checkedAt'], 'cli': cli}, candidate)
                audit.publish(payload, candidate)
                access.publish(access.collect(payload), candidate)
            for path in ('monitor', 'scripts'):
                shutil.copytree(root / path, candidate / path)
            self.assertFalse((root / 'subscriptions').exists())
            self.assertFalse((root / 'data').exists())
            output = workspace / 'stage'
            tag = release.stage(candidate, output, 'example/source')
            self.assertTrue(tag.startswith('rolling-'))
            # 候选按已批准的热度分层：测试 key 无热度证据，落在扩展。
            self.assertEqual(audit.load(output / 'index.json'), [])
            self.assertEqual(audit.load(output / 'extended.json')[0]['key'], 'fixture')

    def test_patrol_official_fallback_roundtrip_releases_main_and_extended(self):
        # 主／扩由热度分层决定，不再是整次状态：达标进主，未达标进扩展。
        for status, qualified, counts in (("passed", True, (1, 0)), ("partial", False, (0, 1))):
            with self.subTest(status=status, qualified=qualified), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                data = fixture(root, audit.OFFICIAL_REPOSITORY, "1.0.0")
                state = data["audit-status.json"]
                records = data["client-results.json"]["records"]
                for record in records:
                    record["source"]["status"] = status
                cli = {**state["cli"], "version": "fixture", "packageLockSha256": "d" * 64}
                payload = {
                    "schemaVersion": 1, "catalogSha256": state["catalogSha256"],
                    "checkedAt": state["checkedAt"], "cli": cli,
                    "officialExclusions": data["official-exclusions.json"],
                    "records": records,
                }
                # Exercise the actual patrol producer and release consumer together.
                with patch.object(audit, "ROOT", root), \
                        patch.dict(os.environ, {"AUDIT_RUN_URL": state["runUrl"]}):
                    audit.publish(payload, root,
                                  heat={"fixture": {"site": "example.com", "qualified": qualified}})
                destination = root / "release"
                with patch.object(audit, "refresh_official_policy",
                                  return_value=data["official-exclusions.json"]) as refreshed:
                    release.stage(root, destination, "example/source", check_latest=True)
                refreshed.assert_called_once_with(root)
                current = audit.load(root / "data/audit-status.json")
                self.assertEqual(current["officialExcludedBuilds"], 0)
                self.assertEqual(current["officialOverrides"], 0)
                self.assertEqual((current["main"], current["extended"]), counts)
                notes = (destination / "release-notes.md").read_text(encoding="utf-8")
                self.assertIn("同一 key 没有社区构建", notes)
                self.assertIn("**0** 个严格高于官方版本", notes)

    def test_official_fallback_is_rejected_when_any_community_build_exists(self):
        for version, status in (("0.9.0", "failed"), ("1.0.0", "passed"), ("1.1.0", "failed")):
            with self.subTest(version=version, status=status), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                data = fixture(root, audit.OFFICIAL_REPOSITORY, "1.0.0")
                catalog = audit.load(root / "monitor/catalog.json")
                item = {**catalog["sources"][0], "id": "d" * 64, "sha256": "d" * 64,
                        "repository": "example/community", "version": version,
                        "url": "https://raw.githubusercontent.com/example/community/" + "b" * 40 + "/fixture.js"}
                catalog["sources"].append(item)
                audit.save(root / "monitor/catalog.json", catalog)
                state = data["audit-status.json"]
                state.update(catalogSha256=audit.sha((root / "monitor/catalog.json").read_bytes()),
                             builds=2, officialExcludedBuilds=1 + (version != "1.1.0"))
                audit.save(root / "data/audit-status.json", state)
                records = data["client-results.json"]["records"]
                for record in copy.deepcopy(records):
                    record["id"] = item["id"]
                    record["source"].update(sourceSha256=item["sha256"], version=version, status=status)
                    records.append(record)
                audit.save(root / "data/client-results.json", data["client-results.json"])
                with self.assertRaisesRegex(AssertionError, "订阅含官方原版"):
                    release.validate(root)

    def test_official_fallback_cannot_hide_wrong_counts_or_origin_marker(self):
        for field, message in (("officialExcludedBuilds", "官方排除构建数"),
                               ("officialOverrides", "社区升级源数量"),
                               ("officialOriginal", "官方原版标记")):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                data = fixture(root, audit.OFFICIAL_REPOSITORY, "1.0.0")
                if field == "officialOriginal":
                    data["sources.lock.json"][0][field] = False
                    audit.save(root / "data/sources.lock.json", data["sources.lock.json"])
                else:
                    data["audit-status.json"][field] = 1
                    audit.save(root / "data/audit-status.json", data["audit-status.json"])
                with self.assertRaisesRegex(AssertionError, message):
                    release.validate(root)

    def test_official_fallback_still_requires_reading_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root, audit.OFFICIAL_REPOSITORY, "1.0.0")
            for record in data["client-results.json"]["records"]:
                record["source"]["stages"][-1]["status"] = "skipped"
            audit.save(root / "data/client-results.json", data["client-results.json"])
            with self.assertRaises(AssertionError):
                release.validate(root)

    def test_other_wnacg_origin_in_public_subscription_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            data["index.json"][0]["name"] = "紳士漫畫（私人）"
            audit.save(root / "subscriptions/index.json", data["index.json"])
            with self.assertRaisesRegex(AssertionError, "绅士漫画含其他来源"):
                release.validate(root)

    def test_subscription_tables_show_name_version_and_source(self):
        url = "https://raw.githubusercontent.com/JunQianNuo/venera-sources/" + "a" * 40 + "/fixture.js"
        entry = {"name": "测试源", "key": "fixture", "version": "1.2.3", "url": url}
        source = {"name": "测试源", "version": "1.2.3", "url": url,
                  "repository": "JunQianNuo/venera-sources"}
        main = release.subscription_table("主订阅", [entry], {"fixture": source})
        self.assertIn("| 测试源 | 1.2.3 | JunQianNuo/venera-sources |", main)
        self.assertIn("主订阅（1 项）", main)
        extended = release.subscription_table("扩展订阅", [], {})
        self.assertIn("扩展订阅（0 项）", extended)
        self.assertIn("| 暂无符合条件的源 |", extended)

    def test_source_table_rejects_repository_that_disagrees_with_source_url(self):
        url = "https://raw.githubusercontent.com/example/source/" + "a" * 40 + "/fixture.js"
        entry = {"name": "测试源", "key": "fixture", "version": "1.0.0", "url": url}
        source = {"name": "测试源", "version": "1.0.0", "url": url,
                  "repository": "wrong/repository"}
        with self.assertRaisesRegex(AssertionError, "来源仓库与固定源码地址不一致"):
            release.subscription_table("主订阅", [entry], {"fixture": source})

    def test_missing_file_is_rejected_before_network(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "发布证据缺失"):
                release.validate(Path(directory))

    def test_snapshot_is_deterministic_and_only_contains_public_allowlist(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            (root / "comic-pw.txt").write_text("private-fixture", encoding="ascii")
            first, second = root / "first", root / "second"
            self.assertEqual(release.stage(root, first, "example/source"),
                             release.stage(root, second, "example/source"))
            for name in release.ASSETS:
                self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
            self.assertEqual(set(release.ASSETS), {"index.json", "extended.json"})
            self.assertEqual(set(p.name for p in first.iterdir()),
                             {"index.json", "extended.json", "release-notes.md"})
            notes = (first / "release-notes.md").read_text(encoding="utf-8")
            self.assertIn("SHA-256", notes)
            self.assertIn("| 测试源 | 1.0.0 | example/source |", notes)
            self.assertIn("## 主订阅（1 项）", notes)
            self.assertIn("## 扩展订阅（0 项）", notes)
            self.assertIn("中文报告和锁定清单随巡检产物保存。", notes)

    def test_mixed_scope_blocks_staging(self):
        for path in ("client-results.json", "account-results.json", "access-results.json"):
            with self.subTest(artifact=path), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                data = fixture(root)
                record, = data["client-results.json"]["records"]
                stale = {**record, "runtimeProfile": "venera-next"}
                payload = data[path]
                if path == "client-results.json":
                    payload["records"].append(stale)
                elif path == "account-results.json":
                    plan = {"schemaVersion": 1, "sites": [{
                        "site": "Fixture", "key": "fixture", "buildId": record["id"],
                        "secret": "PATROL_AUTH_FIXTURE", "loginReviewed": True,
                    }]}
                    plan_path = root / "monitor/accounts.json"
                    audit.save(plan_path, plan)
                    payload["accountPlanSha256"] = audit.sha(plan_path.read_bytes())
                    payload["sites"].append({"site": "Fixture", "key": "fixture", "records": [record, stale]})
                else:
                    payload["rows"] = [stale]
                audit.save(root / "data" / path, payload)
                with self.assertRaises(AssertionError):
                    release.stage(root, root / "stage", "example/source")
                self.assertFalse((root / "stage").exists())

    def test_same_official_version_cannot_be_reintroduced_even_with_passing_community_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            snapshot = data["official-exclusions.json"]
            snapshot["keys"] = sorted(snapshot["keys"] + ["fixture"])
            snapshot["versions"]["fixture"] = "1.0.0"
            audit.save(root / "data/official-exclusions.json", snapshot)
            data["audit-status.json"].update(
                officialExclusionsSha256=audit.sha((root / "data/official-exclusions.json").read_bytes()),
                officialBaselineKeys=len(snapshot["keys"]), officialExcludedBuilds=1)
            audit.save(root / "data/audit-status.json", data["audit-status.json"])
            with self.assertRaisesRegex(AssertionError, "未高于官方版本"):
                release.validate(root)

    def test_new_official_key_at_release_time_blocks_an_older_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            latest = audit.official_policy(root)
            latest["keys"] = sorted(latest["keys"] + ["fixture"])
            latest["versions"]["fixture"] = "1.0.0"
            with patch.object(audit, "refresh_official_policy", return_value=latest) as refreshed:
                with self.assertRaisesRegex(AssertionError, "未高于官方版本"):
                    release.validate(root, check_latest=True)
            refreshed.assert_called_once_with(root)

    def test_newer_community_version_can_be_released_but_equal_official_version_cannot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            snapshot = data["official-exclusions.json"]
            snapshot["keys"] = sorted(snapshot["keys"] + ["fixture"])
            snapshot["versions"]["fixture"] = "0.9.0"
            audit.save(root / "data/official-exclusions.json", snapshot)
            state = data["audit-status.json"]
            state.update(
                officialExclusionsSha256=audit.sha((root / "data/official-exclusions.json").read_bytes()),
                officialBaselineKeys=len(snapshot["keys"]), officialOverrides=1)
            audit.save(root / "data/audit-status.json", state)
            data["sources.lock.json"][0]["officialVersion"] = "0.9.0"
            audit.save(root / "data/sources.lock.json", data["sources.lock.json"])
            release.validate(root)
            primary = next(record for record in data["client-results.json"]["records"]
                           if record["runtimeProfile"] == "venerax")
            primary["source"]["version"] = "0.8.0"
            audit.save(root / "data/client-results.json", data["client-results.json"])
            with self.assertRaisesRegex(AssertionError, "CLI 实际版本"):
                release.validate(root)
            primary["source"]["version"] = "1.0.0"
            audit.save(root / "data/client-results.json", data["client-results.json"])
            latest = {**snapshot, "versions": {**snapshot["versions"], "fixture": "1.0.0"}}
            with patch.object(audit, "refresh_official_policy", return_value=latest):
                with self.assertRaisesRegex(AssertionError, "未高于官方版本"):
                    release.validate(root, check_latest=True)

    def test_skipped_image_decode_blocks_subscription_release(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            for r in data["client-results.json"]["records"]:
                if r["runtimeProfile"] == "venerax":
                    next(s for s in r["source"]["stages"] if s["path"] == "image.decode")["status"] = "skipped"
            audit.save(root / "data/client-results.json", data["client-results.json"])
            with self.assertRaises(AssertionError):
                release.validate(root)

    def test_changed_source_hash_or_mismatched_diagnostic_blocks_release(self):
        for problem in ("hash", "diagnostic", "minimum_version"):
            with self.subTest(problem=problem), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                data = fixture(root)
                if problem == "hash":
                    data["sources.lock.json"][0]["sha256"] = "f" * 64
                    audit.save(root / "data/sources.lock.json", data["sources.lock.json"])
                elif problem == "minimum_version":
                    data["index.json"][0]["minAppVersion"] = "0.0.1"
                    audit.save(root / "subscriptions/index.json", data["index.json"])
                else:
                    data["access-results.json"]["patrolRunUrl"] += "other"
                    audit.save(root / "data/access-results.json", data["access-results.json"])
                with self.assertRaises(AssertionError):
                    release.validate(root)

    def test_duplicate_key_blocks_release(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            audit.save(root / "subscriptions/extended.json", data["index.json"])
            audit.save(root / "data/sources.lock.json", data["sources.lock.json"] * 2)
            with self.assertRaises(AssertionError):
                release.validate(root)

    def test_unreviewed_public_index_field_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            data["index.json"][0]["unexpected"] = "private-fixture"
            data["sources.lock.json"][0]["unexpected"] = "private-fixture"
            audit.save(root / "subscriptions/index.json", data["index.json"])
            audit.save(root / "data/sources.lock.json", data["sources.lock.json"])
            with self.assertRaisesRegex(AssertionError, "白名单以外字段"):
                release.validate(root)

    def test_cli_rejects_publish_before_staging(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "stage"
            result = subprocess.run(
                [sys.executable, release.__file__, "--repository", "example/source",
                 "--output", str(output), "--publish"], capture_output=True,
                encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("旧双索引发布入口已停用", result.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
