"""Rebuild the first MOD review snapshot from the pinned two-index release."""
import json
from pathlib import Path
import subprocess

import cloud_audit as audit

BASE = '5be681c46cd266f3596b46545dd4d6f989c89951'
FILES = {'main': 'index.json', 'extended': 'extended.json', 'mods': 'mods.json'}
OLD_DIGESTS = {
    'main': 'c9ceb54550e4182b84782fa3c2fad442beb0fed8aee002de2e184f5808a00c3b',
    'extended': '4524790258e0ac03f1ccb85b0d11f009d3c111e839d6785603fa2d97b7a3351a',
}


def base_file(root, path):
    return subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=root)


def build(root):
    frozen = 'c6dd46190b55ee42fdad414be1a95a786662962a'
    catalog = 'monitor/catalog.json'
    frozen_catalog = subprocess.check_output(['git', 'show', frozen + ':' + catalog], cwd=root)
    if (root / catalog).read_bytes() != frozen_catalog:
        raise ValueError('此历史回放只适用于原候选目录，当前目录请走正式巡检与暂存。')
    sources = audit.validate_catalog(audit.load(root / 'monitor/catalog.json'))['sources']
    by_id = {item['id']: item for item in sources}
    maintained = {item['key']: item for item in sources if audit.maintained_mod(item)}
    locks = {row['key']: row for row in json.loads(base_file(root, 'data/sources.lock.json'))}
    records = json.loads(base_file(root, 'data/client-results.json'))['records']
    health = {}
    for record in records:
        source = record['source']
        health.setdefault(record['id'], {})[record['runtimeProfile']] = {
            'core': audit.core(source), 'status': source['status'],
        }
    candidate = {channel: [] for channel in FILES}
    rows = []
    seen = set()
    for old, digest in OLD_DIGESTS.items():
        data = base_file(root, 'subscriptions/' + FILES[old])
        assert audit.sha(data) == digest
        for entry in json.loads(data):
            key = entry['key']
            assert key not in seen
            seen.add(key)
            baseline = locks[key]
            if key in maintained:
                item = maintained[key]
                source_path = 'sources/' + key + '.js'
                commit = item['url'].split('/')[5]
                data_local = (root / source_path).read_bytes()
                pinned = subprocess.check_output(['git', 'show', commit + ':' + source_path], cwd=root)
                assert pinned == data_local and audit.sha(pinned) == item['sha256']
                fields = audit.declared_fields(data_local.decode())
                assert (fields['key'], fields['version']) == (key, item['version'])
            else:
                item = by_id[baseline['buildId']]
            channel = audit.channel_for(item, root)
            candidate[channel].append({field: item.get(field, value) for field, value in entry.items()})
            rows.append({'key': key, 'from': old, 'to': channel, 'version': item['version'],
                         'baselineSha256': baseline['sha256'], 'candidateSha256': item['sha256'],
                         'candidateUrl': item['url'], 'sample': baseline['sample'],
                         'baselineHealth': health[baseline['buildId']]})
    assert seen == locks.keys()
    assert {entry['key'] for entry in candidate['mods']} == {'hot_manga', 'wnacg'}
    hashes = {}
    for channel, name in FILES.items():
        path = root / 'subscriptions' / name
        audit.save(path, sorted(candidate[channel], key=lambda entry: entry['key']))
        hashes[name] = audit.sha(path.read_bytes())
    audit.save(root / 'data/mods-first-review.json', {
        'status': 'candidate-only', 'baselineCommit': BASE, 'baselineRelease': 'rolling-6470444848b0529b',
        'baselineAssetHashes': OLD_DIGESTS, 'candidateAssetHashes': hashes,
        'counts': {channel: len(entries) for channel, entries in candidate.items()},
        'entries': sorted(rows, key=lambda row: row['key']),
    })


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[1])
