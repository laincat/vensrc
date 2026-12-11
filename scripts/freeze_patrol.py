"""Freeze three release assets from an overlaid config checkout and one patrol attempt.

冻结发布一律使用 CI 巡检产出的候选 artifact（data/、reports/、subscriptions/ 与同轮访问结果）
覆盖到 config-commit 检出目录；本地重跑候选只用于诊断，缺少真实 run 身份时 publish 会直接失败，
不会静默丢弃账号凭据。
"""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import cloud_audit as audit
import release_index
import publish_approved
import subscription_lanes
from publish_approved import require
from subscription_lanes import HEAT_COMMIT, heat_table

PREVIOUS_COMMIT = None
PREVIOUS_BATCH = None
PREVIOUS_TAG = None
ASSETS = subscription_lanes.ASSETS
PUBLIC = ('name', 'key', 'version', 'fileName', 'url', 'minAppVersion')
# 可选字段：只在确实为真时写进条目，缺失即 false（契约见 audit.subscription_row）。
PUBLIC_OPTIONAL = audit.SUBSCRIPTION_OPTIONAL_FIELDS
RUN_URL = r'https://github\.com/[\w.-]+/[\w.-]+/actions/runs/[1-9][0-9]*'


# 视为瞬时的失败类别：只有这些类别造成的 MOD 缺口才允许用 --allow-missing-mod 放行。
TRANSIENT_CATEGORIES = subscription_lanes.TRANSIENT_CATEGORIES


def mod_gap_report(mods_keys, records):
    """本批 mods 相对 MOD_KEYS 的缺口：每个缺失 key 的本轮失败类别，以及是否全属瞬时类。"""
    missing = sorted(set(subscription_lanes.MOD_KEYS) - set(mods_keys))
    report = []
    for key in missing:
        categories = set()
        for record in records.values():
            source = record['source']
            if source['key'] != key:
                continue
            categories.update(stage.get('category') or stage['status'] for stage in source['stages']
                              if stage['status'] not in ('passed', 'recovered'))
        report.append({'key': key, 'categories': sorted(categories),
                       'transient': bool(categories) and categories <= TRANSIENT_CATEGORIES})
    return report


def record_mod_gaps(manifest, evidence, gaps):
    """把本批显式放行的 MOD 缺口写进 manifest 与 evidence（发布说明据此生成）。"""
    if gaps:
        manifest['modGaps'] = gaps
        evidence['modGaps'] = gaps
    return manifest, evidence


def check_mod_set(mods_keys, records, allowed=()):
    """mods.json 的 key 集合按 MOD_KEYS 校验。

    默认要求严格相等；给了 allowed（--allow-missing-mod）时，缺失的 key 必须与清单完全一致，
    多给、少给都失败，并返回缺口记录（写进冻结批次与 Release 说明）。
    """
    mods_keys, allowed = set(mods_keys), set(allowed)
    extra = sorted(mods_keys - set(subscription_lanes.MOD_KEYS))
    if extra:
        raise ValueError('mods 出现 MOD_KEYS 之外的 key：' + ', '.join(extra))
    gaps = mod_gap_report(mods_keys, records)
    missing = {gap['key'] for gap in gaps}
    if missing != allowed:
        raise ValueError('本批 MOD 缺口与 --allow-missing-mod 不一致（实际缺：{}；参数：{}）'.format(
            ', '.join(sorted(missing)) or '无', ', '.join(sorted(allowed)) or '无'))
    for gap in gaps:
        subscription_lanes.validate_transient_mod_gap(gap)
    if not missing:
        subscription_lanes.require_mod_set(mods_keys)
    return gaps


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf8')


def blob(root, commit, path):
    return subprocess.check_output(['git', '-C', str(root), 'show', f'{commit}:{path}'])


def identity(files):
    assets = {name: {'count': len(json.loads(data)), 'sha256': audit.sha(data)}
              for name, data in files.items()}
    sums = ''.join(f"{assets[name]['sha256']}  {name}\n" for name in sorted(files)).encode('ascii')
    return assets, sums, 'rolling-' + audit.sha(sums)[:16]


def heat_table(root):
    return subscription_lanes.heat_table(root, HEAT_COMMIT)


