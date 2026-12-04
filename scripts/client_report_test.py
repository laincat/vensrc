from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cloud_audit as audit
from release_index_test import fixture


class ClientReportTests(unittest.TestCase):
    def test_report_counts_skipped_core_stages_and_rejects_comparison_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            catalog = audit.load(root / "monitor/catalog.json")
            payload = {**data["client-results.json"], "checkedAt": data["audit-status.json"]["checkedAt"]}
            record, = payload["records"]
            source = record["source"]
            self.assertTrue(audit.core(source))
            source["status"] = "partial"
            next(stage for stage in source["stages"] if stage["path"] == "image.decode")["status"] = "skipped"
            self.assertFalse(audit.core(source))
            with patch.object(audit, "ROOT", root):
                audit.publish_clients(payload, catalog, root)
                report = (root / "reports/CLIENT_RESULTS.md").read_text(encoding="utf-8")
                self.assertIn("| VeneraX | 1 | 0 | 0 | 1 | 0 | 0 | 1 |", report)
                self.assertIn("未通过／部分通过", report)
                self.assertNotIn("Next", report)
                comparison = {**record, "runtimeProfile": "venera-next"}
                for field in ("records", "clientRecords"):
                    with self.subTest(field=field), self.assertRaises(AssertionError):
                        audit.publish_clients({**payload, field: [comparison]}, catalog, root)
            self.assertEqual(audit.load(root / "data/client-results.json")["records"], [record])
