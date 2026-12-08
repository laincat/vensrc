import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import freeze_patrol as freeze
import subscription_lanes


class FreezeTest(unittest.TestCase):
    def test_binding(self):
        base = dict(runUrl='https://github.com/example/project/actions/runs/83', runAttempt='2',
                    checkedAt='2026-12-04T16:00:00+00:00', ref='refs/heads/main', cli={'commit': 'test'})
        access = dict(patrolRunUrl=base['runUrl'], diagnosticRunUrl=base['runUrl'][:-2] + '84',
                      checkedAt=base['checkedAt'], cli=base['cli'])
        freeze.bind(base, base, base, access)
        for index, change in ((1, {'runAttempt': '1'}), (2, {'runUrl': 'elsewhere'}),
                              (2, {'checkedAt': '2026-12-04T12:00:00+00:00'}),
                              (3, {'checkedAt': '2026-12-04T15:00:00+00:00'}),
                              (3, {'patrolRunAttempt': '3'})):
            inputs = [base.copy(), base.copy(), base.copy(), access.copy()]
            inputs[index].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                freeze.bind(*inputs)

    def test_single_account_addition_preserves_prior_rows_and_rejects_other_attempt(self):
        previous = {'index.json': b'[ {"key":"a"} ]', 'extended.json': b'[{"key":"b"}]', 'mods.json': b'[]'}
        m = dict(previousAssets=freeze.identity(previous)[0], runUrl='run', runAttempt='1',
                 changes=[dict(key='a', reason='removed'), dict(key='p', reason='login')])
        proof = dict(channel='extended', runUrl='run', runAttempt='1')
        e = dict(keys={'p': dict(eligibility='authenticated', asset='extended.json', readingProof=proof)})
        files = {'extended.json': freeze.encoded([dict(key='p', description='需登录')]),
                 'manifest.json': freeze.encoded(m), 'evidence.json': freeze.encoded(e)}
        result = freeze.account_addition(files, previous, 'p')
        self.assertEqual(result['index.json'], previous['index.json'])
        self.assertEqual(result['mods.json'], previous['mods.json'])
        self.assertEqual([r['key'] for r in json.loads(result['extended.json'])], ['b', 'p'])
        self.assertEqual(json.loads(result['manifest.json'])['changes'], [m['changes'][1]])
        proof['runAttempt'] = '2'
        files['evidence.json'] = freeze.encoded(e)
        with self.assertRaises(ValueError):
            freeze.account_addition(files, previous, 'p')

    def test_mod_fallback(self):
        def item(build, version, repository):
            return dict(key='hachiraw', id=build, version=version, repository=repository,
                        url=f"https://raw.githubusercontent.com/{repository}/{'a' * 40}/sources/hachiraw.js")
        upstream = item('up', '9.0.0', 'another/repo')
        old, new = [item(build, version, 'laincat/vensrc') for build, version in [('old', '1.0.0'), ('new', '2.0.0')]]
        stages = [dict(path=p, status='passed') for p in ('search.load', 'source.load', 'comic.loadInfo',
                                                          'comic.loadEp', 'image.download', 'image.decode')]
        records = {i['id']: {'source': {'status': 'partial', 'stages': stages.copy()}} for i in (old, new, upstream)}
        def select():
            return freeze.choose('hachiraw', [upstream, old, new], {'buildId': 'up'}, records,
                                 {'hachiraw'}, {'versions': {}}, {'hachiraw'})
        self.assertEqual(select(), new)
        records['new']['source']['stages'].pop()
        self.assertEqual(select(), old)
        records['old']['source']['stages'].clear()
        self.assertIsNone(select())
        self.assertIsNone(freeze.choose('jmx', [{'id': 'jmx'}], None, {}, set(), {}, set()))
        self.assertEqual(freeze.choose('jmx', [{'id': 'jmx'}], {'buildId': 'jmx'}, {}, set(), {}, set()), {'id': 'jmx'})

    def test_missing_lock_and_failed_login_are_different_reasons(self):
        account = {'records': [{'source': {'status': 'partial'}}]}
        candidates = [{'id': 'a' * 64}]
        self.assertEqual(freeze.absent_causes(None, candidates, account),
                         ['本轮没有该 key 的锁定记录（候选未选中）'])
        self.assertIn('不在本轮审阅目录',
                      freeze.absent_causes({'buildId': 'b' * 64}, candidates, account)[0])
        self.assertEqual(freeze.absent_causes({'buildId': 'a' * 64, 'readingProof': {'mode': 'authenticated'}},
                                              candidates, account), [])
        self.assertEqual(freeze.absent_causes({'buildId': 'a' * 64}, candidates, account),
                         ['同轮登录阅读凭据未通过（partial）'])

    def test_readback(self):
        raw = b"key = 'k'\nname = 'Declared'\nversion = '1.0.0'\nminAppVersion = '1.0.0'\n"
        digest = freeze.audit.sha(raw)
        item = dict(key='k', name='Index alias', version='1.0.0', minAppVersion='1.0.0', repository='org/source',
                    url='https://raw.githubusercontent.com/org/source/' + 'a' * 40 + '/source.js', id=digest, sha256=digest)
        source = dict(key='k', name='Declared', version='1.0.0', sourceSha256=digest)
        self.assertEqual(freeze.readback(item, source, lambda _: raw)['declared']['name'], 'Declared')
        for changed, content in ((source, raw + b' '), ({**source, 'version': '2'}, raw)):
            with self.assertRaises(ValueError):
                freeze.readback(item, changed, lambda _: content)

    def test_membership_order_changes_and_checksums(self):
        old = {'index.json': b'[{"key":"z"},{"key":"x"},{"key":"b"}]', 'extended.json': b'[]', 'mods.json': b'[] '}
        selected = {k: (channel, {'key': k}) for k, channel in [('a', 'index.json'), ('x', 'extended.json'), ('z', 'index.json')]}
        decisions = {k: {'reason': 'decision ' + k} for k in 'azxb'}
        files, changes = freeze.assemble(old, selected, decisions)
        self.assertEqual(json.loads(files['index.json']), [{'key': 'z'}, {'key': 'a'}])
        self.assertEqual(files['mods.json'], old['mods.json'])
        self.assertEqual([c['key'] for c in changes], ['a', 'b', 'x'])
        metadata, sums, tag = freeze.identity(files)
        self.assertEqual(metadata['extended.json']['count'], 1)
        self.assertEqual(sums.splitlines()[0].split()[-1], b'extended.json')
        self.assertEqual(tag, 'rolling-' + freeze.audit.sha(sums)[:16])

    def test_crlf_checkout_validated_against_git_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ('data', 'reports', 'subscriptions'):
                (root / folder).mkdir()
            def git_file(_, commit, name):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'tracked\r\n')
                return b'tracked\n'
            def validate(view):
                self.assertEqual((view / 'monitor/accounts.json').read_bytes(), b'tracked\n')
                self.assertEqual((view / 'data/audit-status.json').read_bytes(), b'artifact\r\n')
                return True
            (root / 'data/audit-status.json').write_bytes(b'artifact\r\n')
            with patch.object(freeze, 'blob', side_effect=git_file), patch.object(freeze.release_index, 'validate', side_effect=validate):
                self.assertTrue(freeze.validated_round(root, 'a' * 40))
            self.assertEqual((root / 'monitor/accounts.json').read_bytes(), b'tracked\r\n')
            with patch.object(freeze, 'blob', return_value=b'other\n'), self.assertRaises(ValueError):
                freeze.validated_round(root, 'a' * 40)

    def test_pinned_heat_and_previous_assets(self):
        root = Path(__file__).resolve().parents[1]
        import subprocess
        if subprocess.run(['git', '-C', str(root), 'cat-file', '-e', freeze.HEAT_COMMIT],
                          capture_output=True).returncode:
            self.skipTest('Historical Git objects unavailable in this checkout')
        heat = freeze.heat_table(root)
        self.assertEqual(heat['Komiic']['site'], 'komiic.com')
        self.assertFalse(heat['Komiic']['qualified'])
        self.assertTrue(heat['jmx']['qualified'])
        tag, commit, batch = freeze.subscription_lanes.baseline(root)
        prior = {n: freeze.blob(root, commit, f'{batch}/{n}') for n in freeze.ASSETS}
        self.assertEqual(freeze.identity(prior)[-1], tag, '批次的清单与自身内容标签必须一致')

    def test_empty_output_only(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(freeze, 'generate', return_value={'content-tag.txt': b'tag\n'}):
            output = Path(tmp) / 'output'
            output.mkdir()
            self.assertEqual(freeze.freeze(Path(tmp), output), 'tag')
            with self.assertRaises(ValueError):
                freeze.freeze(Path(tmp), output)
            self.assertEqual((output / 'content-tag.txt').read_bytes(), b'tag\n')


    def test_mod_gap_needs_explicit_allowance_and_reports_categories(self):
        mods = set(subscription_lanes.MOD_KEYS)
        records = {'b1': {'source': {'key': 'toomics', 'stages': [
            {'path': 'search.load', 'status': 'failed', 'category': 'timeout'},
            {'path': 'comic.loadEp', 'status': 'passed'}]}}}
        self.assertEqual(freeze.check_mod_set(mods, records), [])
        without = mods - {'toomics'}
        with self.assertRaises(ValueError):
            freeze.check_mod_set(without, records)  # 缺 key 又没给参数 → 失败
        gaps = freeze.check_mod_set(without, records, {'toomics'})
        self.assertEqual(gaps, [{'key': 'toomics', 'categories': ['timeout'], 'transient': True}])
        for allowed in ({'toomics', 'wnacg'}, {'wnacg'}, set()):
            with self.subTest(allowed=allowed), self.assertRaises(ValueError):
                freeze.check_mod_set(without, records, allowed)  # 多给或少给都失败
        with self.assertRaises(ValueError):
            freeze.check_mod_set(mods | {'not_a_mod'}, records)  # MOD_KEYS 之外的 key 一律失败
        records['b1']['source']['stages'][0]['category'] = 'contract_violation'
        self.assertFalse(freeze.check_mod_set(without, records, {'toomics'})[0]['transient'])

if __name__ == '__main__':
    unittest.main()