def absent_causes(lock, candidates, attempted):
    """Why a key has no selection: missing lock, unknown build, or failed login evidence."""
    causes = []
    if lock is None:
        causes.append('本轮没有该 key 的锁定记录（候选未选中）')
    elif not any(item['id'] == lock['buildId'] for item in candidates):
        causes.append(f"锁定构建 {lock['buildId'][:12]}… 不在本轮审阅目录")
    if lock is not None and 'readingProof' not in lock and attempted:
        states = '、'.join(sorted({row['source']['status'] for row in attempted['records']}))
        causes.append(f"同轮登录阅读凭据未通过（{states}）")
    return causes


def bind(state, clients, account, access):
    run, attempt = state['runUrl'], state['runAttempt']
    require(re.fullmatch(RUN_URL, run) and re.fullmatch('[1-9][0-9]*', attempt), 'Invalid patrol identity')
    require(state['ref'] == account['ref'] == 'refs/heads/main', 'Expected main config')
    for record in (clients, account):
        require((record['runUrl'], record['runAttempt']) == (run, attempt), 'Mixed patrol attempts')
    require(access['patrolRunUrl'] == run and re.fullmatch(RUN_URL, access['diagnosticRunUrl'])
            and access['diagnosticRunUrl'].rsplit('/', 1)[0] == run.rsplit('/', 1)[0], 'Mixed access runs')
    require(access.get('patrolRunAttempt', attempt) == attempt, 'Mixed access attempts')
    require(state['checkedAt'] == clients['checkedAt'] == access['checkedAt'], 'Mixed patrol timestamps')
    require(state['cli'] == clients['cli'] == access['cli'], 'Mixed patrol CLI metadata')
    times = [datetime.fromisoformat(p['checkedAt']) for p in (state, account)]
    require(all(t.utcoffset() == timedelta(0) for t in times) and abs(times[0] - times[1]) <= timedelta(hours=3),
            'Account evidence outside patrol window')


def choose(key, candidates, lock, records, mod_keys, policy, community):
    if key not in mod_keys:
        for item in candidates:
            if not lock or item['id'] != lock['buildId']:
                continue
            if item.get('selfHosted'):
                # 自托管源只做契约级验收：演示实例能不能搜到东西不决定去留。
                if audit.selfhosted_contract(item, records[item['id']]['source'])[0]:
                    return item
                continue
            return item
        return None
    eligible = []
    for item in candidates:
        source = records[item['id']]['source']
        if (item['repository'].casefold() == audit.SELF_MAINTAINED
                and audit.pinned_repository(item['url']) == audit.SELF_MAINTAINED
                and re.fullmatch(r'https://raw\.githubusercontent\.com/' + re.escape(audit.SELF_MAINTAINED)
                                 + r'/[a-f0-9]{40}/sources/' + re.escape(key) + r'\.js', item['url'])
                and not audit.excluded_official(item, policy, community)
                and (audit.core(source)
                     or (lock and lock['buildId'] == item['id'] and lock.get('readingProof'))
                     # 自托管 MOD 的默认实例可能指向用户自己的地址（例如 127.0.0.1），
                     # CI 里必然连不上，只能按契约级验收判定，与上游自托管源同一套判据。
                     or (item.get('selfHosted')
                         and audit.selfhosted_contract(item, source)[0]))):
            eligible.append(item)
    def score(item):
        return audit.subscription_score(item, records[item['id']]['source'], False, bool(
            lock and lock['buildId'] == item['id'] and lock.get('readingProof')))
    return max(eligible, key=score, default=None)


def readback(item, source, fetch):
    require(audit.pinned_repository(item['url']) == item['repository'].casefold(), 'Wrong repository: ' + item['key'])
    raw = fetch(item['url'])
    digest = audit.sha(raw)
    require(digest == item['id'] == item['sha256'] == source['sourceSha256'], 'Source hash differs: ' + item['key'])
    fields = audit.declared_fields(raw.decode('utf-8-sig'))
    for field in ('key', 'version', 'name'):
        require(fields.get(field) == source[field], f"{item['key']} declaration differs: {field}")
    require(all(fields.get(k) == item[k] for k in ('key', 'version')) and
            fields.get('minAppVersion', '1.0.0') == item['minAppVersion'], 'Catalog declarations differ: ' + item['key'])
    if item.get('selfHosted'):
        # 自托管源的契约级验收：静态声明与请求约定必须在固定字节里能核到。
        code = raw.decode('utf-8-sig')
        require(audit.self_hosted_declaration(code), 'Self-hosted settings missing: ' + item['key'])
        missing = audit.selfhosted_conventions(code)
        require(not missing, 'Self-hosted conventions missing: ' + item['key'] + '（' + '、'.join(missing) + '）')
    return {'url': item['url'], 'sha256': digest, 'declared': fields}


