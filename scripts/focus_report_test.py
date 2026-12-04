from pathlib import Path
import tempfile
import unittest

import cloud_audit as audit
from focus_report import login_label, publish
from release_index_test import fixture


class LoginEvidenceTests(unittest.TestCase):
    def test_other_build_login_cannot_be_reused(self):
        records = {"build-a": {"source": {"stages": [{"path": "account.login", "status": "passed"}]}}}
        self.assertEqual(login_label(records, "build-a"), "通过")
        self.assertIn("未对该构建执行", login_label(records, "build-b"))

    def test_skipped_missing_or_mixed_login_stages_never_pass(self):
        for stages in (
            [],
            [{"path": "account.login", "status": "skipped", "category": "credentials_missing"}],
            [{"path": "account.login", "status": "passed"},
             {"path": "account.login", "status": "failed", "category": "auth_required"}],
        ):
            records = {"build": {"source": {"stages": stages}}}
            self.assertNotEqual(login_label(records, "build"), "通过")

    def test_report_rejects_other_client_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            record, = data["client-results.json"]["records"]
            audit.save(root / "monitor/focus.json", {"schemaVersion": 1, "buildIds": [record["id"]]})
            publish(root)
            path = root / "reports/FOCUS_RESULTS.md"
            expected = path.read_text(encoding="utf-8")
            self.assertIn("| fixture | 1.0.0／无 | example/source | 主订阅 | 通过／通过 | 未对该构建执行账号巡检 |", expected)
            self.assertNotIn("Next", expected)
            stale = {**record, "runtimeProfile": "venera-next"}
            for name, field, rows in (
                ("client-results.json", "records", [record, stale]),
                ("account-results.json", "sites", [{"records": [stale]}]),
            ):
                with self.subTest(artifact=name):
                    file = root / "data" / name
                    audit.save(file, {**data[name], field: rows})
                    with self.assertRaises(AssertionError):
                        publish(root)
                    self.assertEqual(path.read_text(encoding="utf-8"), expected)
                    audit.save(file, data[name])
