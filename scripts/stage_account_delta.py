"""Stage an authenticated patrol delta against the exact public three-asset release.

For mode=picacg-diagnostic, pass the downloaded
picacg-venerax-diagnostic/data/account-results.json as --account. For a full run,
pass --account with the downloaded account artifact plus --patrol with the
downloaded venera-patrol-results/patrol.json. `prepare` writes a fresh local
stage; `verify` re-downloads and rechecks the same stage without writing it.
"""
import argparse
import json
from pathlib import Path
import tempfile

import account_evidence
import account_patrol as accounts
import cloud_audit as audit
from official_four import SPECS
import publish_approved as frozen

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = {'main': 'index.json', 'extended': 'extended.json', 'mods': 'mods.json'}
PROTECTED = set(SPECS) | {'jm'}
# 与巡检／冻结同一份契约：可选字段只在为真时出现，缺失即 false（见 audit.subscription_row）。
SUBSCRIPTION_FIELDS = audit.SUBSCRIPTION_FIELDS
SUBSCRIPTION_OPTIONAL_FIELDS = audit.SUBSCRIPTION_OPTIONAL_FIELDS


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf8')


def public_baseline():
    latest = json.loads(frozen.download(f'https://api.github.com/repos/{frozen.REPO}/releases/latest'))
    names = [asset['name'] for asset in latest['assets']]
    frozen.require(latest['tag_name'] == frozen.TAG and not latest['draft'] and not latest['prerelease']
                   and sorted(names) == sorted(frozen.ASSETS), 'Unexpected latest release')
    prefix = f'https://github.com/{frozen.REPO}/releases/download/{frozen.TAG}'
    return {name: frozen.download(f'{prefix}/{name}') for name in frozen.ASSETS}


def diagnostic_patrol(account):
    """Project the account producer's scoped anonymous evidence into the qualifier's input."""
    sites = account['sites']
    frozen.require(len(sites) == 1 and sites[0]['key'] == 'picacg', 'Expected one Picacg diagnostic site')
    records = sites[0].get('anonymousRecords', [])
    authenticated = sites[0]['records']
    frozen.require(len(records) <= 1 and len(authenticated) <= 1, 'Expected one record per diagnostic phase')
    for record in records + authenticated:
        frozen.require(record['id'] == accounts.DIAGNOSTIC_SOURCE and record['runtimeProfile'] == 'venerax',
                       'Unexpected diagnostic record')
    frozen.require(account['cli']['commit'] == accounts.DIAGNOSTIC_CLI, 'Unexpected diagnostic CLI commit')
    return {**account, 'checkedAt': account.get('anonymousCheckedAt'), 'records': records}


def approved_rows(root, files, account, patrol=None):
    """Construct rows from the reviewed catalog and the shared same-run eligibility check."""
    catalog = audit.validate_catalog(audit.load(root / 'monitor/catalog.json'))
    plan = accounts.validate_plan(audit.load(root / 'monitor/accounts.json'), catalog)
    whitelist = {site['key']: site for site in plan['sites']}
    items = {item['id']: item for item in catalog['sources']}
    frozen_mods = {row['key']: row for row in json.loads(files['mods.json'])}
    notes = audit.load(root / 'monitor/source-notes.json')['notes']
    diagnostic = any('anonymousRecords' in site for site in account['sites'])
    if diagnostic:
        frozen.require(patrol is None, 'Diagnostic evidence comes from the account artifact')
        patrol = diagnostic_patrol(account)
    else:
        frozen.require(patrol is not None, 'A full-run stage requires patrol evidence')
    frozen.require(account.get('ref') == 'refs/heads/main', 'Expected a main-branch account artifact')
    frozen.require(accounts.has_venerax_scope(account), 'Expected VeneraX-only account evidence')
    frozen.require(set(patrol['cli']['clientProfiles']) == {'venerax'} and patrol.get('clientRecords', []) == [],
                   'Expected VeneraX-only patrol evidence')
    records = {}
    for record in patrol['records']:
        frozen.require(record['runtimeProfile'] == 'venerax', 'Expected VeneraX-only patrol evidence')
        build = record['id']
        frozen.require(build not in records, 'Duplicate anonymous build')
        records[build] = record

    approved, decisions = [], {}
    for site in account['sites']:
        key = site['key']
        reviewed = whitelist.get(key)
        frozen.require(reviewed and site['site'] == reviewed['site'] and key not in decisions,
                       'Unexpected or duplicate account site')
        decisions[key] = {'status': 'unproven'}
        if not site['records']:
            decisions[key] = {'status': 'empty'}
            continue
        build = reviewed.get('buildId')
        if key in PROTECTED or build not in records:
            continue
        if diagnostic:
            frozen.require(build == accounts.DIAGNOSTIC_SOURCE, 'Unexpected diagnostic build')
        item = items[build]
        proof = account_evidence.proof(root, catalog, patrol, account, item, records[build])
        if not proof or proof.get('mode') != 'authenticated':
            continue
        channel = proof['channel']
        frozen.require(not diagnostic or channel == 'extended', 'Wrong diagnostic channel')
        if channel == 'mods':
            row = frozen_mods[key].copy()
        else:
            row = audit.subscription_row(item)
        row['description'] = account_evidence.description(root, item, notes, channel)
        approved.append((channel, row))
        decisions[key] = {'status': 'approved', 'buildId': build, 'readingProof': proof}
    return approved, decisions