def public_row(item):
    """待发布条目：基础字段 + 仅在为真时出现的可选标记（与巡检候选同一份实现）。"""
    return audit.subscription_row(item)


def carried_row(prior):
    """沿用上一批已批准的条目字节，包括它当时带的可选标记。"""
    return {field: prior[field] for field in (*PUBLIC, 'description', *PUBLIC_OPTIONAL)
            if field in prior}


def merged_row(prior, row):
    """本轮选中行叠在上一批行上；可选标记以本轮为准，取消自托管时也要能把旧标记丢掉。"""
    merged = {**prior, **row}
    for field in PUBLIC_OPTIONAL:
        if field not in row:
            merged.pop(field, None)
    return merged


def check_optional_fields(files, items):
    """发布出去的可选标记必须与清单一致：自托管带 `true`，其余条目一个键都不多。

    白名单不再卡“必须有这个字段”是因为候选可能是契约补齐前的旧产物；客户端看不到这个标记
    就当成非自托管去自动装。所以把口径卡在真正发出去的字节上：缺失即 false，多写也是错。
    """
    by_url = {item['url']: item for item in items}
    for name in ASSETS:
        for row in json.loads(files[name]):
            item = by_url.get(row['url'])
            require(item is not None and item['key'] == row['key'], 'Unknown build: ' + row['key'])
            expected = {'selfHosted': True} if audit.is_self_hosted(item) else {}
            actual = {field: row[field] for field in PUBLIC_OPTIONAL if field in row}
            require(actual == expected, '可选字段与清单不一致: ' + row['key'])
    return files


def mod_notes(builds, mod_keys, notes_by_id):
    """自托管 MOD 的说明跟着更新日志一起发：只写「相对上游改了什么」。

    订阅说明里那一份带「引用源：…」前缀，日志里重复它没有意义，所以去掉。
    """
    notes = []
    for key in sorted(builds):
        item = builds[key]
        if key in mod_keys and audit.is_self_hosted(item) and item['id'] in notes_by_id:
            notes.append(f"「{item['name']}」{item['version']}：" +
                         re.sub(r'^引用源：[^。]+。', '', notes_by_id[item['id']]))
    return notes


def assemble(previous, selected, decisions):
    old = {name: json.loads(data) for name, data in previous.items()}
    before = {r['key']: (name, r) for name, rows in old.items() for r in rows}
    files = {}
    for name, prior in old.items():
        order = [r['key'] for r in prior]
        keys = {k for k, (channel, _) in selected.items() if channel == name}
        rows = [merged_row(r, selected[r['key']][1]) for r in prior if r['key'] in keys]
        rows.extend(selected[k][1] for k in sorted(keys.difference(order)))
        files[name] = previous[name] if rows == prior else encoded(rows)
    changes = []
    for key in sorted(before.keys() | selected.keys()):
        prior, now = before.get(key), selected.get(key)
        if prior and now and prior[0] == now[0]:
            # 同一通道内实际发布的是「上一批行 + 本轮行」，可选标记也按这个合并结果比。
            now = (now[0], merged_row(prior[1], now[1]))
        if prior == now:
            continue
        detail = f"{prior[0] if prior else '未收录'} → {now[0] if now else '移除'}"
        if prior and now:
            fields = [k for k in sorted(prior[1].keys() | now[1].keys())
                      if prior[1].get(k) != now[1].get(k)]
            if fields:
                detail += '（更新 ' + '、'.join(fields) + '）'
        changes.append({'key': key, 'reason': detail + '。' + decisions[key]['reason']})
    return files, changes


