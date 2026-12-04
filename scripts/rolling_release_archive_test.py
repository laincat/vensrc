import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import rolling_release_archive as archive


class RollingReleaseArchiveTests(unittest.TestCase):
    def setUp(self):
        self.repo = 'example/source'
        self.body = b'[]\n'
        self.releases = {}
        for key, tag in enumerate(('rolling-' + 'a'*16, 'rolling-' + 'b'*16, 'rolling-' + 'c'*16, 'v1.0', 'rolling-' + 'd'*16), 1):
            self.releases[key] = {'id': key, 'tag_name': tag, 'draft': key == 5,
                                  'prerelease': False, 'immutable': False, 'target_commitish': 'main',
                                  'name': tag, 'body': '', 'updated_at': 'old', 'assets': [
                                      {'id': key+10, 'name': 'index.json', 'size': len(self.body),
                                       'digest': 'sha256:' + hashlib.sha256(self.body).hexdigest()}]}
        self.latest_id = 1
        self.edits = []
        self.verifications = 0
        self.fail_verification = None
        self.concurrent = False
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.backup = Path(directory.name)

    def api(self, path):
        if '/git/ref/tags/' in path:
            return {'object': {'sha': 'fixed'}}
        key = path.split('/')[-1]
        return copy.deepcopy(self.releases[self.latest_id if key == 'latest' else int(key)])

    def gh(self, *args):
        self.assertEqual(args[:3], ('api', '--method', 'PATCH'))
        key = int(args[3].split('/')[-1]); value = args[5] == 'draft=true'
        self.assertEqual(args[6:], ('-f', 'make_latest=false'))
        self.edits.append((key, value))
        self.releases[key]['draft'] = value
        return json.dumps(self.releases[key]).encode()

    def verify_latest(self):
        self.verifications += 1
        if self.verifications == self.fail_verification:
            raise ValueError('Public hash failed')
        if self.concurrent:
            self.releases[3]['body'] = 'changed by another actor'

    def archive(self, download=None):
        return archive.retire(self.repo, archive.public_rolling(copy.deepcopy(list(self.releases.values()))),
                              self.api('repos/example/source/releases/latest'),
                              list_releases=lambda: copy.deepcopy(list(self.releases.values())),
                              api=self.api, gh=self.gh, download=download or (lambda url: self.body),
                              verify_latest=self.verify_latest, backup=self.backup)

    def test_moves_only_public_rolling_after_backup_and_verification(self):
        original = copy.deepcopy(self.releases)
        tags = self.archive()
        self.assertEqual(tags, [original[i]['tag_name'] for i in (2, 3)])
        self.assertEqual(self.edits, [(2, True), (3, True)])
        self.assertEqual(self.verifications, 3)
        for key in (1, 4, 5):
            self.assertEqual(self.releases[key], original[key])
        for key in (2, 3):
            root = self.backup / original[key]['tag_name']
            self.assertEqual((root / 'index.json').read_bytes(), self.body)
            self.assertEqual(json.loads((root / 'release.json').read_bytes()), original[key])
            self.assertEqual(self.releases[key], {**original[key], 'draft': True})

    def test_public_validation_failure_never_edits_old_releases(self):
        self.fail_verification = 1
        with self.assertRaisesRegex(ValueError, 'Public hash failed'):
            self.archive()
        self.assertEqual(self.edits, [])

    def test_late_backup_failure_never_edits_old_releases(self):
        with self.assertRaisesRegex(ValueError, 'backup differs'):
            self.archive(lambda u: b'invalid' if 'rolling-'+'c'*16 in u else self.body)
        self.assertEqual(self.edits, [])

    def test_concurrent_metadata_change_never_edits_old_releases(self):
        self.concurrent = True
        with self.assertRaisesRegex(ValueError, 'changed during archival'):
            self.archive()
        self.assertEqual(self.edits, [])

    def test_concurrent_latest_change_never_edits_old_releases(self):
        self.verify_latest = lambda: setattr(self, 'latest_id', 3)
        with self.assertRaisesRegex(ValueError, 'Latest changed'):
            self.archive()
        self.assertEqual(self.edits, [])

    def test_failure_after_first_transition_restores_draft_without_switching_latest(self):
        original = copy.deepcopy(self.releases)
        self.fail_verification = 2
        with self.assertRaisesRegex(ValueError, 'Public hash failed'):
            self.archive()
        self.assertEqual(self.edits, [(2, True), (2, False)])
        self.assertEqual(self.releases, original)
        self.assertEqual(self.latest_id, 1)
