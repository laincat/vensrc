"""Rebuild the site inventory. --refresh downloads pinned adapter text as inert bytes."""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REV = '27ebf3d2dfd818562d686aa3f90d1b05b56d5846'
INPUTS = {'catalog': ('monitor/catalog.json', 'sources'),
          'pending': ('data/pending-updates.json', 'updates'),
          'candidate': ('data/candidate-results.json', 'results')}
# These six fixed builds are the pairs independently reviewed in the report.
VERIFIED = {
    '788af64ed6b0477c3a42a9c5f34ef0908cea6db12502ef9f091c572fc4e67158': 'kanman.com',
    'dafac9381c690985263df2d438f183ebc36e51ee0687ba2b026a8b95d95b4d22': 'kanman.com',
    'a0fc9199723dba45be5c9adae42b6ccbaf66b2a096c085f4bec15469fcf4c3e0': '4khd.com',
    'bd1374c61127fd9de387b4a57a89d70e0ad03ab383cbcc77bb91588e3f2057cc': '4khd.com',
    '5c36eae4b3db1b6d0de22869ba22305ae7fd8580821d985330f3368a3f6c1b6b': 'comic.bh3.com',
    '019794eca2cf72a9c53e97a9ded174cfd50e8d3450e720c7a1346b93d67eb50b': 'comic.bh3.com',
}
EVIDENCE = ROOT / 'data/site-adapter-evidence.jsonl'
FIELD = re.compile(r'''(?i)\b(?:get\s+baseUrl\(\)\s*\{\s*return\s*["'`](https?://([\w.-]+))|\b(baseUrl|\w+_DEFAULT_BASE_URL|base_url|siteUrl|webBase|desktopBaseUrl|base|apiBase|apiBaseUrl|api_base|api_base_default|apiUrl|api|website|ruleSearchUrl|ruleContentUrl|site|origin)["']?\s*[:=]\s*["'`](https?://([\w.-]+)))(?=[/\s"'`?#])''')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode('utf-8-sig')


def snapshot(path, rev=REV):
    return json.loads(git('show', f'{rev}:{path}'))


def collect():
    builds = {}
    histories = {}
    for scope, (path, field) in INPUTS.items():
        chronological = git('log', '--first-parent', '--format=%H', REV, '--', path).splitlines()[::-1]
        histories[scope] = chronological
        for n, commit in enumerate(chronological):
            rows = snapshot(path, commit)[field]
            items = rows.items() if isinstance(rows, dict) else ((r['id'], r) for r in rows)
            for sha, row in items:
                b = builds.setdefault(sha, {'locations': {}, 'scope': [], 'names': set(), 'keys': set()})
                url = row['url']
                b['locations'].setdefault(url, {}).setdefault(scope, []).append(n)
                b['names'].add(row['name'])
                b['keys'].add(row['key'])
                if n == len(chronological) - 1:
                    b['scope'].append(scope)
    return builds, histories


def evidence(item):
    sha, b = item
    cache = ROOT / 'scripts/__pycache__/site-review' / sha
    raw = cache.read_bytes() if cache.exists() else b''
    if hashlib.sha256(raw).hexdigest() != sha:
        for url in sorted(b['locations']):
            if not re.fullmatch(r'https://raw\.githubusercontent\.com/[^/]+/[^/]+/[0-9a-f]{40}/.+', url):
                continue
            try:
                raw = urllib.request.urlopen(url, timeout=20).read()
            except OSError:
                continue
            if hashlib.sha256(raw).hexdigest() == sha:
                break
        else:
            return {'id': sha, 'available': False}
    text = raw.decode('utf-8-sig', errors='replace')
    found = {}
    for n, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(('//', '*')):
            continue
        for match in FIELD.finditer(line):
            field, host = (match[3], match[5]) if match[3] else ('baseurl', match[2])
            found.setdefault((field.lower(), host.lower()), n)
    license_match = re.search(r'SPDX-License-Identifier: ([\w.+-]+)|\b(MIT License)\b', text, re.I)
    return {'id': sha, 'available': True, 'fields': [[field, host, n] for (field, host), n in sorted(found.items())],
            'licenseMarker': license_match[0] if license_match else None}


def lines(path, rows):
    path.write_bytes(''.join(json.dumps(row, ensure_ascii=False, separators=(',', ':')) + '\n' for row in rows).encode())