def validated_round(root, config):
    paths = ('monitor/catalog.json', 'monitor/source-notes.json', 'monitor/accounts.json',
             'monitor/clients.json', 'monitor/official-keys.json', 'scripts/client_bridge.mjs',
             'scripts/prepare_client.py', *(f'{publish_approved.BATCH}/{name}' for name in ASSETS))
    originals = {path: blob(root, config, path) for path in paths}
    canonical = True
    for path, original in originals.items():
        local = (root / path).read_bytes()
        if local != original:
            require(local.replace(b'\r\n', b'\n') == original, 'Wrong config revision: ' + path)
            canonical = False
    if canonical:
        return release_index.validate(root)
    # Recreate the validator's input with exact tracked bytes, including its hash-bound CLI adapter.
    with tempfile.TemporaryDirectory() as directory:
        view = Path(directory)
        for path, data in originals.items():
            dest = view / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        for folder in ('data', 'subscriptions', 'reports'):
            (view / folder).mkdir(exist_ok=True)
            for source in (root / folder).iterdir():
                if source.is_file():
                    shutil.copyfile(source, view / folder / source.name)
        return release_index.validate(view)


def self_hosted_fallback(key, candidates, prior_rows, decision):
    """自托管源不参与自动摘除：本轮没选到构建时保留上一批已批准的行。

    演示实例不可达、源码变更未过契约级都算“待人工处理”，不得把已批准的构建从
    订阅里静默移除；返回 (通道, 行) 交给 assemble 直接沿用，或 None。
    """
    builds = [item for item in candidates if item.get('selfHosted')]
    prior = prior_rows.get(key)
    if not builds or prior is None:
        return None
    decision.update(
        asset='extended.json', selfHosted=True,
        buildId=next((item['id'] for item in builds if item['url'] == prior['url']), None),
        status=audit.SELF_HOSTED_UNVERIFIED, eligibility='contract',
        reason='自托管源不参与自动摘除：本轮未取得契约级验证或演示实例不可达，'
               '保留上一批已批准的版本，待人工处理。')
    return 'extended.json', carried_row(prior)


