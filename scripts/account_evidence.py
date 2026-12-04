"""Admission of exact reviewed builds using a same-attempt public account receipt."""
from datetime import datetime, timedelta, timezone
import json
import re

import publish_approved
from account_relationship import clean_receipt

CHAIN = ('runtime.load', 'source.load', 'account.login', 'search.load', 'comic.loadInfo',
         'comic.loadEp', 'image.download', 'image.decode')
SKIPPED = {
    'credentials_missing': {'account.login', 'favorites.loadComics'},
    'missing_input': {'comic.loadInfo', 'comic.loadEp', 'comic.loadComments', 'comic.onClickTag',
                      'account.reLogin', 'comic.onImageLoad', 'comic.onThumbnailLoad'},
    'dependency_failed': {'image.download'},
    'mutation_disabled': {'account.logout', 'favorites.addOrDelFavorite', 'comic.likeComic',
                          'comic.sendComment', 'comic.likeComment'},
}


def anonymous_gate(source, sanitized=False):
    stages = source['stages']
    required = {'runtime.load': 'passed', 'source.load': 'passed', 'account.login': 'skipped',
                'search.load': 'failed'}
    if source['status'] not in ('failed', 'partial') or any(
            [s['status'] for s in stages if s['path'] == path] != [status]
            for path, status in required.items()):
        return False
    for stage in stages:
        path, status, category = stage['path'], stage['status'], stage.get('category')
        if status == 'passed' or (status == 'skipped' and path in SKIPPED.get(category, ())):
            continue
        login_required = (stage.get('loginRequired') is True if sanitized else
                          str(stage.get('reason', '')).strip().casefold() == 'not logged in')
        if status == 'failed' and login_required:
            if category == 'auth_required' and path in ('search.load', 'categoryComics.load', 'categoryComics.ranking.load'):
                continue
            if category == 'config_error' and re.fullmatch(r'explore\[\d+\]\.load', path):
                continue
        return False
    return True


def same_round(patrol, account):
    now = datetime.now(timezone.utc)
    times = [datetime.fromisoformat(p['checkedAt']) for p in (patrol, account)]
    return (all(t.utcoffset() == timedelta(0) and now - timedelta(days=1) <= t <= now for t in times)
            and abs(times[0] - times[1]) <= timedelta(hours=3))


def approved_entry(root, item, filename):
    import cloud_audit as audit
    _, digest = publish_approved.ASSETS[filename]
    data = (root / publish_approved.BATCH / filename).read_bytes()
    if audit.sha(data) != digest:
        raise ValueError('Production approval digest mismatch')
    return next((row for row in json.loads(data)
                 if all(row[k] == item[k] for k in ('key', 'version', 'url'))), None)


def account_channel(root, item):
    """Only the production approval can identify a community build's release channel."""
    import cloud_audit as audit
    if audit.pinned_repository(item['url']) != item['repository'].casefold():
        return None
    if item['repository'].casefold() == audit.SELF_MAINTAINED:
        return 'mods' if approved_entry(root, item, 'mods.json') else None
    if item['key'] in publish_approved.MOD_KEYS:
        return None
    return 'extended'


def description(root, item, notes, channel):
    import cloud_audit as audit
    if channel == 'mods':
        return approved_entry(root, item, 'mods.json')['description'] + '\n需登录'
    return audit.source_annotation(item, notes) + ('；需登录' if channel == 'extended' else '')


def valid_receipt(receipt):
    if not isinstance(receipt, dict):
        return False
    clean = clean_receipt(receipt)
    return (receipt == clean and all(clean.values())
            and all(type(receipt[key]) is type(value) for key, value in clean.items()))


