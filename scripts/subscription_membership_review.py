"""Generate the offline membership review without rebuilding subscription indices."""
import hashlib
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from popularity import decisions, monthly_vote, read_csv

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/popularity'
REVIEW = '715ee113c38721b9782239bf53631cf83f4c73f7'
MONTHS = ('2026-09', '2026-10')
FILES = {'主': 'index.json', '扩展': 'extended.json', 'MOD': 'mods.json'}
CHANNEL = {'main': '主', 'extended': '扩展', 'mods': 'MOD'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def blob(commit, path):
    return subprocess.check_output(['git', 'show', f'{commit}:{path}'], cwd=ROOT)


def keyed(rows, field):
    result = {row[field]: row for row in rows}
    require(len(result) == len(rows), f'Duplicate {field}')
    return result


def table(lines, headers, rows):
    def line(values):
        return '| ' + ' | '.join(str(v).replace('|', r'\|') for v in values) + ' |'
    lines.extend(['', line(headers), line(['---'] * len(headers))])
    lines.extend(line(row) for row in rows)
    lines.append('')


def indices(commit, digests, current=False):
    membership = {}
    for group, digest in digests.items():
        path = 'subscriptions/' + FILES[group]
        data = blob(commit, path)
        require(hashlib.sha256(data).hexdigest() == digest, f'Committed hash mismatch in {path}')
        if current:
            require((ROOT / path).read_bytes() == data, f'Working copy differs in {path}')
        for entry in json.loads(data):
            key = entry['key']
            require(key not in membership, f'Duplicate subscription key {key}')
            membership[key] = group
    return membership


def build():
    snapshot = json.loads(blob(REVIEW, 'data/mods-first-review.json'))
    base = snapshot['baselineCommit']
    old_hash = {CHANNEL[k]: v for k, v in snapshot['baselineAssetHashes'].items()}
    new_hash = {g: snapshot['candidateAssetHashes'][f] for g, f in FILES.items()}
    old = indices(base, old_hash)
    new = indices(REVIEW, new_hash, current=True)
    review = keyed(snapshot['entries'], 'key')
    require(old.keys() == new.keys() == review.keys() and len(new) == 98, 'Released key set mismatch')
    moves = Counter((old[k], new[k]) for k in new)
    require([moves[a, b] for a in old_hash for b in FILES] == [6, 16, 1, 21, 53, 1], 'Migration counts differ')

    for name in ('sites.csv', 'monthly.csv', 'coverage.csv'):
        require((DATA / name).read_text(encoding='utf-8').splitlines() ==
                blob(REVIEW, 'data/popularity/' + name).decode().splitlines(), f'Evidence differs in {name}')
    mapping = keyed(read_csv(DATA / 'sites.csv'), 'key')
    coverage = keyed(read_csv(DATA / 'coverage.csv'), 'key')
    builds = Counter(r['key'] for r in json.loads(blob(REVIEW, 'monitor/catalog.json'))['sources'])
    require(builds.keys() == mapping.keys() == coverage.keys() and old.keys() <= mapping.keys(), 'Catalog coverage differs')
    groups = defaultdict(list)
    for key in sorted(mapping):
        groups[mapping[key]['site']].append(key)
    sites = sorted(groups.keys() - {'-'})
    monthly = read_csv(DATA / 'monthly.csv')
    evidence = {(r['site'], r['month']): r for r in monthly}
    require(len(monthly) == len(evidence) and evidence.keys() == {(s, m) for s in sites for m in MONTHS}, 'Site/month coverage differs')
    require(all(r['listId'] == dict(zip(MONTHS, ('Q2K34', '7462X')))[r['month']] for r in monthly), 'Unexpected Tranco list')
    votes = {pair: monthly_vote(row) for pair, row in evidence.items()}
    states = decisions(monthly)
    qualified = {k for k, r in mapping.items() if states.get(r['site'], False)}
    require(qualified == set(json.loads(blob(REVIEW, 'monitor/popularity.json'))['mainKeys']), 'Popularity replay differs')
    require((len(sites), len(mapping), sum(builds.values()), len(groups['-']), len(qualified)) == (210, 239, 244, 4, 56), 'Population counts differ')
    for key, row in coverage.items():
        site = mapping[key]['site']
        require(row['site'] == site and int(row['released']) == (key in old) and int(row['qualified']) == (key in qualified)
                and all(row[m] == votes.get((site, m), 'unmapped') for m in MONTHS), f'Coverage mismatch for {key}')
    for k, item in review.items():
        expected = 'MOD' if k in {'hot_manga', 'wnacg'} else ('主' if k in qualified else '扩展')
        require(old[k] == CHANNEL[item['from']] and new[k] == CHANNEL[item['to']] == expected, f'Membership mismatch for {k}')

    lines = ['# 订阅归属逐项审阅', '', f'已发布基线 `{base}`（{snapshot["baselineRelease"]}），三索引候选 `{REVIEW}`。98 个 key 中 59 个留在原订阅，39 个迁移。', '']
    table(lines, ['原订阅', '候选主', '候选扩展', '候选 MOD', '原合计'],
          [[a, *(moves[a, b] for b in FILES), sum(v == a for v in old.values())] for a in old_hash]
          + [['合计', *(sum(v == b for v in new.values()) for b in FILES), len(new)]])
    lines += ['## 证据读法', '', '下表每个证据格依次列出 **Tranco 名次 / CrUX 档位 / Semrush 月访问（请求状态） → 月判定**。9 月与 10 月的 Tranco 列表分别为 Q2K34、7462X。`>1000000` 表示完整榜单之外，`outside PLD scope` 表示专属子域超出统计口径。空值记为 —，404 表示没有该月估计。', '', '两个排名各自 ≤100,000 或访问 ≥1,000,000 计高票；排名 >200,000 或访问 <500,000 计低票。两项高为 high，三项齐全且至少两项低、零项高为 low，少于两项可用为 unknown，其余为 hold。初始未入选，连续两月 high 进入、连续两月 low 退出，其余保持。维护中的 MOD 优先。', '', '同站多个 key 共用一次站点判断。同 key 的多个实现也只对应一个归属。Tranco 数据包含 CrUX，两种排名有重叠；原生 App、镜像和地区覆盖可能不全。真实独立用户数未知。Google Trends 请求受限，无有效指数；WEBTOON 集团 MAU 仅作背景。详见[人气政策与采集方法](../docs/人气分层证据.md)。', '', '## 已发布的全部 key', '']

    lines += ['月判定后的 ×N 为截至该月连续 high 或 low 的月数。hold、unknown 和无归属均中断连续计数。', '']

    def cell(site, month):
        if site == '-':
            return '无归属'
        r = evidence[site, month]
        vote = votes[site, month]
        streak = ''
        if vote in ('high', 'low'):
            length = 2 if month == MONTHS[1] and votes[site, MONTHS[0]] == vote else 1
            streak = f' ×{length}'
        return f"{r['rank'] or '—'} / {r['cruxBucket'] or '—'} / {r['visits'] or '—'}（{r['semrushStatus']}） → {vote}{streak}"

    def basis(site):
        if site == '-':
            return '无可归属站点'
        if states.get(site):
            return '连续两月 high'
        return '未连续两月 high'

    def keyrow(k):
        s = mapping[k]['site']
        reason = basis(s)
        if new[k] == 'MOD':
            reason = '独立维护 MOD 优先；' + reason
        return [f'`{k}`', old[k], new[k], s, *(cell(s, m) for m in MONTHS), reason]

    table(lines, ['key', '原订阅', '候选订阅', '归属站点', '2026-09', '2026-10', '候选依据'],
          (keyrow(k) for k in sorted(new, key=lambda k: (list(old_hash).index(old[k]), list(FILES).index(new[k]), k))))
    lines += ['## 全目录站点与实现', '', '站点按域名排序。key 后括号标注候选渠道或「未发布」，×N 表示该 key 在目录中有 N 个实现。专属子域单独取证。归属说明保留映射表原文。[逐 key 归属](../data/popularity/sites.csv) · [原始月度记录](../data/popularity/monthly.csv)', '']

    def label(k):
        count = f' ×{builds[k]}' if builds[k] > 1 else ''
        return f'`{k}`（{new.get(k, "未发布")}{count}）'

    def site_row(site):
        keys = groups[site]
        scope = ', '.join(sorted({mapping[k]['scope'] for k in keys}))
        notes = '<br>'.join(f"`{k}` {mapping[k]['note']}" for k in keys if mapping[k]['note'])
        return [site, '<br>'.join(map(label, keys)), scope, *(cell(site, m) for m in MONTHS), basis(site), notes or '—']

    table(lines, ['站点', '全部关联 key', '映射口径', '2026-09', '2026-10', '人气结果依据', '归属说明与局限'], map(site_row, sites))
    lines += ['### 无归属的 key', '']
    table(lines, ['key（渠道）', '原因'], ([label(k), mapping[k]['note']] for k in groups['-']))
    lines += ['## 计数复核', '', f'{len(mapping)} 个 key、{sum(builds.values())} 个实现，其中 {len(mapping)-len(old)} 个 key 未发布。{len(sites)} 个可归属站点中 {sum(len(groups[s]) > 1 for s in sites)} 个有多个 key。{sum(states.values())} 个站点连续达标，对应 {len(qualified)} 个 key，其中已发布 {len(qualified & old.keys())} 个。', '']
    counts = []
    for month in MONTHS:
        for sample, members in [('站点', sites), ('已发布 key', [mapping[k]['site'] for k in old]), ('未发布 key', [mapping[k]['site'] for k in sorted(mapping.keys()-old.keys())])]:
            freq = Counter(votes.get((s, month), 'unmapped') for s in members)
            counts.append([sample, month, *(freq[v] for v in ('high', 'low', 'hold', 'unknown', 'unmapped')), len(members)])
    table(lines, ['样本', '月份', 'high', 'low', 'hold', 'unknown', '无归属', '合计'], counts)
    lines += ['## 固定索引 SHA-256 与复算', '', '在仓库根目录执行 `python scripts/subscription_membership_review.py`。脚本核对基线与候选 Git 对象、候选工作区文件、逐 key 渠道和月度证据后写出本报告。', '']
    table(lines, ['索引', '已发布 SHA-256', '候选 SHA-256'], ([f, old_hash.get(g, '—'), new_hash[g]] for g, f in FILES.items()))
    return '\n'.join(lines)


if __name__ == '__main__':
    (ROOT / 'reports/SUBSCRIPTION_MEMBERSHIP_REVIEW.md').write_bytes(build().encode('utf-8'))