def generate(root, fetch=audit.request, *, previous_commit=PREVIOUS_COMMIT,
             previous_batch=PREVIOUS_BATCH, previous_tag=PREVIOUS_TAG, allow_missing_mods=()):
    require(__debug__, 'Validator requires Python assertions')
    if previous_commit is None or previous_batch is None or previous_tag is None:
        require(previous_commit is None and previous_batch is None and previous_tag is None,
                'Previous release identity must be given together')
        # 新批次必须接在已发布的最新批准批次后面；root 常是旧配置提交的检出，不能当基线。
        previous_tag, previous_commit, previous_batch = subscription_lanes.baseline(
            subscription_lanes.REPOSITORY)
    config = (root / 'config-commit.txt').read_text(encoding='ascii').strip()
    require(re.fullmatch('[a-f0-9]{40}', config), 'Invalid config commit')
    require(re.fullmatch('[a-f0-9]{40}', previous_commit) and
            re.fullmatch(r'reports/batches/[\w.-]+', previous_batch) and
            re.fullmatch(r'rolling-[a-f0-9]{16}', previous_tag), 'Invalid previous release identity')
    state, access = validated_round(root, config)
    clients = audit.load(root / 'data/client-results.json')
    account = audit.load(root / 'data/account-results.json')
    bind(state, clients, account, access)
    previous = {name: blob(root, previous_commit, f'{previous_batch}/{name}') for name in ASSETS}
    prior_assets, _, prior_tag = identity(previous)
    require(prior_tag == previous_tag, 'Previous release identity differs')
    mod_keys = {r['key'] for r in json.loads(previous['mods.json'])}
    heat = heat_table(root)
    items = audit.load(root / 'monitor/catalog.json')['sources']
    grouped = defaultdict(list)
    for item in items:
        grouped[item['key']].append(item)
        if item['repository'].casefold() == audit.SELF_MAINTAINED:
            mod_keys.add(item['key'])
    policy, community = audit.official_policy(root), audit.community_keys(items)
    locks = {r['key']: r for r in audit.load(root / 'data/sources.lock.json')}
    records = {r['id']: r for r in clients['records']}
    login_sites = {site['key']: site for site in account.get('sites', []) if site.get('records')}
    notes_by_id = audit.load(root / 'monitor/source-notes.json')['notes']
    prior_rows = {r['key']: r for data in previous.values() for r in json.loads(data)}
    decisions, selected, builds = {}, {}, {}
    for key in sorted(prior_rows.keys() | grouped.keys()):
        candidates, lock = grouped[key], locks.get(key)
        item = choose(key, candidates, lock, records, mod_keys, policy, community)
        decision = decisions[key] = {'hourlyBuildId': lock['buildId'] if lock else None,
                                     'hourlyChannel': lock['channel'] if lock else None}
        if not item:
            kept = self_hosted_fallback(key, candidates, prior_rows, decision)
            if kept:
                selected[key] = kept
                continue
            details = []
            decision['records'] = []
            # “没有锁定记录”和“有记录但凭据不合格”是两件事，不能都写成登录没过。
            details.extend(absent_causes(lock, candidates, login_sites.get(key)))
            for i in candidates:
                source = records[i['id']]['source']
                failure = audit.core_break(source)
                if key in mod_keys and i['repository'].casefold() != audit.SELF_MAINTAINED:
                    why = '同 key 只收录本仓维护版'
                elif audit.excluded_official(i, policy, community):
                    why = '同 key 存在社区实现，排除官方原版' if audit.is_official_item(i) else '未满足高于官方基线的版本要求'
                elif audit.excluded_jm(i):
                    why = 'jm 限定 BB-CHICKEN 原版'
                elif failure:
                    why = f"{failure['breakAt']}（{failure['category']}）"
                else:
                    why = '缺少本轮合格锁定记录'
                details.append(f"{i['repository']} {i['version']}：{why}")
                decision['records'].append({'id': i['id'], 'status': source['status'], 'reason': why})
            decision['reason'] = '本轮未收录。' + ('；'.join(details) if details else '本轮审阅目录无此 key')
            continue
        same_lock = lock and lock['buildId'] == item['id']
        proof = lock.get('readingProof') if same_lock else None
        name, reason = subscription_lanes.lane(
            key, proof is not None, audit.author_jm(item), heat, mod_keys,
            self_hosted=audit.is_self_hosted(item))
        if not same_lock:
            reason += '；据同轮巡检记录择优选取维护版'
        description = lock['description'] if same_lock else audit.source_annotation(item, notes_by_id)
        prior = prior_rows.get(key)
        if prior and audit.pinned_repository(prior['url']) != audit.pinned_repository(item['url']):
            # 换库会替换客户端脚本并清除源内登录及数据，更新日志必须写明。
            reason += (f"；来源仓库由 {audit.pinned_repository(prior['url'])} "
                       f"换为 {audit.pinned_repository(item['url'])}")
        if (prior and all(prior[k] == item[k] for k in ('url', 'version'))
                and description == '引用源：' + item['repository'] and not prior['description'].endswith('需登录')):
            description = prior['description']
        if proof and not description.endswith('需登录'):
            description += '；需登录'
        description = audit.item_annotation(item, description)
        row = public_row(item)
        row['description'] = description
        selected[key] = (name, row)
        builds[key] = item
        decision.update(asset=name, reason=reason, buildId=item['id'],
                        status=audit.published_status(item, records[item['id']]['source']),
                        eligibility='authenticated' if proof else (
                            'contract' if audit.is_self_hosted(item) else 'anonymous-core'),
                        heat=heat.get(key))
        if audit.is_self_hosted(item):
            decision['selfHosted'] = True
        if proof:
            decision['readingProof'] = proof
        if same_lock and 'authorNotesSha256' in lock:
            decision['authorNotesSha256'] = lock['authorNotesSha256']
    require(selected, 'No eligible builds')
    def verify(key):
        item = builds[key]
        receipt = readback(item, records[item['id']]['source'], fetch)
        if audit.author_jm(item):
            for filename in audit.JM_DOCUMENTS:
                url = item['url'].rsplit('/', 1)[0] + '/' + filename
                require(audit.sha(fetch(url)) == decisions[key]['authorNotesSha256'][filename],
                        'Pinned author document differs: ' + filename)
        return receipt
    with ThreadPoolExecutor(max_workers=6) as pool:
        for key, receipt in zip(builds, pool.map(verify, builds), strict=True):
            decisions[key]['readback'] = receipt
    files, changes = assemble(previous, selected, decisions)
    check_optional_fields(files, items)
    # 本批 mods 默认必须与 MOD_KEYS 完全相等；只有显式 --allow-missing-mod 时才允许缺口，
    # 且缺口清单会写进 manifest/evidence 与 Release 说明，不静默。
    gaps = check_mod_set((row['key'] for row in json.loads(files['mods.json'])), records, allow_missing_mods)
    assets, sums, tag = identity(files)
    provenance = {k: state[k] for k in ('runUrl', 'checkedAt', 'runAttempt', 'catalogSha256')}
    provenance.update(configCommit=config, accessRunUrl=access['diagnosticRunUrl'])
    notes = mod_notes(builds, mod_keys, notes_by_id)
    manifest = dict(previousTag=prior_tag, previousCommit=previous_commit, previousBatch=previous_batch,
                    previousAssets=prior_assets, assets=assets, changes=changes,
                    **({'notes': notes} if notes else {}), **provenance)
    evidence = dict(**provenance, heatCommit=HEAT_COMMIT, cliCommit=state['cli']['commit'], keys=decisions)
    record_mod_gaps(manifest, evidence, gaps)
    return {**files, 'manifest.json': encoded(manifest), 'evidence.json': encoded(evidence),
            'SHA256SUMS': sums, 'content-tag.txt': (tag + '\n').encode('ascii')}


