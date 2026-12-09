import json
from pathlib import Path
import re
import unittest

import cloud_audit as audit
import subscription_lanes
import publish_approved


ROOT = Path(__file__).resolve().parents[1]
BATCHES = ROOT / 'reports/batches'
# 清单里“本仓自维护的 MOD 意向条目”：固定到本仓某次提交、文件在 sources/ 下的构建。
MOD_INTENT = re.compile(r'https://raw\.githubusercontent\.com/' + re.escape(audit.SELF_MAINTAINED)
                        + r'/[a-f0-9]{40}/sources/(?P<key>[a-z0-9_]+)\.js')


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


def catalog_mod_keys():
    items = json.loads((ROOT / 'monitor/catalog.json').read_text(encoding='utf-8'))['sources']
    return {item['key'] for item in items
            if item['repository'].casefold() == audit.SELF_MAINTAINED
            and MOD_INTENT.fullmatch(item['url'])}


class ModKeySetTests(unittest.TestCase):
    def test_latest_batch_mods_are_a_subset_of_declared_keys(self):
        """批次里出现的 MOD 必须在 MOD_KEYS 里：声明漏一个，就会在冻结/发布时被静默丢掉。

        「批次必须与 MOD_KEYS 完全相等」由冻结期的 `check_mod_set`／`require_mod_set` 把关，
        不在这里跟“最新已提交批次”硬比：新 MOD 的批次还没产生时它必然先红。
        """
        latest = batches()[-1]
        self.assertLessEqual(mod_keys(latest), set(subscription_lanes.MOD_KEYS),
                             f'{latest.name} 的 mods 出现了 MOD_KEYS 之外的 key')

    def test_declared_keys_match_catalog_mod_intent(self):
        """MOD_KEYS 与清单里的自维护 MOD 条目一一对应：加 MOD 就是两边一起改，没有魔数。"""
        self.assertEqual(set(subscription_lanes.MOD_KEYS), catalog_mod_keys(),
                         'MOD_KEYS 与 monitor/catalog.json 里的自维护 MOD 条目不一致')
        self.assertEqual(len(subscription_lanes.MOD_KEYS), len(catalog_mod_keys()))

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
        self.assertEqual(len(set(subscription_lanes.MOD_KEYS)), len(subscription_lanes.MOD_KEYS))
        self.assertEqual(set(subscription_lanes.MOD_KEYS), catalog_mod_keys())
        for key in subscription_lanes.MOD_KEYS:
            self.assertRegex(key, r'^[a-z0-9_]+$')


    def test_docs_count_the_same_mod_set(self):
        """文档里的 MOD 数量与清单必须对得上。

        2026-12-09 加 `hentaifox` 时，两处文档各剩一句「12 个」，而 `MOD_KEYS` 已是 13：
        规则文字说 12、代码按 13 校验，下一个改代码的人会以为该删掉一个。数字和清单一并核。
        """
        root = Path(__file__).resolve().parent.parent
        patrol = (root / 'docs/巡检与自动化.md').read_text(encoding='utf-8')
        rule = (root / 'docs/订阅与版本规则.md').read_text(encoding='utf-8')
        count = re.search(r'MOD_KEYS` 为准，当前 (\d+) 个', patrol)
        self.assertIsNotNone(count, '巡检文档里找不到“以 MOD_KEYS 为准，当前 N 个”的说法')
        self.assertEqual(int(count.group(1)), len(subscription_lanes.MOD_KEYS),
                         '巡检文档里的 MOD 数量与 MOD_KEYS 不一致')
        listed = set(re.findall(r'`([a-z0-9_]+)`', rule.split('固定构建', 1)[0].rsplit('仅归 MOD：', 1)[-1]))
        self.assertEqual(listed, set(subscription_lanes.MOD_KEYS),
                         '规则文档列出的 MOD key 与 MOD_KEYS 不一致')


if __name__ == '__main__':
    unittest.main()
