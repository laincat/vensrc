import json
from pathlib import Path
import tempfile
import unittest

import account_patrol as accounts
import account_relationship as evidence
import cloud_audit as audit


class AccountIsolationTests(unittest.TestCase):
    def test_private_output_and_errors_are_removed(self):
        private = "fixture-private-value"
        record = {
            "id": "a" * 64, "runtimeProfile": "venerax", "inputs": {"keyword": "漫画"},
            "source": {
                "key": "fixture", "sourceSha256": "a" * 64, "status": "failed",
                "traceFile": private, "data": {"password": private},
                "stages": [{
                    "path": "account.login", "status": "failed", "category": "auth_required",
                    "durationMs": 1, "reason": private, "output": {"value": private},
                }],
            },
        }
        clean = accounts.sanitized(record)
        self.assertNotIn(private, json.dumps(clean))
        self.assertEqual(clean, accounts.sanitized(clean))
        self.assertEqual(clean["source"]["stages"][0]["status"], "failed")

    def test_receipt_matches_passed_runner_stages_and_omits_private_values(self):
        private = 'private-comic-or-chapter-id'
        steps = [
            ('account.login', None),
            ('search.load', {'event': 'reading.search', 'count': 3}),
            ('comic.loadInfo', {'event': 'reading.detail', 'matches': True}),
            ('comic.loadEp', {'event': 'reading.episode', 'matches': True, 'count': 2}),
            ('image.download', {'event': 'reading.download', 'bytes': 100}),
            ('image.decode', {'event': 'reading.decode', 'width': 32, 'height': 48}),
        ]
        stages = []
        trace = []
        for index, (path, observation) in enumerate(steps):
            result = {'id': f'stage-{index + 1}', 'path': path, 'status': 'passed'}
            if observation:
                trace.append({'kind': 'trace', 'stage': path, **observation, 'private': private})
            stages.append(result)
            trace.append({'kind': 'stage.result', 'result': result.copy()})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'trace.jsonl'
            path.write_text('\n'.join(map(json.dumps, trace)), encoding='utf-8')
            clean = evidence.relationship({'stages': stages}, path, True)
            self.assertEqual(clean, {'searchCount': 3, 'detailFromSearch': True, 'episodeFromDetail': True,
                                     'downloadBytes': 100, 'imageWidth': 32, 'imageHeight': 48})
            self.assertNotIn(private, json.dumps(clean))
            self.assertFalse(any(evidence.relationship({'stages': stages[1:]}, path, True).values()))
            stages[3]['status'] = 'failed'
            clean = evidence.relationship({'stages': stages}, path, True)
            self.assertFalse(clean['episodeFromDetail'])
            self.assertEqual(clean['downloadBytes'], 0)
            self.assertEqual(clean['imageWidth'], 0)

    def test_sanitizer_allows_only_known_stage_labels_and_receipt_fields(self):
        private = 'fixture-private-value'
        record = {
            'id': 'a' * 64, 'runtimeProfile': 'venerax', 'inputs': {'keyword': '漫画'},
            'readingReceipt': {'details': private, 'imageWidth': private, 'searchCount': True},
            'source': {'key': 'fixture', 'version': '1.0.0', 'status': 'failed', 'stages': [
                {'path': 'settings.' + private, 'status': 'failed', 'category': private},
                {'path': 'search.load', 'status': 'failed', 'category': 'auth_required', 'reason': 'Not logged in'},
            ]},
        }
        clean = accounts.sanitized(record)
        self.assertNotIn(private, json.dumps(clean))
        self.assertFalse(any(clean['readingReceipt'].values()))
        self.assertEqual(clean['source']['stages'][1], {'path': 'search.load', 'status': 'failed',
                                                        'category': 'auth_required', 'loginRequired': True})
        self.assertEqual(clean, accounts.sanitized(clean))

    def test_account_whitelist_is_bound_to_reviewed_source_hash(self):
        catalog = audit.load(accounts.ROOT / "monitor/catalog.json")
        plan = audit.load(accounts.ROOT / "monitor/accounts.json")
        accounts.validate_plan(plan, catalog)
        altered = json.loads(json.dumps(plan))
        site = next(s for s in altered["sites"] if s.get("buildId"))
        site["key"] = "wrong_site"
        with self.assertRaises(AssertionError):
            accounts.validate_plan(altered, catalog)

    def test_secret_can_keep_the_old_key_after_the_source_key_is_renamed(self):
        secret = json.dumps({"copy_manga": {"credentials": {"username": "u", "password": "p"}}})
        site = {"key": "copy_manga_multi_accounts", "credentialKey": "copy_manga"}
        self.assertEqual(accounts.credentials_from_secret(secret, site),
                         {"username": "u", "password": "p"})
        self.assertEqual(accounts.credentials_from_secret(secret, {"key": "copy_manga"}),
                         {"username": "u", "password": "p"})
        plan = audit.load(accounts.ROOT / "monitor/accounts.json")
        accounts.validate_plan(plan, audit.load(accounts.ROOT / "monitor/catalog.json"))
        for site in plan["sites"]:
            if site.get("credentialKey"):
                self.assertNotEqual(site["credentialKey"], site["key"])
                self.assertTrue(site.get("buildId"))
        catalog = {"schemaVersion": 1, "priorityRepositories": [], "sources": [
            {"id": "a" * 64, "key": "k", "runtimeProfile": "venerax"}]}
        for bad in ("", "bad/key"):
            site = {"key": "k", "credentialKey": bad, "buildId": "a" * 64,
                    "secret": "PATROL_AUTH_FIXTURE", "loginReviewed": True}
            with self.subTest(credentialKey=bad), self.assertRaises(AssertionError):
                accounts.validate_plan({"schemaVersion": 1, "sites": [site]}, catalog)

    def test_all_catalog_sources_use_venerax_only(self):
        catalog = audit.load(accounts.ROOT / "monitor/catalog.json")
        for item in catalog["sources"]:
            self.assertEqual(item["runtimeProfile"], "venerax")
            self.assertEqual(item["verifyProfiles"], [])

    def test_login_failures_are_separate_from_reading_and_skips(self):
        payload = {
            "checkedAt": "2026-10-24", "cli": {"commit": "a" * 40, "clientProfiles": {"venerax": {}}},
            "sites": [
                {"site": "登录拒绝", "key": "fixture", "note": "旧源没有滑块验证流程", "records": [{
                    "runtimeProfile": "venerax", "source": {
                        "status": "failed", "stages": [
                            {"path": "account.login", "status": "failed", "category": "auth_required"},
                            {"path": "comic.loadInfo", "status": "failed", "category": "config_error"},
                            {"path": "comic.loadEp", "status": "skipped", "category": "dependency_failed"},
                        ],
                    },
                }]},
                {"site": "未执行站点", "key": "missing", "note": "未配置本站 Secret", "records": []},
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            accounts.render(payload, Path(directory))
            report = (Path(directory) / "reports/ACCOUNT_RESULTS.md").read_text(encoding="utf-8")
            self.assertIn("## 登录失败项", report)
            self.assertIn("## 登录未验证／跳过项", report)
            self.assertIn("account.login：需要登录；comic.loadInfo：源配置错误", report)
            self.assertIn("未测试 | 跳过", report)
            self.assertNotIn("首个失败类别", report)
            self.assertIn("## 已核对的登录流程差异", report)
            self.assertIn("旧源没有滑块验证流程", report)
            self.assertNotIn("Venera-Next", report)
            records = payload["sites"][0]["records"]
            records.append({**records[0], "runtimeProfile": "venera-next"})
            with self.assertRaisesRegex(AssertionError, "仅包含 VeneraX"):
                accounts.render(payload, Path(directory))
            self.assertEqual(audit.load(Path(directory) / "data/account-results.json")["sites"][0]["records"],
                             records[:1])

    def test_cookie_login_without_a_session_is_not_reported_as_passed(self):
        source = {"status": "partial", "stages": [{
            "path": "account.loginWithCookies.validate", "status": "skipped",
            "category": "credentials_missing",
        }]}
        self.assertEqual(accounts.login_stage(source)["status"], "skipped")
        payload = {
            "checkedAt": "2026-10-24", "cli": {"commit": "a" * 40, "clientProfiles": {"venerax": {}}},
            "sites": [{"site": "绅士漫画", "key": "wnacg", "note": "本站密码不再注入",
                       "records": [{"runtimeProfile": "venerax", "source": source}]}],
        }
        with tempfile.TemporaryDirectory() as directory:
            accounts.render(payload, Path(directory))
            report = (Path(directory) / "reports/ACCOUNT_RESULTS.md").read_text(encoding="utf-8")
            self.assertIn("登录跳过，不计通过", report)
            self.assertIn("跳过 | 未通过 | 部分通过", report)


if __name__ == "__main__":
    unittest.main()