def apply_verified(files, approved):
    """Merge proof-checked rows while preserving production order and untouched bytes."""
    frozen.verify(files)
    baseline = {name: json.loads(data) for name, data in files.items()}
    rows = {name: entries.copy() for name, entries in baseline.items()}
    original = {row['key']: (name, row) for name, entries in rows.items() for row in entries}
    changes = {}
    for channel, row in approved:
        name, key = CHANNELS[channel], row['key']
        frozen.require(key not in changes and key not in PROTECTED, 'Duplicate or protected key: ' + key)
        old_name, old = original.get(key, (None, None))
        frozen.require((name == 'mods.json') == (key in frozen.MOD_KEYS), 'Wrong MOD channel: ' + key)
        if old and name == 'mods.json':
            frozen.require(old['description'] in row['description'], 'Frozen MOD notes changed: ' + key)
        if old_name == name:
            rows[name][rows[name].index(old)] = row
        else:
            if old:
                rows[old_name].remove(old)
            rows[name].append(row)
        changes[key] = {'before': old_name, 'after': name}
    staged = {name: files[name] if entries == baseline[name] else encoded(entries)
              for name, entries in rows.items()}
    keys = [row['key'] for entries in rows.values() for row in entries]
    frozen.require(len(keys) == len(set(keys)) and set(keys) == original.keys() | changes.keys(),
                   'Unexpected staged membership')
    assets = {name: {'count': len(rows[name]), 'sha256': audit.sha(data)} for name, data in staged.items()}
    baseline_assets = {name: {'count': count, 'sha256': digest}
                       for name, (count, digest) in frozen.ASSETS.items()}
    checksums = ''.join(f"{assets[name]['sha256']}  {name}\n" for name in sorted(assets))
    report = {'baselineTag': frozen.TAG, 'tag': 'rolling-' + audit.sha(checksums.encode())[:16],
              'baselineAssets': baseline_assets, 'assets': assets, 'uniqueKeys': len(keys),
              'changes': changes, 'addedKeys': sorted(k for k, v in changes.items() if v['before'] is None),
              'updatedKeys': sorted(k for k, v in changes.items() if v['before'] is not None),
              'unchangedKeys': sorted(original.keys() - changes.keys())}
    return staged, report


def stage(root, files, account, patrol=None):
    approved, decisions = approved_rows(root, files, account, patrol)
    staged, report = apply_verified(files, approved)
    report['eligibility'] = decisions
    return staged, report


def write_stage(destination, files, report):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        output = Path(tmp) / 'stage'
        output.mkdir()
        for name, data in files.items():
            (output / name).write_bytes(data)
        (output / 'stage-report.json').write_bytes(encoded(report))
        if destination.exists():
            raise FileExistsError(destination)
        output.rename(destination)


def verify_stage(destination, files, report):
    expected = {**files, 'stage-report.json': encoded(report)}
    frozen.require({path.name for path in destination.iterdir()} == expected.keys(), 'Unexpected staged files')
    for name, data in expected.items():
        frozen.require((destination / name).read_bytes() == data, 'Staged bytes differ: ' + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'verify'))
    parser.add_argument('--account', type=Path, required=True, help='downloaded data/account-results.json')
    parser.add_argument('--patrol', type=Path,
                        help='downloaded venera-patrol-results/patrol.json for a full run')
    parser.add_argument('--output', type=Path, required=True, help='local stage directory')
    args = parser.parse_args()
    account = audit.load(args.account)
    patrol = audit.load(args.patrol) if args.patrol else None
    files, report = stage(ROOT, public_baseline(), account, patrol)
    if args.command == 'prepare':
        write_stage(args.output, files, report)
    else:
        verify_stage(args.output, files, report)
    print(encoded(report).decode('utf8'), end='')


if __name__ == '__main__':
    main()
