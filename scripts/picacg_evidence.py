"""Admission evidence for the reviewed login-only official Picacg build."""
from datetime import datetime, timedelta, timezone
import re

DIGEST = 'a404719b7f3f338911dd0a8a77a73fc50c6aa22048cf6458413f7b5a5a9d152b'
URL = 'https://raw.githubusercontent.com/venera-app/venera-configs/a04e05591f7832f7166d6660546613c114d6738a/picacg.js'
CHAIN = ('runtime.load', 'source.load', 'account.login', 'search.load', 'comic.loadInfo',
         'comic.loadEp', 'image.download', 'image.decode')


def utc_now():
    return datetime.now(timezone.utc)


def same_round(patrol, account):
    """UTC completions must be within 24h of review and within the 180-minute patrol job window."""
    now = utc_now()
    try:
        times = [datetime.fromisoformat(e['checkedAt']) for e in (patrol, account)]
    except (ValueError, KeyError, TypeError):
        return False
    return (all(t.utcoffset() == timedelta(0) and now - timedelta(days=1) <= t <= now for t in times)
            and abs(times[0] - times[1]) <= timedelta(hours=3))


def anonymous_gate(source):
    stages = source['stages']
    def statuses(path):
        return [s['status'] for s in stages if s['path'] == path]
    if source['status'] != 'failed' or statuses('search.load') != ['failed'] or any(
            statuses(path) != ['passed'] for path in ('runtime.load', 'source.load')):
        return False
    skipped = {
        'credentials_missing': ('account.login', 'favorites.loadComics'),
        'missing_input': ('comic.loadInfo', 'comic.loadEp', 'comic.loadComments', 'comic.onClickTag',
                          'account.reLogin', 'comic.onImageLoad', 'comic.onThumbnailLoad'),
        'dependency_failed': ('image.download',),
        'mutation_disabled': ('account.logout', 'favorites.addOrDelFavorite', 'comic.likeComic',
                              'comic.sendComment', 'comic.likeComment'),
    }
    for s in stages:
        if s['status'] == 'passed':
            continue
        path, category = s['path'], s.get('category')
        if s['status'] == 'skipped' and path in skipped.get(category, ()):
            continue
        if s['status'] == 'failed' and s.get('reason') == 'Not logged in':
            if category == 'auth_required' and path in ('search.load', 'categoryComics.load', 'categoryComics.ranking.load'):
                continue
            if category == 'config_error' and re.fullmatch(r'explore\[[0-4]\]\.load', path):
                continue
        return False
    return statuses('account.login') == ['skipped']


def proof(root, catalog, patrol, account, item, anonymous):
    import account_patrol as accounts
    import cloud_audit as audit

    if (not account or item['id'] != DIGEST or item['sha256'] != DIGEST or item['key'] != 'picacg'
            or item['url'] != URL or item['repository'] != audit.OFFICIAL_REPOSITORY
            or item['runtimeProfile'] != 'venerax' or anonymous['id'] != DIGEST
            or anonymous['runtimeProfile'] != 'venerax' or anonymous['inputs'] != item['sample']
            or anonymous['source'].get('sourceSha256') != DIGEST or anonymous['source']['key'] != 'picacg'
            or anonymous['source'].get('version') != item['version'] or not anonymous_gate(anonymous['source'])):
        return None
    run, attempt = patrol.get('runUrl'), patrol.get('runAttempt')
    if (not isinstance(run, str) or not re.fullmatch(r'https://github\.com/laincat/vensrc/actions/runs/[1-9][0-9]*', run)
            or account.get('runUrl') != run or not isinstance(attempt, str)
            or not re.fullmatch('[1-9][0-9]*', attempt) or account.get('runAttempt') != attempt
            or not same_round(patrol, account)
            or account.get('schemaVersion') != 1 or account.get('catalogSha256') != patrol['catalogSha256']):
        return None
    # Independent jobs build separate images, so only the build time and image ID vary.
    def cli_identity(cli):
        return {k: v for k, v in cli.items() if k not in ('checkedAt', 'imageId')}
    cli = cli_identity(patrol['cli'])
    if (cli.get('repository') != 'Gandum2077/venera-patrol-cli' or not re.fullmatch('[0-9a-f]{40}', cli.get('commit', ''))
            or not re.fullmatch('[0-9a-f]{64}', cli.get('packageLockSha256', ''))
            or not {'version', 'adapterSha256', 'clientProfiles', 'image', 'nodeVersion', 'patches'} <= cli.keys()
            or cli != cli_identity(account['cli'])):
        return None
    path = root / 'monitor/accounts.json'
    plan = accounts.validate_plan(audit.load(path), catalog)
    approved = [s for s in plan['sites'] if s['key'] == 'picacg']
    if (len(approved) != 1 or approved[0].get('buildId') != DIGEST or approved[0].get('loginReviewed') is not True
            or approved[0]['secret'] != 'PATROL_AUTH_PICACG' or approved[0].get('credentialKey', 'picacg') != 'picacg'
            or account.get('accountPlanSha256') != audit.sha(path.read_bytes())):
        return None
    sites = [s for s in account['sites'] if s['key'] == 'picacg']
    if len(sites) != 1 or sites[0]['site'] != approved[0]['site']:
        return None
    records = [r for r in sites[0]['records'] if r['runtimeProfile'] == 'venerax']
    if len(records) != 1:
        return None
    record = records[0]
    source = record['source']
    if (record != accounts.sanitized(record) or record['id'] != DIGEST or record['inputs'] != item['sample']
            or source['key'] != 'picacg' or source.get('sourceSha256') != DIGEST
            or source['status'] not in ('passed', 'partial') or any(s['status'] == 'failed' for s in source['stages'])):
        return None
    chain = [(s['path'], s['status']) for s in source['stages'] if s['path'] in CHAIN]
    if chain != [(p, 'passed') for p in CHAIN]:
        return None
    return {'mode': 'authenticated', 'anonymousStatus': anonymous['source']['status'],
            'accountStatus': source['status'], 'runUrl': run, 'runAttempt': attempt,
            'accountCheckedAt': account['checkedAt'], 'accountPlanSha256': account['accountPlanSha256']}