def account_addition(files, previous, key):
    """Apply a reviewed single account addition to the last approved public snapshot."""
    manifest = json.loads(files['manifest.json'])
    evidence = json.loads(files['evidence.json'])
    require(identity(previous)[0] == manifest['previousAssets'], 'Previous snapshot mismatch')
    require(not any(row['key'] == key for data in previous.values() for row in json.loads(data)),
            'Account addition already present')
    chosen = evidence['keys'][key]
    proof = chosen.get('readingProof', {})
    require(chosen['eligibility'] == 'authenticated' and chosen['asset'] == 'extended.json'
            and proof.get('channel') == 'extended' and proof.get('runUrl') == manifest['runUrl']
            and proof.get('runAttempt') == manifest['runAttempt'], 'Missing authenticated extended approval')
    entry, = [row for row in json.loads(files['extended.json']) if row['key'] == key]
    require(entry['description'].endswith('需登录'), 'Missing login label')
    updated = dict(previous)
    updated['extended.json'] = encoded(json.loads(previous['extended.json']) + [entry])
    assets, sums, tag = identity(updated)
    change, = [change for change in manifest['changes'] if change['key'] == key]
    manifest.update(assets=assets, changes=[change], scope={'accountAddition': key})
    evidence.update(keys={key: chosen}, scope=manifest['scope'])
    return {**updated, 'manifest.json': encoded(manifest), 'evidence.json': encoded(evidence),
            'SHA256SUMS': sums, 'content-tag.txt': (tag + '\n').encode('ascii')}


def freeze(root, output, *, add_account_key=None, **options):
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError('Expected empty output directory')
    files = generate(root, **options)
    if add_account_key:
        manifest = json.loads(files['manifest.json'])
        previous = {name: blob(root, manifest['previousCommit'], f"{manifest['previousBatch']}/{name}")
                    for name in ASSETS}
        files = account_addition(files, previous, add_account_key)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp) / 'batch'
        stage.mkdir()
        for name, data in files.items():
            (stage / name).write_bytes(data)
        if output.exists():
            output.rmdir()
        stage.rename(output)
    return files['content-tag.txt'].decode('ascii').strip()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description=__doc__, epilog='输入必须是 CI 候选 artifact；本地重跑仅用于诊断。')
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--add-account-key', help='Only append this newly verified login-required key')
    parser.add_argument('--previous-commit', default=PREVIOUS_COMMIT)
    parser.add_argument('--previous-batch', default=PREVIOUS_BATCH)
    parser.add_argument('--previous-tag', default=PREVIOUS_TAG)
    parser.add_argument('--allow-missing-mod', default='',
                        help='显式允许本批因瞬时故障而缺失的 MOD key（逗号分隔）；缺口与原因会写进批次与 Release 说明')
    args = parser.parse_args()
    allowed = tuple(sorted({key.strip() for key in args.allow_missing_mod.split(',') if key.strip()}))
    unknown = set(allowed) - set(subscription_lanes.MOD_KEYS)
    if unknown:
        parser.error('--allow-missing-mod 含 MOD_KEYS 之外的 key：' + ', '.join(sorted(unknown)))
    print(freeze(args.root.resolve(), args.output.resolve(), previous_commit=args.previous_commit,
                 previous_batch=args.previous_batch, previous_tag=args.previous_tag,
                 add_account_key=args.add_account_key, allow_missing_mods=allowed))