def proof(root, catalog, patrol, account, item, anonymous):
    import account_patrol as accounts
    import cloud_audit as audit
    if not account:
        return None
    # Optional evidence is untrusted. Reject malformed records before selecting the rollback build.
    try:
        if (not accounts.has_venerax_scope(account) or patrol.get('clientRecords', []) != []
                or any(r['runtimeProfile'] != 'venerax' for r in patrol.get('records', []))
                or audit.core(anonymous['source'])):
            return None
        policy = audit.official_policy(root, patrol.get('officialExclusions'))
        community = audit.community_keys(catalog['sources'])
        if audit.excluded_official(item, policy, community):
            return None
        alternatives = {candidate['id'] for candidate in catalog['sources']
                        if candidate['key'] == item['key'] and candidate['id'] != item['id']
                        and not audit.excluded_official(candidate, policy, community)}
        if alternatives and any(r['id'] in alternatives and audit.core(r['source'])
                                for r in patrol.get('records', [])):
            return None
        build = item['sha256']
        if not (item['id'] == anonymous['id'] == anonymous['source']['sourceSha256'] == build
                and item['runtimeProfile'] == anonymous['runtimeProfile'] == 'venerax'
                and anonymous['source']['key'] == item['key'] and anonymous['source']['version'] == item['version']
                and anonymous['inputs'] == item['sample']):
            return None
        run, attempt = patrol['runUrl'], patrol['runAttempt']
        if (not re.fullmatch(r'https://github\.com/laincat/vensrc/actions/runs/[1-9][0-9]*', run)
                or not re.fullmatch(r'[1-9][0-9]*', attempt) or account['runUrl'] != run
                or account['runAttempt'] != attempt or patrol['ref'] != 'refs/heads/main'
                or account['ref'] != patrol['ref'] or not same_round(patrol, account)
                or any(type(payload['schemaVersion']) is not int or payload['schemaVersion'] != 1
                       for payload in (patrol, account)) or account['catalogSha256'] != patrol['catalogSha256']
                or patrol['catalogSha256'] != audit.sha((root / 'monitor/catalog.json').read_bytes())):
            return None
        cli = patrol['cli']
        def identity(metadata):
            return {k: v for k, v in metadata.items() if k not in ('imageId', 'checkedAt')}
        if (cli['repository'] != 'Gandum2077/venera-patrol-cli' or not re.fullmatch('[a-f0-9]{40}', cli['commit'])
                or not re.fullmatch('[a-f0-9]{64}', cli['packageLockSha256'])
                or not {'version', 'adapterSha256', 'clientProfiles', 'patches', 'image', 'nodeVersion'} <= cli.keys()
                or identity(cli) != identity(account['cli'])):
            return None
        if not audit.validate_client_metadata(root, cli):
            return None
        plan_path = root / 'monitor/accounts.json'
        if account['accountPlanSha256'] != audit.sha(plan_path.read_bytes()):
            return None
        plan = accounts.validate_plan(audit.load(plan_path), catalog)
        approved, = (s for s in plan['sites'] if s['key'] == item['key'])
        if approved.get('loginReviewed') is not True or approved.get('buildId') != build:
            return None
        site, = (s for s in account['sites'] if s['key'] == item['key'])
        sanitized = 'anonymousRecords' in site
        if not anonymous_gate(anonymous['source'], sanitized):
            return None
        if sanitized:
            if (site['anonymousRecords'] != [anonymous] or anonymous != accounts.sanitized(anonymous)
                    or patrol['checkedAt'] != account['anonymousCheckedAt']):
                return None
        else:
            audit.validate_client_record(anonymous, item, patrol, root=root)
        record, = site['records']
        source = record['source']
        if (site['site'] != approved['site'] or record != accounts.sanitized(record)
                or record['id'] != build or record['inputs'] != item['sample'] or source['key'] != item['key']
                or source['sourceSha256'] != build or source['version'] != item['version']
                or source['status'] not in ('passed', 'partial')
                or any(s['status'] == 'failed' for s in source['stages'])
                or [(s['path'], s['status']) for s in source['stages'] if s['path'] in CHAIN]
                != [(p, 'passed') for p in CHAIN] or not valid_receipt(record.get('readingReceipt'))):
            return None
        channel = account_channel(root, item)
        if channel:
            return {'mode': 'authenticated', 'channel': channel, 'anonymousStatus': anonymous['source']['status'],
                    'accountStatus': source['status'], 'accountPlanSha256': account['accountPlanSha256'],
                    'runUrl': run, 'runAttempt': attempt, 'accountCheckedAt': account['checkedAt'],
                    'readingReceipt': record['readingReceipt']}
    except (AssertionError, AttributeError, KeyError, TypeError, ValueError, OSError):
        return None
