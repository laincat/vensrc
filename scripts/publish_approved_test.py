import hashlib
import json
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

import publish_approved as pub


def snapshot(rows):
    files = {n: json.dumps(rows.get(n, [])).encode() for n in pub.NAMES}
    assets = {n: {'sha256': hashlib.sha256(data).hexdigest(), 'count': len(rows.get(n, []))}
              for n, data in files.items()}
    sums = ''.join(f"{assets[n]['sha256']}  {n}\n" for n in sorted(assets))
    return files, assets, 'rolling-' + hashlib.sha256(sums.encode()).hexdigest()[:16]


class FrozenPublicationTest(unittest.TestCase):
    def setUp(self):
        self.commit, self.parent, self.head = 'a' * 40, 'b' * 40, 'c' * 40
        source = f'https://raw.githubusercontent.com/{pub.REPO}/{self.parent}/sources/wnacg.js'
        self.mod = dict(key='wnacg', version='1', url=source)
        self.row = dict(key='upstream', version='1', url='https://example.org/upstream.js')
        old = {'mods.json': [self.mod], 'extended.json': [self.row]}
        new = {'index.json': [dict(self.row, description='新说明')]}
        self.previous, previous_assets, self.previous_tag = snapshot(old)
        self.current, assets, self.tag = snapshot(new)
        self.manifest = dict(previousTag=self.previous_tag, previousCommit=self.parent,
                             modGaps=[dict(key='wnacg', categories=['timeout'], transient=True)],
                             previousBatch='reports/batches/old', assets=assets, previousAssets=previous_assets,
                             changes=[dict(key='upstream', reason='近期访问量上升'), dict(key='wnacg', reason='未通过巡检')],
                             checkedAt='2026-06-01T02:00:00Z', runUrl=f'https://github.com/{pub.REPO}/actions/runs/11',
                             accessRunUrl=f'https://github.com/{pub.REPO}/actions/runs/12')
        self.enterContext(patch.dict(os.environ, GITHUB_EVENT_NAME='workflow_dispatch', GITHUB_REF='refs/heads/main',
                                     GITHUB_REPOSITORY=pub.REPO, GITHUB_ACTOR='reviewer', GITHUB_SHA=self.head,
                                     APPROVED_TAG=self.tag, APPROVED_COMMIT=self.commit))
        self.git = self.enterContext(patch.object(pub.subprocess, 'check_output', side_effect=self.git_output))
        self.ancestry = self.enterContext(patch.object(pub.subprocess, 'run'))
        self.api = self.enterContext(patch.object(pub, 'api', side_effect=self.lookup))
        self.public = self.enterContext(patch.object(pub, 'download', side_effect=AssertionError('Unexpected public download')))

    def git_output(self, args, **kwargs):
        if args == ['git', 'rev-parse', 'HEAD']:
            return self.head + '\n'
        if args[:3] == ['git', 'rev-parse', '--verify']:
            return b'same-tree\n'
        self.assertEqual(args[:3], ['git', 'cat-file', 'blob'])
        ref, path = args[3].split(':')
        folder, name = path.rsplit('/', 1)
        if ref == self.parent:
            self.assertEqual(folder, 'reports/batches/old')
            return self.previous[name]
        self.assertEqual((ref, folder), (self.commit, 'reports/batches/' + self.tag))
        return json.dumps(self.manifest).encode() if name == 'manifest.json' else self.current[name]

    def lookup(self, path):
        if path == f'repos/{pub.REPO}/compare/{self.commit}...main':
            return {'merge_base_commit': {'sha': self.commit}}
        if path.endswith('/commits/' + self.previous_tag):
            return {'sha': self.parent}
        if path == 'users/reviewer':
            return {'type': 'User'}
        raise AssertionError(path)

    def load(self):
        return pub.FrozenBatch.load(self.tag, self.commit)

    def test_notes_from_pinned_delta(self):
        batch = self.load()
        self.assertEqual(batch.files, self.current)
        for text in ('订阅归属、说明', '近期访问量上升', '`wnacg` 移除', '未通过巡检', self.manifest['runUrl'],
                     self.manifest['accessRunUrl'], self.tag, self.previous_tag, self.commit,
                     'latest/download/mods.json', self.manifest['assets']['index.json']['sha256']):
            self.assertIn(text, batch.notes)
        self.assertEqual([c.args[0] for c in self.ancestry.call_args_list], [
            ['git', 'merge-base', '--is-ancestor', self.commit, self.head],
            ['git', 'merge-base', '--is-ancestor', self.parent, self.commit]])

    def test_declared_mod_gap_is_written_into_release_notes(self):
        self.assertIn('本批 MOD 缺：wnacg（timeout，瞬时）', self.load().notes)

    def test_undeclared_or_non_transient_mod_removal_fails_before_release(self):
        for gaps in ([], [dict(key='wnacg', categories=['contract_violation'], transient=False)],
                     [dict(key='wnacg', categories=['timeout', 'contract_violation'], transient=True)],
                     [dict(key='wnacg', categories=[], transient=True)],
                     [dict(key='toomics', categories=['timeout'], transient=True)]):
            with self.subTest(gaps=gaps), patch.dict(self.manifest, modGaps=gaps), \
                    patch.object(pub, 'gh', side_effect=AssertionError('Unexpected release operation')), \
                    self.assertRaises(ValueError):
                pub.publish()

    def test_batch_notes_are_written_into_release_notes(self):
        self.manifest['notes'] = ['「Lanraragi · Vensrc MOD」1.3.2：相对上游 1.3.1 只改默认实例地址。']
        notes = self.load().notes
        self.assertIn('### 本批说明', notes)
        self.assertIn('- 「Lanraragi · Vensrc MOD」1.3.2：相对上游 1.3.1 只改默认实例地址。', notes)
        # 没有说明时不多出一段空标题。
        self.assertNotIn('### 本批说明', pub.note_section({}))
        self.assertEqual(pub.note_section({'notes': ['  ', '']}), '')

    def test_manifest_and_snapshot_mismatches_fail_before_writes(self):
        original = self.manifest['changes']
        with patch.object(pub, 'gh', side_effect=AssertionError('Unexpected release operation')):
            for changes in (original[:1], original + [dict(key='extra', reason='理由')], original * 2,
                            [dict(key='wnacg', reason=' '), original[0]]):
                with self.subTest(changes=changes), patch.dict(self.manifest, changes=changes), self.assertRaises(ValueError):
                    pub.publish()
            for files in (self.current, self.previous):
                with patch.dict(files, {'mods.json': b'null'}), self.assertRaisesRegex(ValueError, 'hash differs'):
                    pub.publish()
            self.manifest['previousAssets']['mods.json']['count'] += 1
            with self.assertRaisesRegex(ValueError, 'count differs'):
                pub.publish()

    def test_unreviewed_tree_and_non_main_approval(self):
        self.git.side_effect = [self.head + '\n', b'approved', b'changed']
        with self.assertRaisesRegex(ValueError, 'Reviewed batch changed'):
            self.load()
        self.git.side_effect = self.git_output
        self.api.side_effect = lambda path: {'merge_base_commit': {'sha': self.parent}}
        with self.assertRaisesRegex(ValueError, 'outside main history'):
            self.load()
        self.ancestry.side_effect = subprocess.CalledProcessError(1, 'merge-base')
        with self.assertRaises(subprocess.CalledProcessError):
            self.load()

    def test_mod_lane_and_cross_asset_duplicates(self):
        for rows in ({'mods.json': [self.row]}, {'index.json': [self.mod]},
                     {'mods.json': [dict(self.mod, url=self.mod['url'].replace(self.parent, 'main'))]},
                     {'index.json': [self.row], 'extended.json': [self.row]}):
            files, specs, tag = snapshot(rows)
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                pub.frozen_rows(files, pub.asset_specs(specs), tag, check_lanes=True)
        files, specs, tag = snapshot({'mods.json': [self.mod]})
        self.assertEqual(set(pub.frozen_rows(files, pub.asset_specs(specs), tag, check_lanes=True)), {'wnacg'})
        with self.assertRaisesRegex(ValueError, 'Wrong content tag'):
            pub.frozen_rows(files, pub.asset_specs(specs), self.tag)

    def test_public_cache_retries_are_bounded(self):
        with patch.object(pub.time, 'sleep') as wait:
            self.public.side_effect = [b'stale', b'fresh']
            pub.verify_public_files({'mods.json': b'fresh'})
            self.assertEqual(wait.call_count, 1)
            self.public.side_effect = [b'stale'] * pub.PUBLIC_ATTEMPTS
            with self.assertRaisesRegex(ValueError, 'Public latest download differs'):
                pub.verify_public_files({'mods.json': b'fresh'})
            self.assertEqual(wait.call_count, pub.PUBLIC_ATTEMPTS)
        # 等待总时长至少两分钟：CDN 切换 Latest 的旧缓存常见 1–2 分钟。
        paused = sum(min(5 * (n + 1), 15) for n in range(pub.PUBLIC_ATTEMPTS - 1))
        self.assertGreaterEqual(paused, 120)

    def test_previous_public_download_failure_prevents_writes(self):
        assets = [dict(id=i, name=n, size=len(self.previous[n]), digest='sha256:' + meta['sha256'])
                  for i, (n, meta) in enumerate(self.manifest['previousAssets'].items(), 1)]
        prior = dict(id=10, tag_name=self.previous_tag, draft=False, prerelease=False, target_commitish=self.parent,
                     assets=assets, body='prior notes')
        self.api.side_effect = lambda path: prior if path.endswith('/latest') else self.lookup(path)
        self.public.side_effect = lambda url: self.previous[url.rsplit('/', 1)[1]] if not url.endswith('mods.json') else b'stale'
        with (patch.object(pub, 'list_releases', return_value=[prior]), patch.object(pub.time, 'sleep'),
              patch.object(pub, 'gh', side_effect=AssertionError('Unexpected write')),
              self.assertRaisesRegex(ValueError, 'Public latest download differs: mods.json')):
            pub.publish()

    def test_switch_and_cleanup_are_bracketed_by_public_byte_checks(self):
        def record(i, tag, commit, files, specs):
            assets = [dict(id=j, name=n, size=len(files[n]), digest='sha256:' + specs[n]['sha256'])
                      for j, n in enumerate(pub.NAMES, 1)]
            return dict(id=i, tag_name=tag, assets=assets, draft=False, prerelease=False, target_commitish=commit,
                        html_url='https://example.org/release', body='old notes')

        prior = record(1, self.previous_tag, self.parent, self.previous, self.manifest['previousAssets'])
        candidate = record(2, self.tag, self.commit, self.current, self.manifest['assets'])
        inventory, latest, checks = [prior], prior, []

        def public(url):
            name = url.removeprefix(f'https://github.com/{pub.REPO}/releases/latest/download/')
            checks.append((latest['id'], name))
            return (self.previous if latest == prior else self.current)[name]

        def verified(i):
            self.assertEqual(checks[-3:], [(i, n) for n in pub.NAMES])

        def lookup(path):
            if path.endswith('/latest'):
                return latest
            if path.endswith('/commits/' + self.tag):
                return {'sha': self.commit}
            if '/matching-refs/' in path:
                return []
            if '/git/ref/tags/' in path:
                return {'object': {'sha': self.parent}}
            if path.endswith('/releases/1'):
                return prior
            return self.lookup(path)

        def gh(*args):
            nonlocal latest
            if args[:2] == ('release', 'create'):
                verified(1)
                candidate['draft'] = True
                inventory.append(candidate)
            elif args[:2] == ('release', 'upload'):
                self.assertEqual({Path(p).name: Path(p).read_bytes() for p in args[-3:]}, self.current)
            elif args[:2] == ('release', 'download'):
                directory = Path(args[-1])
                directory.mkdir()
                for n, data in self.current.items():
                    (directory / n).write_bytes(data)
            elif args[:2] == ('release', 'edit'):
                candidate['body'] = Path(args[-1]).read_text(encoding='utf8')
                candidate['draft'] = False
                latest = candidate
            else:
                self.assertEqual(args, ('api', '--method', 'DELETE', f'repos/{pub.REPO}/releases/1'))
                verified(2)
                inventory.remove(prior)
                checks.clear()

        self.api.side_effect, self.public.side_effect = lookup, public
        with patch.object(pub, 'gh', side_effect=gh), patch.object(pub, 'list_releases', side_effect=lambda: inventory.copy()):
            pub.publish()
        self.assertEqual(inventory, [candidate])
        verified(2)

    def test_live_rerun_after_old_release_is_gone(self):
        batch = self.load()
        assets = [dict(id=i, name=n, size=len(self.current[n]), digest='sha256:' + digest)
                  for i, (n, (_, digest)) in enumerate(batch.assets.items(), 1)]
        record = dict(id=12, tag_name=self.tag, draft=False, prerelease=False, target_commitish=self.commit,
                      assets=assets, html_url='https://example.org/release', body=batch.notes)

        def lookup(path):
            if path.endswith('/latest'):
                return record
            if path.endswith('/commits/' + self.tag):
                return {'sha': self.commit}
            if '/matching-refs/' in path:
                return [{'ref': 'refs/tags/' + self.tag}]
            return self.lookup(path)

        def gh(*args):
            if args[:2] == ('release', 'download'):
                self.assertEqual(args[2], self.tag)
                directory = Path(args[-1])
                directory.mkdir()
                for name, data in self.current.items():
                    (directory / name).write_bytes(data)
                return b''
            self.fail(f'Unexpected release command {args}')

        def public(url):
            base = f'https://github.com/{pub.REPO}/releases/latest/download/'
            self.assertTrue(url.startswith(base))
            return self.current[url.removeprefix(base)]

        self.public.side_effect = public
        self.api.side_effect = lookup
        with patch.object(pub, 'gh', side_effect=gh), patch.object(pub, 'list_releases', return_value=[record]):
            pub.publish()


if __name__ == '__main__':
    unittest.main()
