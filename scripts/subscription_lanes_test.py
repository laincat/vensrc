import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import cloud_audit as audit
import release_index_test
import subscription_lanes as lanes


class LaneRuleTests(unittest.TestCase):
    heat = {'hot': {'site': 'hot.example', 'qualified': True},
            'cold': {'site': 'cold.example', 'qualified': False}}

    def test_approved_lanes_ignore_whole_run_status(self):
        self.assertEqual(lanes.lane('m', False, False, self.heat, {'m'}),
                         ('mods.json', '本轮阅读通过，归入本仓维护的 MOD 订阅'))
        self.assertEqual(lanes.lane('m', False, False, self.heat, {'m'}, self_hosted=True),
                         ('mods.json', '本轮契约级验收通过（自托管，实例地址由用户填写），归入本仓维护的 MOD 订阅'))
        self.assertEqual(lanes.lane('hot', True, False, self.heat, set())[0], 'extended.json')
        self.assertEqual(lanes.lane('hot', False, True, self.heat, set()),
                         ('index.json', '本轮匿名阅读通过，依照已批准的 BB-CHICKEN 原版主订阅归属'))
        self.assertEqual(lanes.lane('hot', False, False, self.heat, set()),
                         ('index.json', '本轮匿名阅读通过，hot.example 连续两月热度达标'))
        self.assertEqual(lanes.lane('cold', False, False, self.heat, set()),
                         ('extended.json', '本轮匿名阅读通过，固定站点热度未达主订阅门槛'))
        self.assertEqual(lanes.lane('unknown', False, False, self.heat, set()),
                         ('extended.json', '本轮匿名阅读通过，无固定站点热度证据'))

    def test_publish_files_one_build_per_approved_lane(self):
        def item(key, repository, mark, version='1.0.0'):
            digest = mark * 64
            return {
                'id': digest, 'sha256': digest, 'key': key, 'name': key,
                'repository': repository, 'version': version, 'fileName': key + '.js',
                'runtimeProfile': 'venerax', 'verifyProfiles': [],
                'url': f'https://raw.githubusercontent.com/{repository}/' + 'b' * 40 + f'/sources/{key}.js',
                'minAppVersion': '1.0.0', 'sample': {'comicId': '1', 'epId': '2'},
            }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            release_index_test.fixture(root)
            catalog = audit.load(root / 'monitor/catalog.json')
            main, cold, mod = (item('hot', 'community/source', 'c'), item('cold', 'community/source', 'd'),
                               item('hot_manga', audit.SELF_MAINTAINED, 'e', '2.0.0'))
            catalog['sources'].extend([main, cold, mod])
            audit.save(root / 'monitor/catalog.json', catalog)
            data = audit.load(root / 'data/client-results.json')
            base = data['records'][0]
            records = [base]
            for row in (main, cold, mod):
                records.append({**json.loads(json.dumps(base)), 'id': row['id'],
                                'inputs': row['sample'], 'source': {
                                    **base['source'], 'key': row['key'], 'version': row['version'],
                                    'sourceSha256': row['sha256']}})
            data['records'] = records
            audit.save(root / 'data/client-results.json', data)
            state = audit.load(root / 'data/audit-status.json')
            state.update(builds=len(catalog['sources']),
                         catalogSha256=audit.sha((root / 'monitor/catalog.json').read_bytes()))
            audit.save(root / 'data/audit-status.json', state)
            payload = {'schemaVersion': 1, 'catalogSha256': state['catalogSha256'],
                       'checkedAt': state['checkedAt'],
                       'cli': {**state['cli'], 'version': 'fixture', 'packageLockSha256': 'd' * 64},
                       'records': records,
                       'officialExclusions': audit.load(root / 'data/official-exclusions.json')}
            with patch.object(audit, 'ROOT', root):
                audit.publish(payload, root, heat={'hot': {'site': 'hot.example', 'qualified': True}})
            channels = {name: [row['key'] for row in audit.load(root / f'subscriptions/{name}')]
                        for name in lanes.ASSETS}
            self.assertEqual(channels['index.json'], ['hot'])
            self.assertEqual(channels['extended.json'], ['cold', 'fixture'])
            self.assertEqual(channels['mods.json'], ['hot_manga'])
            locks = {row['key']: row for row in audit.load(root / 'data/sources.lock.json')}
            self.assertEqual({key: row['channel'] for key, row in locks.items()},
                             {'hot': 'main', 'cold': 'extended', 'fixture': 'extended', 'hot_manga': 'mods'})
            self.assertTrue(locks['hot']['heatQualified'])
            self.assertFalse(locks['cold']['heatQualified'])


class HeatAndBaselineTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[1]

    def git(self, *args):
        return subprocess.run(['git', '-C', str(self.root), *args], capture_output=True)

    def test_committed_heat_table_matches_reviewed_commit(self):
        heat = lanes.heat_table()
        self.assertEqual(len(heat), 240)
        self.assertTrue(heat['jmx']['qualified'])
        self.assertFalse(heat['Komiic']['qualified'])
        self.assertEqual(heat['Komiic']['site'], 'komiic.com')

    def test_heat_table_rejects_wrong_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data').mkdir()
            (root / 'data/heat-tiers.json').write_text(
                json.dumps({'commit': 'a' * 40, 'keys': {}}), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Heat table provenance differs'):
                lanes.heat_table(root)

    def test_baseline_is_the_unreferenced_chain_tip(self):
        if self.git('cat-file', '-e', lanes.HEAT_COMMIT).returncode:
            self.skipTest('Historical Git objects unavailable in this checkout')
        tag, commit, batch = lanes.baseline(self.root)
        self.assertRegex(tag, r'rolling-[0-9a-f]{16}')
        self.assertEqual(batch, 'reports/batches/' + tag)
        for name in lanes.ASSETS:
            self.assertEqual(len(json.loads(self.git('show', f'{commit}:{batch}/{name}').stdout)),
                             json.loads(self.git('show', f'{commit}:{batch}/manifest.json').stdout)['assets'][name]['count'])
        referenced = set()
        listing = self.git('ls-tree', '--name-only', 'HEAD', 'reports/batches').stdout.decode().split()
        for folder in listing:
            name = folder.strip('/')
            probe = self.git('show', f'HEAD:reports/batches/{name}/manifest.json')
            if probe.returncode:
                continue
            referenced.add(json.loads(probe.stdout)['previousTag'])
        self.assertNotIn(tag, referenced)


if __name__ == '__main__':
    unittest.main()
