import copy
import json
import unittest

import publish_approved as publisher
from rolling_release_archive import retire


class RetentionTest(unittest.TestCase):
    def setUp(self):
        self.records = {i: dict(id=i, tag_name=f'rolling-{i:016x}', assets=[], draft=i == 1,
                                prerelease=False, target_commitish='abc') for i in (1, 2, 3)}
        self.current = self.records[3]
        self.deleted = []

    def cleanup(self, verify=None):
        def api(path):
            if '/git/ref/' in path:
                return {'object': {'sha': 'abc'}}
            if path.endswith('/latest'):
                return self.current
            return self.records[int(path.split('/')[-1])]

        def delete(command, method, verb, path):
            self.assertEqual((command, method, verb), ('api', '--method', 'DELETE'))
            key = int(path.split('/')[-1])
            del self.records[key]
            self.deleted.append(key)

        return retire('example/repo', copy.deepcopy(list(self.records.values())), self.current,
                      list_releases=lambda: list(self.records.values()), api=api, gh=delete,
                      verify_latest=verify or (lambda: self.current))

    def test_draft_public_and_retry(self):
        self.cleanup()
        self.assertEqual(self.deleted, [1, 2])
        self.assertEqual(self.cleanup(), [])

    def test_changed_target_stops_deletion(self):
        def change():
            self.records[1]['tag_name'] = 'other'
            return self.current
        with self.assertRaisesRegex(ValueError, 'inventory changed'):
            self.cleanup(change)
        self.assertEqual(self.deleted, [])

    def test_failed_latest_check_preserves_all(self):
        with self.assertRaises(ValueError):
            self.cleanup(lambda: self.records[2])
        self.assertEqual(self.deleted, [])

    def test_snapshot_notes(self):
        old = {'index.json': json.dumps([{'key': 'a', 'version': '1'}, {'key': 'b', 'version': '1'}])}
        new = {'extended.json': json.dumps([{'key': 'a', 'version': '2'}, {'key': 'c', 'version': '1'}])}
        notes = publisher.changelog(old, new)
        for text in ('`a` 变更 index.json · 1 → extended.json · 2', '`b` 移除', '`c` 新增'):
            self.assertIn(text, notes)
        self.assertIn('无变更', publisher.changelog(old, old))
