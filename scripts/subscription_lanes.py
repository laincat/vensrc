"""Approved subscription lanes shared by the hourly producer and the freeze overlay.

主／扩归属不是按某一轮的整次状态，而是按已批准的热度分层：连续两月达标的站点进主订阅，
其余进扩展；本仓维护／合并的 key 独占 MOD。热度数据固定在已审阅的提交里，避免随巡检
活动树漂移。巡检候选和冻结批次都从这里取判据，只有一套规则。
"""

import csv
import io
import json
from pathlib import Path
import subprocess

REPOSITORY = Path(__file__).resolve().parents[1]
HEAT_COMMIT = '8a9cf179c6d62ceb3f98f70560157362e99735c8'
# MOD 订阅的 key 集合，必须与当前发布批次的 mods.json 严格相等。
# 历史快照（official-four 那一批）的 mods 只有四个 key，单独留在 LEGACY_MOD_KEYS，
# 发布脚本核对旧快照时用它，不要拿现在的 MOD_KEYS 去套旧附件。
MOD_KEYS = frozenset({
    'comick', 'guixiu_pic', 'hachiraw', 'hentaifox', 'hot_manga', 'isamanhua',
    'kanman', 'lanraragi', 'private_myhl', 'rawdevart', 'toomics', 'wnacg', 'wuxian',
})
LEGACY_MOD_KEYS = frozenset({'hot_manga', 'wnacg', 'private_myhl', 'hachiraw'})
ASSETS = ('index.json', 'extended.json', 'mods.json')
LANES = {'index.json': 'main', 'extended.json': 'extended', 'mods.json': 'mods'}
CHANNELS = {channel: name for name, channel in LANES.items()}
TRANSIENT_CATEGORIES = frozenset({'timeout', 'source_timeout', 'http_error', 'connection_reset', 'rate_limited'})

def validate_transient_mod_gap(gap):
    """A reviewed exception may cover only a MOD gap with known transient evidence."""
    require(isinstance(gap, dict), 'Invalid MOD gap entry')
    key, categories = gap.get('key'), gap.get('categories')
    require(isinstance(key, str) and key in MOD_KEYS, 'Unknown MOD gap key')
    require(gap.get('transient') is True and isinstance(categories, list) and bool(categories)
            and all(isinstance(c, str) and c in TRANSIENT_CATEGORIES for c in categories),
            f'{key}: MOD 缺口没有可放行的瞬时证据（{categories!r}）')
    return key



def require_mod_set(keys):
    """mods.json 的 key 集合必须与 MOD_KEYS 严格相等；漏加或多加都直接报错。"""
    keys = set(keys)
    if keys != MOD_KEYS:
        missing = ', '.join(sorted(MOD_KEYS - keys)) or '无'
        extra = ', '.join(sorted(keys - MOD_KEYS)) or '无'
        raise ValueError(f'MOD 集合与 MOD_KEYS 不一致（缺：{missing}；多：{extra}）')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def _rows(root, name, commit=HEAT_COMMIT):
    data = subprocess.check_output(
        ['git', '-C', str(root), 'show', f'{commit}:data/popularity/{name}.csv'])
    return csv.DictReader(io.StringIO(data.decode('utf-8-sig')))


def heat_table(root=None, commit=HEAT_COMMIT):
    """Reviewed two-month site heat, pinned to a commit instead of the working tree.

    `data/heat-tiers.json` is the reviewed copy derived from that commit; checkouts that
    predate it (freeze against an older config commit) fall back to the Git files.
    """
    root = REPOSITORY if root is None else Path(root)
    pinned = root / 'data/heat-tiers.json'
    if pinned.is_file():
        data = json.loads(pinned.read_text(encoding='utf-8'))
        require(data.get('commit') == commit and isinstance(data.get('keys'), dict),
                'Heat table provenance differs')
        return data['keys']
    sites = {row['key']: row['site'] for row in _rows(root, 'sites', commit)}
    heat = {}
    for row in _rows(root, 'coverage', commit):
        key = row['key']
        require(sites.get(key) == row['site'], 'Heat/site mismatch for ' + key)
        heat[key] = {field: row[field] for field in ('site', '2026-09', '2026-10')}
        heat[key]['qualified'] = row['qualified'] == '1'
    # The official Komiic key postdates coverage. The two reviewed site variants agree.
    variants = [h for h in heat.values() if h['site'] == 'komiic.com']
    require(variants and all(h == variants[0] for h in variants), 'Ambiguous Komiic heat')
    heat['Komiic'] = variants[0]
    return heat


def qualified(heat, key):
    return bool(heat.get(key, {}).get('qualified'))


def baseline(root, commit='HEAD'):
    """Newest approved rolling batch on main, found by the manifest chain.

    Every batch records the previous tag, so the batch no other batch points back to is the
    current approved snapshot. Returns (tag, commit, batch path) without network access.
    """
    names = subprocess.check_output(
        ['git', '-C', str(root), 'ls-tree', '-r', '--name-only', commit, 'reports/batches'])
    paths = [line.split('/', 3) for line in names.decode('utf-8').splitlines()
             if line.endswith('/manifest.json')]
    require(paths, 'No approved batch found')
    tags, previous = set(), {}
    for _, _, tag, _ in paths:
        tags.add(tag)
        manifest = json.loads(subprocess.check_output(
            ['git', '-C', str(root), 'show', f'{commit}:reports/batches/{tag}/manifest.json']))
        previous[tag] = manifest['previousTag']
    tips = [tag for tag in tags if tag not in set(previous.values())]
    require(len(tips) == 1, 'Ambiguous approved batch chain: ' + ', '.join(sorted(tips)))
    tag = tips[0]
    pinned = subprocess.check_output(
        ['git', '-C', str(root), 'log', '-1', '--format=%H', commit,
         '--', f'reports/batches/{tag}']).decode('ascii').strip()
    require(len(pinned) == 40, 'Batch commit not found: ' + tag)
    require(previous[tag] != tag, 'Batch points to itself: ' + tag)
    return tag, pinned, f'reports/batches/{tag}'


def lane(key, proof, author, heat, mod_keys, self_hosted=False):
    """Lane and human-readable reason for one selected build, per the approved rules.

    自托管源强制进扩展：热度对私有实例无意义，也不能因为演示实例恰好可达就进主订阅。
    """
    site = heat.get(key)
    if key in mod_keys:
        if self_hosted:
            # 自托管 MOD 的默认实例是用户自己的地址，本轮只能做契约级验收。
            return 'mods.json', '本轮契约级验收通过（自托管，实例地址由用户填写），归入本仓维护的 MOD 订阅'
        return 'mods.json', '本轮阅读通过，归入本仓维护的 MOD 订阅'
    if self_hosted:
        return 'extended.json', '自托管源强制归入扩展订阅，热度对私有实例无意义'
    if proof:
        return 'extended.json', '本轮仅凭同次登录阅读凭据进入扩展订阅'
    if author:
        return 'index.json', '本轮匿名阅读通过，依照已批准的 BB-CHICKEN 原版主订阅归属'
    if site and site['qualified']:
        return 'index.json', f"本轮匿名阅读通过，{site['site']} 连续两月热度达标"
    return 'extended.json', '本轮匿名阅读通过，' + (
        '固定站点热度未达主订阅门槛' if site else '无固定站点热度证据')
