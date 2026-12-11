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

    def test_self_hosted_mod_is_accepted_on_contract_level(self):
        """自托管 MOD 的默认实例可能指向用户自己的地址，CI 连不上也要靠契约级验收收录。"""
        build = dict(key='lanraragi', id='b' * 64, version='1.0.0', repository='laincat/vensrc',
                     selfHosted=True,
                     url=f"https://raw.githubusercontent.com/laincat/vensrc/{'a' * 40}/sources/lanraragi.js")
        stages = [dict(path=p, status='passed') for p in
                   ('source.load', 'settings', 'configuration.apply')]
        stages[1]['output'] = {'keys': ['api', 'apiKey']}
        records = {build['id']: {'source': {'status': 'selfhosted-unverified', 'stages': stages}}}

        def select():
            return freeze.choose('lanraragi', [build], None, records, {'lanraragi'}, {'versions': {}}, set())

        self.assertEqual(select(), build)
        # 演示实例（这里是 127.0.0.1）连不上不算失败，但契约级不完整就不能进 MOD。
        stages[1]['output'] = {'keys': ['api']}
        self.assertIsNone(select())
        stages[1]['output'] = {'keys': ['api', 'apiKey']}
        stages[2]['status'] = 'failed'
        self.assertIsNone(select())

    def test_non_self_hosted_mod_still_needs_reading_proof(self):
        """普通 MOD 不能靠挂一个 selfHosted 就把阅读门槛绕过去：无 core、无凭据仍然拒。"""
        build = dict(key='lanraragi', id='c' * 64, version='1.0.0', repository='laincat/vensrc',
                     url=f"https://raw.githubusercontent.com/laincat/vensrc/{'a' * 40}/sources/lanraragi.js")
        stages = [dict(path=p, status='passed') for p in
                   ('source.load', 'settings', 'configuration.apply')]
        stages[1]['output'] = {'keys': ['api', 'apiKey']}
        records = {build['id']: {'source': {'status': 'failed', 'stages': stages}}}

        def select(self_hosted=None):
            candidate = dict(build)
            if self_hosted is not None:
                candidate['selfHosted'] = self_hosted
            return freeze.choose('lanraragi', [candidate], None, records,
                                 {'lanraragi'}, {'versions': {}}, set())

        # 非自托管：契约级过得再干净也不能代替核心链路或同轮阅读凭据。
        self.assertIsNone(select())
        self.assertIsNone(select(self_hosted=False))
        # 同一份契约级证据，声明为自托管后才能进 MOD。
        self.assertEqual(select(self_hosted=True)['selfHosted'], True)

    def test_self_hosted_mod_note_goes_to_the_release_log(self):
        """自托管 MOD 的「相对上游改了什么」要跟着更新日志发，且不重复订阅说明里的引用源前缀。"""
        builds = {
            'lanraragi': dict(key='lanraragi', id='d' * 64, name='Lanraragi · Vensrc MOD',
                              version='1.3.2', selfHosted=True),
            'plain': dict(key='plain', id='e' * 64, name='普通源', version='1.0.0'),
        }
        notes = {'d' * 64: '引用源：laincat/vensrc。相对上游 1.3.1 只改默认实例地址。',
                 'e' * 64: '引用源：other/repo。普通源说明。'}
        self.assertEqual(freeze.mod_notes(builds, {'lanraragi', 'plain'}, notes),
                         ['「Lanraragi · Vensrc MOD」1.3.2：相对上游 1.3.1 只改默认实例地址。'])
        # 非自托管的 MOD 不走这条：它靠阅读证据进 mods，日志里写的是巡检结论。
        self.assertEqual(freeze.mod_notes(builds, set(), notes), [])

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


    def gap_fixture(self, categories=('timeout',)):
        mods = set(subscription_lanes.MOD_KEYS)
        records = {'b1': {'source': {'key': 'toomics', 'stages': [
            *({'path': 'search.load', 'status': 'failed', 'category': category} for category in categories),
            {'path': 'comic.loadEp', 'status': 'passed'}]}}}
        return mods, mods - {'toomics'}, records

    def test_missing_mod_without_allowance_fails(self):
        mods, without, records = self.gap_fixture()
        self.assertEqual(freeze.check_mod_set(mods, records), [])
        with self.assertRaises(ValueError) as caught:
            freeze.check_mod_set(without, records)
        self.assertIn('缺：toomics', str(caught.exception))

    def test_allowance_matching_gap_passes_and_is_recorded(self):
        _, without, records = self.gap_fixture()
        gaps = freeze.check_mod_set(without, records, {'toomics'})
        self.assertEqual(gaps, [{'key': 'toomics', 'categories': ['timeout'], 'transient': True}])
        manifest, evidence = freeze.record_mod_gaps({'changes': []}, {'keys': {}}, gaps)
        self.assertEqual(manifest['modGaps'], gaps)
        self.assertEqual(evidence['modGaps'], gaps)
        self.assertEqual(json.loads(freeze.encoded(manifest))['modGaps'][0]['key'], 'toomics')
        empty = freeze.record_mod_gaps({}, {}, [])
        self.assertNotIn('modGaps', empty[0])
        self.assertNotIn('modGaps', empty[1])

    def test_allowance_mismatch_fails(self):
        _, without, records = self.gap_fixture()
        for allowed in ({'toomics', 'wnacg'}, {'wnacg'}, {'toomics', 'not_a_mod'}):
            with self.subTest(allowed=sorted(allowed)), self.assertRaises(ValueError):
                freeze.check_mod_set(without, records, allowed)
        with self.assertRaises(ValueError):
            freeze.check_mod_set(without | {'not_a_mod'}, records)

    def test_allowance_without_gap_fails(self):
        mods, _, records = self.gap_fixture()
        for allowed in ({'wnacg'}, {'toomics'}):
            with self.subTest(allowed=sorted(allowed)), self.assertRaises(ValueError):
                freeze.check_mod_set(mods, records, allowed)
        self.assertEqual(freeze.check_mod_set(mods, records, set()), [])

    def test_non_transient_or_unrecorded_mod_failures_cannot_be_waived(self):
        for categories in (('contract_violation',), ('timeout', 'contract_violation'), ()):
            _, without, records = self.gap_fixture(categories)
            with self.subTest(categories=categories), self.assertRaisesRegex(ValueError, 'toomics.*瞬时证据'):
                freeze.check_mod_set(without, records, {'toomics'})

    def test_release_rows_carry_the_self_hosted_marker_only_when_true(self):
        """发布出去的字节必须带对可选标记：客户端看不到它就会把自托管源当成普通源自动装。"""
        url = 'https://raw.githubusercontent.com/community/source/' + 'a' * 40 + '/sources/k.js'
        hosted = {'key': 'k', 'url': url, 'selfHosted': True}
        plain = {'key': 'k', 'url': url}
        files = {'index.json': b'[]', 'extended.json': b'[]',
                 'mods.json': freeze.encoded([{'key': 'k', 'url': url, 'selfHosted': True}])}
        self.assertEqual(freeze.check_optional_fields(files, [hosted]), files)
        # 自托管条目漏了标记、普通条目多了标记或多写了 false，都是契约被改坏。
        for rows, items in (([{'key': 'k', 'url': url}], [hosted]),
                            ([{'key': 'k', 'url': url, 'selfHosted': True}], [plain]),
                            ([{'key': 'k', 'url': url, 'selfHosted': False}], [plain])):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                freeze.check_optional_fields({**files, 'mods.json': freeze.encoded(rows)}, items)

    def test_optional_marker_is_dropped_when_this_round_says_it_is_not(self):
        """上一批带标记、这一批不带了：旧标记不能留在发布字节里（脏数据）。"""
        url = 'https://raw.githubusercontent.com/community/source/' + 'a' * 40 + '/sources/k.js'
        prior = {'name': 'K', 'key': 'k', 'version': '1.0.0', 'fileName': 'k.js', 'url': url,
                 'minAppVersion': '1.0.0', 'description': '引用源：community/source',
                 'selfHosted': True}
        row = {k: v for k, v in prior.items() if k != 'selfHosted'}
        previous = {'index.json': b'[]', 'extended.json': freeze.encoded([prior]), 'mods.json': b'[]'}
        files, changes = freeze.assemble(
            previous, {'k': ('extended.json', row)},
            {'k': {'hourlyBuildId': None, 'hourlyChannel': None, 'reason': '本轮不再是自托管'}})
        self.assertEqual(json.loads(files['extended.json']), [row])
        self.assertNotIn('selfHosted', json.loads(files['extended.json'])[0])
        self.assertEqual(len(changes), 1)
        self.assertIn('selfHosted', changes[0]['reason'])
        # carried_row 只沿用上一批真实存在的可选键，不会凭空造一个 false。
        self.assertIs(freeze.carried_row(prior)['selfHosted'], True)
        self.assertNotIn('selfHosted', freeze.carried_row(row))

if __name__ == '__main__':
    unittest.main()
