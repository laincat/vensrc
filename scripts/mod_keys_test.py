import json
from pathlib import Path
import unittest

import subscription_lanes
import publish_approved


ROOT = Path(__file__).resolve().parents[1]
BATCHES = ROOT / 'reports/batches'


def batches():
    """按 manifest 的核验时间排序的批次目录（旧快照没有 manifest，跳过）。"""
    found = []
    for path in sorted(BATCHES.iterdir()):
        manifest = path / 'manifest.json'
        if not (path.is_dir() and manifest.is_file() and (path / 'mods.json').is_file()):
            continue
        found.append((json.loads(manifest.read_text(encoding='utf-8')).get('checkedAt', ''), path))
    return [path for _, path in sorted(found)]


def mod_keys(path):
    return {row['key'] for row in json.loads((path / 'mods.json').read_text(encoding='utf-8'))}


class ModKeySetTests(unittest.TestCase):
    def test_latest_batch_mods_match_declared_keys_exactly(self):
        """当前批次的 mods.json 必须与 MOD_KEYS 严格相等；漏加一个新 MOD 会直接红。"""
        latest = batches()[-1]
        self.assertEqual(mod_keys(latest), set(subscription_lanes.MOD_KEYS),
                         f'{latest.name} 的 mods 与 subscription_lanes.MOD_KEYS 不一致')

    def test_require_mod_set_rejects_missing_and_extra_keys(self):
        subscription_lanes.require_mod_set(subscription_lanes.MOD_KEYS)
        missing = sorted(set(subscription_lanes.MOD_KEYS) - {'toomics'})
        with self.assertRaises(ValueError) as caught:
            subscription_lanes.require_mod_set(missing)
        self.assertIn('缺：toomics', str(caught.exception))
        with self.assertRaises(ValueError) as caught:
            subscription_lanes.require_mod_set(sorted(set(subscription_lanes.MOD_KEYS) | {'not_a_mod'}))
        self.assertIn('多：not_a_mod', str(caught.exception))

    def test_historical_snapshot_keeps_its_own_four_key_set(self):
        """official-four 那一批的 mods 只有四 key，核对旧快照时不得拿现在的 MOD_KEYS 去套。"""
        historical = BATCHES / 'official-four-a04e055'
        self.assertEqual(mod_keys(historical), set(subscription_lanes.LEGACY_MOD_KEYS))
        self.assertNotEqual(set(subscription_lanes.LEGACY_MOD_KEYS), set(subscription_lanes.MOD_KEYS))
        self.assertEqual(set(publish_approved.LEGACY_MOD_KEYS), set(subscription_lanes.LEGACY_MOD_KEYS))

    def test_declared_keys_are_plain_unique_names(self):
        self.assertEqual(len(subscription_lanes.MOD_KEYS), 11)
        for key in subscription_lanes.MOD_KEYS:
            self.assertRegex(key, r'^[a-z0-9_]+$')


if __name__ == '__main__':
    unittest.main()
