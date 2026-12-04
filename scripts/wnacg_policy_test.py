import copy
from pathlib import Path
import unittest

import account_patrol as accounts
import cloud_audit as audit


class WnacgPolicyTests(unittest.TestCase):
    def test_mobile_evidence_matches_source_and_keeps_membership_unverified(self):
        evidence = audit.load(audit.ROOT / "data/wnacg-mobile-preflight.json")
        item = next(item for item in audit.load(
            audit.ROOT / "monitor/catalog.json")["sources"] if item["key"] == "wnacg")
        for key in ("version", "sha256", "minAppVersion", "sample"):
            self.assertEqual(evidence["source"][key], item[key])
        self.assertIn(evidence["source"]["commit"], item["url"])
        # 手机端取证只能整轮重跑，改动范围明确时可以沿用上一版测量结果 —— 但必须留下
        # 「从哪一版沿用、改了哪几处」的记录，且改动范围只能是初始化与刷新回调。
        carried = evidence.get("carriedForwardFrom")
        if carried:
            self.assertNotEqual(carried["sha256"], evidence["source"]["sha256"])
            self.assertEqual((carried["minAppVersion"], carried["sample"]),
                             (evidence["source"]["minAppVersion"], evidence["source"]["sample"]))
            self.assertTrue(carried["reason"])
            self.assertTrue(carried["changed"])
            for scope in carried["changed"]:
                self.assertRegex(scope, r"^(init\(\)|settings\.refreshDomains)")
        self.assertTrue(evidence["unverified"])
        self.assertEqual(evidence["before"]["version"], "1.3.4")
        self.assertNotEqual(evidence["before"]["sha256"], evidence["source"]["sha256"])
        self.assertEqual(len(evidence["htmlSnapshots"]), 20)
        self.assertTrue(all(len(row["bodySha256"]) == 64 and not row.get("body")
                            for row in evidence["htmlSnapshots"]))
        self.assertEqual(sum(row["checked"] for row in evidence["cardFields"]), 528)
        self.assertTrue(all(row["mismatches"] == 0 for row in evidence["cardFields"]))
        for row in evidence["replay"]:
            self.assertTrue(row["ok"] or row.get("expectedRejection"))
            if row.get("expectedRejection"):
                self.assertEqual(row["stage"], "匿名收藏拒绝")
        # 历史双客户端线上取证，此处只校验归档记录。
        self.assertEqual({row["client"] for row in evidence["online"]},
                         {"venerax", "venera-next"})
        for row in evidence["online"]:
            self.assertEqual(row["counts"]["failed"], 0)
            self.assertGreater(row["counts"]["skipped"], 0)
            self.assertIn("未完整检查", row["status"])

    def test_only_dedicated_source_remains_and_hash_matches_local_code(self):
        catalog = audit.validate_catalog(audit.load(audit.ROOT / "monitor/catalog.json"))
        sources = [item for item in catalog["sources"] if item["key"] == "wnacg"]
        self.assertEqual({item['repository'] for item in sources}, {'laincat/vensrc'})
        plan = accounts.validate_plan(audit.load(audit.ROOT / 'monitor/accounts.json'), catalog)
        site = next(site for site in plan['sites'] if site['key'] == 'wnacg')
        item = next(item for item in sources if item['id'] == site['buildId'])
        self.assertEqual(item["sha256"], audit.sha((audit.ROOT / "sources/wnacg.js").read_bytes()))
        self.assertEqual(item["sample"], {"comicId": "397513", "keyword": "火影"})
        self.assertEqual(item["minAppVersion"], "1.3.4")
        self.assertFalse(audit.excluded_official(item, audit.official_policy()))
        for build in sources:
            self.assertFalse(audit.excluded_wnacg(build))
        self.assertEqual(site["authMode"], "browser_cookie")
        self.assertNotIn("PATROL_AUTH_WNACG:", (
            audit.ROOT / ".github/workflows/patrol.yml").read_text(encoding="utf-8"))

    def test_other_wnacg_names_keys_and_origins_cannot_reenter_catalog(self):
        catalog = audit.load(audit.ROOT / "monitor/catalog.json")
        original = next(item for item in catalog["sources"] if item["key"] == "wnacg")
        for changes in (
            {"repository": "other/source"},
            {"key": "hj_wnacg", "repository": "other/source"},
            {"name": "紳士漫畫·国内直连", "key": "another_key", "fileName": "another.js"},
            {"name": "绅士漫画", "key": "another_key"},
            {"url": "https://raw.githubusercontent.com/other/source/" + "a" * 40 + "/wnacg.js"},
        ):
            item = {**original, **changes}
            self.assertTrue(audit.excluded_wnacg(item))
            altered = copy.deepcopy(catalog)
            altered["sources"] = [item]
            with self.assertRaisesRegex(AssertionError, "只允许"):
                audit.validate_catalog(altered)
        self.assertFalse(audit.excluded_wnacg({
            "key": "unrelated", "name": "绅士会所", "repository": "other/source"}))

    def test_release_lock_can_identify_dedicated_source_without_repository_field(self):
        item = next(item for item in audit.load(
            audit.ROOT / "monitor/catalog.json")["sources"] if item["key"] == "wnacg")
        lock = {key: value for key, value in item.items() if key != "repository"}
        self.assertFalse(audit.excluded_wnacg(lock))
        with self.assertRaisesRegex(AssertionError, "只允许"):
            audit.validate_catalog({"schemaVersion": 1, "sources": [lock],
                                    "priorityRepositories": []})


if __name__ == "__main__":
    unittest.main()
