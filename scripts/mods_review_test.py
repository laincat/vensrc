from pathlib import Path
import unittest

import cloud_audit as audit


class FirstModReviewTests(unittest.TestCase):
    def test_review_snapshot_is_complete_and_disjoint(self):
        root = Path(__file__).resolve().parents[1]
        review = audit.load(root / 'data/mods-first-review.json')
        # The review ledger is immutable after the first release. Rolling indexes
        # change on every patrol, so verify the ledger without pinning future releases.
        entries = review['entries']
        self.assertEqual(len(entries), len({row['key'] for row in entries}))
        self.assertEqual({row['key']: row['from'] for row in entries if row['to'] == 'mods'},
                         {'hot_manga': 'main', 'wnacg': 'extended'})
        for channel, count in review['counts'].items():
            self.assertEqual(sum(row['to'] == channel for row in entries), count)