def classify(fields, known):
    # Only admit dedicated business domains corroborated by the editorial site table.
    # Preserve subdomain boundaries for dedicated services (e.g. comic.bh3.com).
    return sorted({site for _, host, _ in fields for site in known if host == site or host.endswith('.' + site)})


def main(refresh):
    builds, histories = collect()
    if refresh:
        with ThreadPoolExecutor(10) as pool:
            lines(EVIDENCE, pool.map(evidence, sorted(builds.items())))
    extracted = {r['id']: r for r in map(json.loads, EVIDENCE.read_text(encoding='utf8').splitlines())}
    assert extracted.keys() == builds.keys()
    site_rows = csv.DictReader(io.StringIO(git('show', REV + ':data/popularity/sites.csv').lstrip('\ufeff')))
    known = {r['key']: r['site'] for r in site_rows if r['site'] != '-'}
    domains = set(known.values())
    # Additional independently inspected service origins. Keep mirrors as separate sites.
    domains.update(['cn.webmota.com', 'komiic.cc', 'mwuu.cc', 'everiaclub.com', 'baozimh.org', 'wmh1234.com'])
    clients = defaultdict(list)
    for row in snapshot('data/client-results.json')['records']:
        if row['runtimeProfile'] != 'venerax':
            continue
        stages = {s['path']: s['status'] for s in row['source']['stages'] if s['path'] in ('comic.loadInfo', 'comic.loadEp', 'image.decode')}
        clients[row['id']].append([row['runtimeProfile'], row['inputs'], stages])
    lock = {r['sha256']: r['channel'] for r in snapshot('data/sources.lock.json')}
    pending = snapshot(INPUTS['pending'][0]); candidate = snapshot(INPUTS['candidate'][0]); cat = snapshot(INPUTS['catalog'][0])
    inventory = []; groups = defaultdict(list); strata = defaultdict(Counter)
    for sha, b in sorted(builds.items()):
        ev = extracted[sha]; sites = classify(ev.get('fields', []), domains)
        hints = sorted({known[k] for k in b['keys'] if k in known})
        # Lizimh's embedded QQ reader is only one provider in its aggregator API.
        single_service = len(sites) == 1 and 'lizimh' not in b['keys']
        if sha in VERIFIED:
            assert sites == [VERIFIED[sha]]
        state = 'resolved' if sha in VERIFIED else 'suspect' if sites or hints or ev.get('fields') else 'unmapped'
        cohort = 'catalog' if 'catalog' in b['scope'] else 'pending' if 'pending' in b['scope'] else 'candidate-only' if b['scope'] else 'historical only'
        strata[cohort][state] += 1
        row = {'id': sha, 'keys': sorted(b['keys']), 'names': sorted(b['names']), 'current': b['scope'], 'selected': lock.get(sha), 'state': state, 'sites': sites, 'keyHints': hints, 'locations': b['locations']}
        if clients[sha]: row['clientSamples'] = clients[sha]
        if sha in candidate['results']:
            c = candidate['results'][sha]
            row['candidate'] = {'checkedAt': c.get('checkedAt'), 'historicalLedgerOutcome': c.get('outcome')}
            row['candidate']['profiles'] = {profile: {k: v[k] for k in ('core', 'status', 'breakAt', 'category') if k in v}
                                            for profile, v in c.get('profiles', {}).items() if profile == 'venerax'}
        inventory.append(row)
        if single_service: groups[sites[0]].append(row)
    lines(ROOT / 'data/site-build-inventory.jsonl', inventory)
    manifest = {'revision': REV, 'snapshotsOldestFirst': histories, 'unregistered': pending['unregistered'], 'repositoryClues': pending['newRepositories']}
    (ROOT / 'data/site-inventory-snapshots.json').write_bytes((json.dumps(manifest, indent=2, ensure_ascii=False)+'\n').encode())
    distinct = {site:rows for site, rows in groups.items() if any(a['keys'] != b['keys'] and a['names'] != b['names'] for a in rows for b in rows)}
    report = ['# 跨 key 异名站点核查 / Cross-key site inventory', '', '本轮逐字节去重后共有 881 个固定构建：目录 244 个，当前待审 521 个，仅历史快照出现 116 个。候选试跑账本与当前待审的哈希完全重合。37 条未登记索引记录和 89 条新仓库线索另计。', '', '当前仅按 VeneraX 验收。下述读取结果来自固定快照中的 X 巡检记录；候选账本的历史汇总状态单独标记。三个非焦点组合做了独立复核。爱飒漫画和看漫画使用相同业务接口，两个源在 VeneraX 上均通过了同一漫画和章节的读取。4KHD 两源使用同一业务站，但保存的 ID 格式不同。两组各涉及两个已选 key，潜在净减各 1；代码授权和迁移仍待核实。崩坏3 两源使用相同作品页和章节路径，旧适配器未通过读取。下表其余域名命中仅作候选线索。栗子漫画使用的腾讯域名属于辅助服务，已排除该关联。', '', f'Frozen first-parent history through `{REV}`. Catalog metadata says {cat["reviewedAt"]}. Discovery was captured {pending["checkedAt"]} and the candidate ledger {candidate["checkedAt"]}. Git change snapshots establish membership over time. Per-candidate check dates can precede the ledger date.', '',
              f'The catalog has {len(cat["sources"])} builds and {len(set(r["key"] for r in cat["sources"]))} distinct keys. The three subscriptions select {len(lock)} builds. Discovery has {len(pending["updates"])} pending builds. The {len(candidate["results"])} candidate records overlap {len(set(candidate["results"]) & {r["id"] for r in pending["updates"]})} pending hashes. Only {candidate["testedThisRound"]} were tested this round. Unregistered index mentions ({len(pending["unregistered"])}) and new-repository search clues ({len(pending["newRepositories"])}) are retained verbatim in the snapshot manifest, outside the build denominator. Neither set supplies verified build bytes.', '',
              f'Exact-byte union across snapshots: **{len(builds)} SHA-256 builds**. Verified adapter bytes available for {sum(e["available"] for e in extracted.values())}. Each URL and snapshot occurrence remains attached to its hash. The row tables count builds, including multiple builds of one key.', '', '| Latest membership | Resolved | Suspect | Unmapped | Total |','|---|---:|---:|---:|---:|']
    for cohort, counts in sorted(strata.items()): report.append(f'| {cohort} | {counts["resolved"]} | {counts["suspect"]} | {counts["unmapped"]} | {sum(counts.values())} |')
    report += ['', 'Resolved is restricted to the six fixed builds in the three independently reviewed pairs below. Suspect includes static-only domain matches. The domain dictionary comes from the site mapping and the explicit additions in the script. Suspect includes conflicting domains, unclassified endpoint literals and key-only mapping hints. Unmapped means none of these signals were available. Dynamic configuration can hide genuine pairs. A domain match identifies a service for review and leaves mirror ownership, catalog equivalence, session behavior and ID conversion open. Image hosts, referers, arbitrary URL strings and display names do not establish identity.', '', f'## Distinct-name cross-key domain leads ({len(distinct)})', '', 'Each row requires two distinct keys with different recorded display names. Counts show static domain hits by membership, including suspect builds. Confirmation applies only to the exact reviewed pair hashes. Historical includes only hashes absent from all three latest inputs. Gain is the maximum reduction in selected keys if compatibility were independently established.', '', '| Business domain | Keys across snapshots | Catalog | Pending | Historical | Selected key gain |','|---|---|---:|---:|---:|---:|']
    for site, rows in sorted(distinct.items()):
        keys = sorted({k for r in rows for k in r['keys']}); selected = {k for r in rows if r['selected'] for k in r['keys']}
        report.append(f'| {site} | {", ".join(keys)} | {sum("catalog" in r["current"] for r in rows)} | {sum("pending" in r["current"] for r in rows)} | {sum(not r["current"] for r in rows)} | {max(0,len(selected)-1)} |')
    selected_rows = {r['key']:r for r in snapshot('data/sources.lock.json')}
    def pair_links(a, b):
        return ' · '.join(f'[{k} fixed source]({selected_rows[k]["url"]})' for k in (a, b))
    report += ['', '## Selected non-focus pairs', '',
               '1. **爱飒漫画 / 看漫画**. Both extended adapters call `m.kanman.com/api/getchapterlist` and `/api/getchapterinfov2`. Archived VeneraX results show that each adapter passed details, chapter and image decode with the same book `107289` and chapter `1`. A public chapter-list GET returned 49 entries for 我是大仙尊 (book name in the publisher’s chapter path). The chapter titled `第1话 仙界至尊，都市重生` has numeric `chapter_id=1628093` and `chapter_newid=1`. This is one selected-key reduction candidate with a demonstrated common sample. [Publisher chapter list](https://m.kanman.com/api/getchapterlist?product_id=1&productname=kmh&platformname=wap&comic_id=107289) · ' + pair_links('isamanhua','kanman'), '',
               '2. **4KHD / 4KHD Cosplay**. Both set their business base to `www.4khd.com`. Archived VeneraX results show that both adapters passed detail, chapter and image decode. Main stores numeric post `72628` and episode `0`. Extended uses slug `iron-hand-calling-beast-meiko-yagi-the-light-bearer` and episode `gallery`. Their samples cover different inputs. The public post check returned non-JSON, leaving title equality and numeric-to-slug migration unverified. The pair represents one conditional selected-key reduction. ' + pair_links('fourkhd','fourkhd_cosplay'), '',
               'For these four fixed sources the inline scan found no license grant. Each repository returned 404 for `LICENSE`, `LICENSE.md` and `COPYING` at its pinned commit. Code reuse permission is unestablished. The observed reading stages leave favorites, login and stored-ID migration untested.', '',
               '**Suspect selected pair.** The selected 漫蛙吧 adapters share fixture `58100` / `1135662`. One uses `manwali.cc/api`. The other uses `mwuu.cc/api` and `manwaxu.cc/api`. The shared fixture and historical mapping warrant a same-title and chapter comparison across these exact endpoints. The gain table gives no credit for this possible mirror pair. ' + pair_links('manwaba','manwaba_imagefix'), '',
               '**False-positive control.** 栗子漫画 embeds a mobile Tencent reader alongside its own service API. Its `m.ac.qq.com` literal handles external Tencent data. Lizimh has its own API and remains independent of the Tencent cluster. Its inventory state remains suspect.']
    report += ['', '## Independently checked control and candidate', '', 'The fixed 崩坏3 pair demonstrates service overlap across distinct names. The KadishJoey adapter builds `/book/{bookid}/{chapterid}` and expects URL-like IDs. The handahao adapter defines the same book route, extracts numeric card IDs and accepts `ep_1`. A public GET of book `1001` returned HTTP 200 with title `逃离长空篇—《崩坏3》IP站` (body SHA-256 `32ba7ed0e5cf4458d05b485be8751f0fc3f00eb8cabe6aefa59c99ddb465fb8f`). Chapter `1` returned HTTP 200 with title `序章 琪亚娜·出击—《崩坏3》IP站` (`084822b61ce54cf8698bebe1cffbdaf2ab03c10b8eebbadf3d68c6826c2329d8`). [Book](https://comic.bh3.com/book/1001) · [Chapter](https://comic.bh3.com/book/1001/1)', '', 'The archived VeneraX run passed details, chapter and image decode on `bh3` with `1001` / `ep_1`. On `3_31_7d315c` the VeneraX run stopped before details. The `bh3` source declares Apache-2.0. The other source lacks an inline license marker and the GitHub license endpoint returned 404 at its fixed revision. The adapted code and reading history therefore need separate permission and compatibility review. [bh3 source](https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/a59bdea5b75b00f3770c2b831ef830aac05cc67e/bh3.js) · [3_31_7d315c source](https://raw.githubusercontent.com/KadishJoey/venera-json/180044b426aa2772be5633f511e876ddf8b347f0/3_31_7d315c.js)', '', '## Reproduction and evidence', '', 'Run `python scripts/site_merge_inventory.py` from this checkout with full Git history. `--refresh` re-extracts line-numbered endpoint fields and inline license markers from SHA-verified fixed source text. Neither mode executes adapters. The offline report reuses the checked-in extraction. Public control pages are point-in-time observations and may change.', '', 'Join `data/site-build-inventory.jsonl` to `data/site-adapter-evidence.jsonl` by full SHA. Each location maps an input name to zero-based indices in `data/site-inventory-snapshots.json`. Read the original row at the indicated Git revision and input path for repository, filename, tracker, review reason and sample. VeneraX is the sole client in the current acceptance policy. Client samples and candidate profile fields contain archived VeneraX evidence. The separately labelled `historicalLedgerOutcome` preserves the original aggregate decision for chronology only. A search keyword is only an input. Most profiles omit returned titles and chapter lists. A missing stage or license marker supplies no positive evidence.']
    (ROOT/'reports/SITE_MERGE_INVENTORY.md').write_bytes(('\n'.join(report)+'\n').encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', action='store_true')
    main(parser.parse_args().refresh)
