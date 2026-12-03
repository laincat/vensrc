import copy
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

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
    audit.save(root / "monitor/popularity.json", {"mainKeys": [item["key"]]})
    audit.save(root / "monitor/accounts.json", {"schemaVersion": 1, "sites": []})
    audit.save(root / "monitor/source-notes.json", {"schemaVersion": 1, "notes": {}})
    exclusions = audit.load(audit.ROOT / "monitor/official-keys.json")
    if official_version is not None:
        exclusions["keys"] = sorted(exclusions["keys"] + [item["key"]])
        exclusions["versions"][item["key"]] = official_version
    audit.save(root / "monitor/official-keys.json", exclusions)
    audit.save(root / "data/official-exclusions.json", exclusions)
    profiles = {"venerax": audit.load(audit.ROOT / "monitor/clients.json")["profiles"]["venerax"]}
    cli = {
        "commit": "c" * 40, "clientProfiles": profiles,
        "adapterSha256": {name: audit.sha((audit.ROOT / name).read_bytes()) for name in (
            "scripts/client_bridge.mjs", "scripts/prepare_client.py", "monitor/clients.json")},
    }
    run = "https://github.com/example/source/actions/runs/1"
    checked = "2026-10-24T00:00:00+00:00"
    records = []
    for name, profile in profiles.items():
        identity = {k: profile[k] for k in ("repository", "commit", "version", "scope")}
        identity.update(name=name, bootstrapSha256=profile["files"]["assets/init.js"])
        stages = [{"path": "runtime.load", "status": "passed",
                   "output": {"value": json.dumps(identity)}}]
        stages += [{"path": path, "status": "passed"} for path in (
            "source.load", "search.load", "comic.loadInfo", "comic.loadEp", "image.download", "image.decode"
        )]
        records.append({
            "id": item["id"], "runtimeProfile": name, "inputs": item["sample"],
            "source": {"key": item["key"], "name": item["name"], "sourceSha256": item["sha256"],
                       "status": "passed", "stages": stages, "version": item["version"]},
        })
    entry = {k: item[k] for k in ("name", "key", "version", "fileName", "url", "minAppVersion")}
    entry["description"] = audit.source_annotation(item, {})
    locked = {**entry, "buildId": item["id"], "sha256": item["sha256"], "channel": "main",
              "runtimeProfile": "venerax", "status": "passed", "sample": item["sample"],
              "checkedAt": checked, "cliCommit": cli["commit"],
              "officialOriginal": audit.is_official_item(item)}
    if official_version is not None:
        locked["officialVersion"] = official_version
    state = {
        "main": 1, "extended": 0, "mods": 0, "builds": 1, "checkedAt": checked, "runUrl": run, "cli": cli,
        "catalogSha256": audit.sha((root / "monitor/catalog.json").read_bytes()),
        "officialExclusionsSha256": audit.sha((root / "data/official-exclusions.json").read_bytes()),
        "officialBaselineKeys": len(exclusions["keys"]), "officialExcludedBuilds": 0,
        "officialOverrides": 0,
    }
    data = {
        "index.json": [entry], "extended.json": [], "mods.json": [], "sources.lock.json": [locked],
        "official-exclusions.json": exclusions,
        "audit-status.json": state, "client-results.json": {"runUrl": run, "cli": cli, "records": records},
        "account-results.json": {
            "runUrl": run, "cli": cli, "catalogSha256": state["catalogSha256"], "sites": [],
            "accountPlanSha256": audit.sha((root / "monitor/accounts.json").read_bytes()),
        },
        "access-results.json": {
            "patrolRunUrl": run, "diagnosticRunUrl": run + "2", "cli": cli, "rows": [],
            "catalogSha256": state["catalogSha256"],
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
    def test_patrol_official_fallback_roundtrip_uses_popularity_for_both_statuses(self):
        for status in ("passed", "partial"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                data = fixture(root, audit.OFFICIAL_REPOSITORY, "1.0.0")
                for name in ("scripts/client_bridge.mjs", "scripts/prepare_client.py", "monitor/clients.json"):
                    target = root / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes((audit.ROOT / name).read_bytes())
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
                    audit.publish(payload, root)
                destination = root / "release"
                with patch.object(audit, "refresh_official_policy",
                                  return_value=data["official-exclusions.json"]) as refreshed:
                    release.stage(root, destination, "example/source", check_latest=True)
                refreshed.assert_called_once_with(root)
                current = audit.load(root / "data/audit-status.json")
                self.assertEqual(current["officialExcludedBuilds"], 0)
                self.assertEqual(current["officialOverrides"], 0)
                self.assertEqual((current["main"], current["extended"]),
                                 (1, 0))
                notes = (destination / "release-notes.md").read_text(encoding="utf-8")
                self.assertIn("同一 key 没有社区构建", notes)
                self.assertIn("**0** 个严格高于官方版本", notes)

    def test_release_accepts_one_account_record_and_rejects_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            record = release.accounts.sanitized(data["client-results.json"]["records"][0])
            site = {"site": "fixture", "key": "fixture", "buildId": record["id"],
                    "secret": "PATROL_AUTH_FIXTURE", "loginReviewed": True}
            plan = root / "monitor/accounts.json"
            audit.save(plan, {"schemaVersion": 1, "sites": [site]})
            account = data["account-results.json"]
            account["accountPlanSha256"] = audit.sha(plan.read_bytes())
            evidence = {"site": site["site"], "key": site["key"], "records": [record]}
            account["sites"] = [evidence]
            target = root / "data/account-results.json"
            audit.save(target, account)
            release.validate(root)
            evidence["records"].append(record)
            audit.save(target, account)
            with self.assertRaises(AssertionError):
                release.validate(root)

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
            self.assertEqual(set(release.ASSETS), {"index.json", "extended.json", "mods.json"})
            self.assertEqual(set(p.name for p in first.iterdir()),
                             {"index.json", "extended.json", "mods.json", "release-notes.md"})
            notes = (first / "release-notes.md").read_text(encoding="utf-8")
            checksums = "".join(f"{audit.sha((first / name).read_bytes())}  {name}\n"
                                for name in sorted(release.ASSETS))
            self.assertIn(checksums, notes)
            self.assertIn(release.content_tag(checksums), notes)
            self.assertEqual(release.stage(root, root / "third", "example/source"),
                             "rolling-" + audit.sha(checksums.encode("ascii"))[:16])
            self.assertIn("| 测试源 | 1.0.0 | example/source |", notes)
            self.assertIn("## 主订阅（1 项）", notes)
            self.assertIn("## 扩展订阅（0 项）", notes)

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

    def test_mod_requires_its_own_channel_even_when_its_key_is_popular(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root, "laincat/vensrc")
            with self.assertRaisesRegex(AssertionError, "订阅通道"):
                release.validate(root)
            note_path = root / "monitor/source-notes.json"
            notes = audit.load(note_path)
            lock = data["sources.lock.json"][0]
            lock.update(repository="laincat/vensrc", sourceNote=lock["description"])
            description = "v1.0.0 本版：移至 MOD 订阅。\n相对原来源：列表显示作品标题。"
            lock["description"] = data["index.json"][0]["description"] = description
            for name, value in (("mods.json", data["index.json"]), ("index.json", [])):
                audit.save(root / "subscriptions" / name, value)
            data["audit-status.json"].update(main=0, mods=1)
            audit.save(root / "data/audit-status.json", data["audit-status.json"])
            data["sources.lock.json"][0]["channel"] = "mods"
            audit.save(root / "data/sources.lock.json", data["sources.lock.json"])
            change = {"version": "1.0.0", "summary": "移至 MOD 订阅。", "comparison": "列表显示作品标题。"}
            for digest, override in (("b" * 64, {}), (lock["sha256"], {"version": "1.0.1"}),
                                     (lock["sha256"], {"summary": "引用源：laincat/vensrc"}),
                                     (lock["sha256"], {"comparison": " "}),
                                     (lock["sha256"], {"comparison": None})):
                notes["modChangelogs"] = {digest: {**change, **override}}
                audit.save(note_path, notes)
                with self.assertRaisesRegex(AssertionError, "更新日志"):
                    release.validate(root)
            notes["modChangelogs"] = {lock["sha256"]: change}
            audit.save(note_path, notes)
            release.validate(root)
            for field, stale, message in (("description", description.splitlines()[0], "订阅描述"),
                                          ("sourceNote", description, "来源备注")):
                original = lock[field]
                lock[field] = stale
                if field == "description":
                    data["index.json"][0][field] = stale
                    audit.save(root / "subscriptions/mods.json", data["index.json"])
                audit.save(root / "data/sources.lock.json", [lock])
                with self.assertRaisesRegex(AssertionError, message):
                    release.validate(root)
                lock[field] = original
                data["index.json"][0]["description"] = description
                audit.save(root / "subscriptions/mods.json", data["index.json"])
                audit.save(root / "data/sources.lock.json", [lock])
            clients = data["client-results.json"]
            source = clients["records"][0]["source"]
            for field in ("name", "version"):
                original = source[field]
                source[field] = "stale"
                audit.save(root / "data/client-results.json", clients)
                with self.assertRaisesRegex(AssertionError, "源码声明"):
                    release.validate(root)
                source[field] = original
            audit.save(root / "data/client-results.json", clients)
            audit.save(root / "subscriptions/index.json", data["index.json"])
            with self.assertRaises(AssertionError):
                release.validate(root)

    def test_search_repair_needs_search_results_in_addition_to_reading(self):
        stages = [{"path": path, "status": "passed"} for path in (
            "source.load", "explore[0].load", "comic.loadInfo", "comic.loadEp", "image.download", "image.decode")]
        record = {"stages": stages}
        self.assertTrue(audit.eligible_read({}, record))
        item = {"requireSearch": True}
        self.assertFalse(audit.eligible_read(item, record))
        search = {"path": "search.load", "status": "passed", "output": {"counts": {"comics": 0}}}
        stages.append(search)
        self.assertFalse(audit.eligible_read(item, record))
        search["output"]["counts"]["comics"] = 1
        self.assertTrue(audit.eligible_read(item, record))
        search["status"] = "failed"
        self.assertFalse(audit.eligible_read(item, record))

    def test_readable_mod_takes_priority_over_popular_original_with_same_key(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            catalog = audit.load(root / "monitor/catalog.json")
            original = catalog["sources"][0]
            mod = {**original, "id": "d" * 64, "sha256": "d" * 64, "repository": "laincat/vensrc",
                   "url": original["url"].replace("example/source", "laincat/vensrc")}
            catalog["sources"].append(mod)
            audit.save(root / "monitor/catalog.json", catalog)
            state = data["audit-status.json"]
            state.update(catalogSha256=audit.sha((root / "monitor/catalog.json").read_bytes()), builds=2)
            for name in ("account-results.json", "access-results.json"):
                data[name]["catalogSha256"] = state["catalogSha256"]
                audit.save(root / "data" / name, data[name])
            audit.save(root / "data/audit-status.json", state)
            clients = data["client-results.json"]
            mod_records = copy.deepcopy(clients["records"])
            for record in mod_records:
                record["id"] = mod["id"]
                record["source"].update(sourceSha256=mod["sha256"], status="partial")
            clients["records"].extend(mod_records)
            audit.save(root / "data/client-results.json", clients)
            with self.assertRaisesRegex(AssertionError, "优先进入 MOD"):
                release.validate(root)
            for record in mod_records:
                record["source"]["stages"][-1]["status"] = "skipped"
            audit.save(root / "data/client-results.json", clients)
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

    def test_every_attachment_is_checked_by_tag_and_at_public_url(self):
        repository = "example/source"
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            for name in release.ASSETS:
                (destination / name).write_bytes(name.encode())
            for changed in (None, *release.ASSETS):
                def content(name):
                    return b"changed" if name == changed else name.encode()

                def download(*args):
                    self.assertEqual(args[:-1], ("release", "download", "tag", "--repo", repository, "--dir"))
                    for name in release.ASSETS:
                        (Path(args[-1]) / name).write_bytes(content(name))

                def public(request, timeout):
                    prefix = f"https://github.com/{repository}/releases/latest/download/"
                    self.assertTrue(request.full_url.startswith(prefix))
                    name = request.full_url.removeprefix(prefix)
                    response = io.BytesIO(content(name))
                    response.status = 200
                    return response

                with self.subTest(changed=changed), patch.object(release, "gh", side_effect=download), \
                        patch.object(release, "urlopen", side_effect=public) as requested:
                    if changed is None:
                        release.verify(repository, "tag", destination)
                        release.verify_public(repository, destination)
                        self.assertEqual(requested.call_count, len(release.ASSETS))
                    else:
                        with self.assertRaises(AssertionError):
                            release.verify(repository, "tag", destination)
                        with self.assertRaises(AssertionError):
                            release.verify_public(repository, destination)

    def test_first_cutover_stops_before_any_mutation(self):
        tag = 'rolling-0123456789abcdef'
        latest = json.dumps({'assets': [{'name': 'index.json'}, {'name': 'extended.json'}]})
        for event, branch, approval, actor_type in (
                ('workflow_run', 'main', tag, 'User'),
                ('workflow_dispatch', 'main', '', 'User'),
                ('workflow_dispatch', 'main', tag + '0', 'User'),
                ('workflow_dispatch', 'review/mods-first', tag, 'User'),
                ('workflow_dispatch', 'main', tag, 'Bot')):
            with self.subTest(event=event, branch=branch, approval=approval, actor_type=actor_type), \
                    patch.dict(os.environ, GITHUB_EVENT_NAME=event, GITHUB_REF='refs/heads/' + branch,
                               GITHUB_ACTOR='reviewer'), \
                    patch.object(release, 'gh', side_effect=[latest, json.dumps({'type': actor_type})]) as gh:
                with self.assertRaisesRegex(ValueError, '首次发布'):
                    release.publish('example/source', Path('.'), tag, approval)
                expected = [('api', 'repos/example/source/releases/latest')]
                if actor_type == 'Bot':
                    expected.append(('api', 'users/reviewer'))
                self.assertEqual([call.args for call in gh.call_args_list], expected)

    def test_new_catalog_requires_fresh_patrol(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            catalog = audit.load(root / 'monitor/catalog.json')
            catalog['sources'][0]['version'] = '1.0.1'
            audit.save(root / 'monitor/catalog.json', catalog)
            with self.assertRaises(AssertionError):
                release.stage(root, root / 'release', 'example/source')

    def test_failed_readback_never_publishes_or_deletes_old_release(self):
        old = {"tag_name": "old", "draft": False}
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(release, "releases", return_value=[old]), \
                patch.object(release, "gh", return_value=json.dumps({'assets': [{'name': 'mods.json'}]})) as command, \
                patch.object(release, "verify", side_effect=AssertionError("hash mismatch")):
            with self.assertRaises(AssertionError):
                release.publish("example/source", Path(directory), "rolling-fixture")
            verbs = [call.args[:2] for call in command.call_args_list]
            self.assertIn(("release", "create"), verbs)
            self.assertNotIn(("release", "edit"), verbs)
            self.assertNotIn(("release", "delete"), verbs)

    def test_review_stages_locally_without_network_or_release_commands(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            with patch.object(release, "gh", side_effect=AssertionError("unexpected gh command")), \
                    patch.object(audit, "request", side_effect=AssertionError("unexpected network")), \
                    patch.object(release, "urlopen", side_effect=AssertionError("unexpected download")):
                release.stage(root, root / "review", "example/source")

    def test_existing_snapshot_is_verified_without_upload_or_new_tag(self):
        current = {"tag_name": "rolling-fixture", "draft": False, "assets": [{"name": "mods.json"}]}
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(release, "releases", return_value=[current]), \
                patch.object(release, "verify") as verified, \
                patch.object(release, "verify_public"), \
                patch.object(release, "gh", return_value=json.dumps(current)) as command:
            release.publish("example/source", Path(directory), current["tag_name"])
            verified.assert_called_once()
            verbs = [call.args[:2] for call in command.call_args_list]
            self.assertNotIn(("release", "create"), verbs)
            self.assertNotIn(("release", "upload"), verbs)
            self.assertNotIn(("release", "delete"), verbs)
            edit = next(call.args for call in command.call_args_list
                        if call.args[:2] == ("release", "edit"))
            self.assertIn("--notes-file", edit)

    def test_old_release_is_deleted_only_after_successful_verification_and_promotion(self):
        current = {"tag_name": "rolling-fixture", "draft": True}
        old = {"tag_name": "old", "draft": False}
        draft = {"tag_name": "review-snapshot", "draft": True}
        promoted = {**current, "draft": False}
        events = []
        def command(*args):
            if args[:2] == ("release", "delete"):
                self.assertEqual(args[2], old["tag_name"])
            events.append(args[:2])
            if args == ('api', 'users/reviewer'):
                return json.dumps({'type': 'User'})
            if args[0] == 'api':
                return json.dumps(promoted if ('release', 'edit') in events else {**old, 'assets': []})
            return ''
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(release, "releases", side_effect=[
                    [old, current, draft], [old, promoted, draft], [promoted, draft]]), \
                patch.object(release, "verify", side_effect=lambda *args: events.append(("verified",))), \
                patch.object(release, "verify_public", side_effect=lambda *args: events.append(("public",))), \
                patch.object(release, "gh", side_effect=command), \
                patch.dict(os.environ, GITHUB_EVENT_NAME='workflow_dispatch', GITHUB_REF='refs/heads/main',
                           GITHUB_ACTOR='reviewer'):
            release.publish("example/source", Path(directory), current["tag_name"], current["tag_name"])
        self.assertLess(events.index(("verified",)), events.index(("release", "edit")))
        self.assertLess(events.index(("release", "edit")), events.index(("release", "delete")))
        self.assertLess(events.index(("public",)), events.index(("release", "delete")))

    def test_failed_public_download_preserves_previous_release(self):
        current = {"tag_name": "rolling-fixture", "draft": True, "assets": [{"name": "mods.json"}]}
        old = {"tag_name": "old", "draft": False}
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(release, "releases", return_value=[old, current]), \
                patch.object(release, "verify"), \
                patch.object(release, "verify_public", side_effect=AssertionError("public hash")), \
                patch.object(release, "gh", return_value=json.dumps(current)) as command:
            with self.assertRaisesRegex(AssertionError, "public hash"):
                release.publish("example/source", Path(directory), current["tag_name"])
            self.assertNotIn(("release", "delete"),
                             [call.args[:2] for call in command.call_args_list])


if __name__ == "__main__":
    unittest.main()
