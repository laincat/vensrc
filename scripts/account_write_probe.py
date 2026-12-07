"""一次性真实写入探针：只做「收藏一个已知作品后删除」和「签到」。

默认关闭，只有同时满足下列条件才可能执行写操作：
  1. 环境变量 VENSRS_ONESHOT_WRITE=1；工作流只在手动触发且输入不是 none 时设置它；
  2. 环境变量 VENSRS_WRITE_SITE 与 --site 完全一致（手动触发的输入就是它）；
  3. 站点出现在本文件的 PLANS 白名单，并在 monitor/accounts.json 中已复核登录；
  4. GITHUB_EVENT_NAME=workflow_dispatch 且 GITHUB_REF=refs/heads/main。
条件不足时只记录一条「未启用」证据，不构造写操作用例，也不启动容器。

评论固定为「无法还原」：白名单内已审阅源码都没有删除评论的能力，写入后无法复原，
因此本模块不会发送任何评论，只如实记录阻塞原因。
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
from datetime import datetime, timezone

import cloud_audit as audit
import account_patrol as accounts

ROOT = Path(__file__).resolve().parents[1]

SWITCH = 'VENSRS_ONESHOT_WRITE'
SITE_INPUT = 'VENSRS_WRITE_SITE'
PHASE_TIMEOUT = 600

# 只允许这三类写入路径；读路径用于取前后数量。
WRITE_PATHS = {'favorites.addOrDelFavorite', 'settings.dailyCheckIn.callback', 'comic.sendComment'}
READ_PATHS = {'favorites.loadComics'}

# 每个站点只登记自己确实能做的项；{work} 是样本作品 ID，{folder} 是默认收藏夹。
PLANS = {
    # 收藏：包子漫画把「加收藏」和「删收藏」分成两个接口，可以逐条核对前后数量。
    'baozi': {
        'favorites': {
            'path': 'favorites.addOrDelFavorite',
            'folder': '0',
            'read': {'favorites.loadComics': {'args': [1, '{folder}']}},
            'add': {'args': ['{work}', '{folder}', True]},
            'remove': {'args': ['{work}', '{folder}', False]},
        },
    },
    # 签到：白名单账号里只有禁漫天堂实现了手动签到；签到由服务端记账，不可撤销。
    'jm': {
        'sign': {'path': 'settings.dailyCheckIn.callback', 'args': []},
    },
}

COMMENT = {
    'item': 'comment',
    'path': 'comic.sendComment',
    'status': 'blocked',
    'restored': None,
    'reason': '白名单内已审阅源码均未实现删除评论能力，发送后无法还原，按约束不执行',
}


def authorized(environ, site, plans=PLANS):
    """四重开关全部满足才返回 True；任何一项不足都原样说明。"""
    if environ.get(SWITCH) != '1':
        return False, '一次性写入开关未打开'
    if not site or environ.get(SITE_INPUT) != site:
        return False, '手动触发输入与站点环境变量不一致'
    if site not in plans:
        return False, '站点不在一次性写入白名单'
    if environ.get('GITHUB_EVENT_NAME') != 'workflow_dispatch':
        return False, '只允许手动触发'
    if environ.get('GITHUB_REF') != 'refs/heads/main':
        return False, '只允许在 main 上运行'
    return True, ''


def rendered(value, work, folder):
    if isinstance(value, str):
        return value.replace('{work}', work).replace('{folder}', folder)
    if isinstance(value, list):
        return [rendered(v, work, folder) for v in value]
    if isinstance(value, dict):
        return {k: rendered(v, work, folder) for k, v in value.items()}
    return value


def favorite_read_cases(plan, work):
    return rendered(plan['read'], work, plan['folder'])


def favorite_write_cases(plan, work, adding):
    return {plan['path']: rendered(plan['add'] if adding else plan['remove'], work, plan['folder'])}


def sign_cases(plan):
    return {plan['path']: {'args': list(plan['args'])}}


def assert_allowed(cases):
    """写操作只允许出现在白名单路径上；读路径单独列出。"""
    for path in cases:
        assert path in WRITE_PATHS or path in READ_PATHS, f'不在允许范围的能力：{path}'
    return cases


def favorite_count(stage):
    """从 favorites.loadComics 的脱敏输出里取条目数。"""
    output = (stage or {}).get('output') or {}
    counts = output.get('counts') if isinstance(output, dict) else None
    if isinstance(counts, dict) and isinstance(counts.get('comics'), int):
        return counts['comics']
    if output.get('type') == 'array' and isinstance(output.get('length'), int):
        return output['length']
    return None


def stage_evidence(phase, stage):
    """只保留时间、接口名、状态、分类和耗时；不保留任何原文。"""
    if not stage:
        return {'phase': phase, 'path': None, 'status': 'not_run'}
    row = {'phase': phase, 'path': stage.get('path'), 'status': stage.get('status')}
    if stage.get('category'):
        row['category'] = stage['category']
    if isinstance(stage.get('durationMs'), int):
        row['durationMs'] = stage['durationMs']
    return row


def find_stage(stages, path):
    return next((s for s in stages if s.get('path') == path), None)


def restored(before, after):
    return isinstance(before, int) and before == after


def favorites_next(add_passed, before, after):
    """写完并重新取数之后该做什么：删回去、停、还是按现象判阻塞。"""
    if not add_passed:
        return 'rollback' if after == before + 1 else 'stop'
    if after != before + 1:
        return 'blocked'
    return 'remove'


def config_for(item, site, secret, allow_mutations, cases):
    source = {
        'inputs': item['sample'],
        'settings': item.get('settings', {}),
        'allowMutations': allow_mutations,
    }
    if secret:
        source['auth'] = site['key']
    if cases:
        source['cases'] = cases
    return {
        'version': 1,
        'configPaths': ['/private/index.json'],
        'output': '/private/reports',
        'defaults': {**audit.POLICY, 'concurrency': 1, 'sourceTimeoutMs': 120000},
        'sources': {item['key']: source},
    }


def container_environment(secret):
    environment = {k: v for k, v in os.environ.items()
                   if not k.startswith('PATROL_AUTH') and k not in ('GH_TOKEN', 'GITHUB_TOKEN')
                   and not k.startswith('VENSRS_')}
    if secret:
        environment['PATROL_AUTH'] = secret
    return environment


def run_phase(work, metadata, item, site, data, secret, cases, allow_mutations):
    """在一个隔离容器里跑一次完整巡检，返回该次运行的阶段结果。"""
    if cases:
        assert_allowed(cases)
    with tempfile.TemporaryDirectory(prefix='write-', dir=work) as directory:
        private = Path(directory)
        (private / 'source.js').write_bytes(data)
        audit.save(private / 'index.json', [{'key': item['key'], 'fileName': '/private/source.js'}])
        audit.save(private / 'config.json',
                   config_for(item, site, secret, allow_mutations, cases))
        command = [
            'docker', 'run', '--rm', '--read-only', '--cap-drop=ALL',
            '--security-opt=no-new-privileges', '--pids-limit=256', '--memory=3g', '--cpus=2',
            '--user', f'{os.getuid()}:{os.getgid()}', '--env', 'HOME=/tmp',
            *(['--env', 'PATROL_AUTH'] if secret else []),
            '--env', 'VENERA_CLIENT_PROFILE=venerax',
            '--env', 'PATROL_WORKER=/usr/local/bin/patrol-worker',
            '--tmpfs', '/tmp:rw,noexec,nosuid,size=1024m',
            '--mount', f'type=bind,source={private},target=/private',
            '--mount', f"type=bind,source={private / 'source.js'},target=/private/source.js,readonly",
            metadata['image'], 'check-all', '--config', '/private/config.json', '--no-env',
        ]
        result = subprocess.run(command, env=container_environment(secret), stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=PHASE_TIMEOUT, check=False)
        if result.returncode not in (0, 1):
            raise ValueError('隔离写入进程异常；原始输出已隐藏')
        reports = list((private / 'reports').glob('*/report.json'))
        if len(reports) != 1:
            raise ValueError('隔离写入未生成唯一报告；原始输出已隐藏')
        report = audit.load(reports[0])
        assert report['schemaVersion'] == 1 and len(report['sources']) == 1
        source = report['sources'][0]
        assert source['key'] == item['key']
        if source.get('sourceSha256'):
            assert source['sourceSha256'] == item['sha256']
        return source


def base_evidence(site, item, metadata, payload):
    return {
        'schemaVersion': 1,
        'probe': 'vensrc-one-shot-write',
        'checkedAt': datetime.now(timezone.utc).isoformat(),
        'site': site.get('site'),
        'key': site['key'],
        'buildId': item['id'],
        'cliCommit': metadata['commit'],
        'work': item['sample'].get('comicId'),
        'runUrl': payload.get('runUrl'),
        'ref': payload.get('ref'),
        'status': 'disabled',
        'stopReason': None,
        'items': [],
    }


def render_markdown(evidence):
    lines = [
        '# 一次性真实写入证据', '',
        f"采集时间：{evidence['checkedAt']}（UTC）。",
        f"站点：{evidence['site']}（`{evidence['key']}`）；构建：`{evidence['buildId']}`。",
        f"CLI：`{evidence['cliCommit']}`。",
        f"运行：{evidence.get('runUrl') or '未记录'}",
        f"结论：{evidence['status']}。",
        '',
        '| 项目 | 接口 | 结果 | 前后数量 | 已还原 | 说明 |',
        '| --- | --- | --- | --- | --- | --- |',
    ]
    for item in evidence['items']:
        counts = item.get('counts') or {}
        before_after = ''
        if counts:
            before_after = f"{counts.get('before')} / {counts.get('after')} / {counts.get('restored')}"
        lines.append('| ' + ' | '.join(audit.text(v) for v in (
            item['item'], item['path'], item['status'], before_after or '—',
            {True: '是', False: '否'}.get(item.get('restored'), '—'),
            item.get('reason') or '；'.join(
                f"{p['phase']}={p['status']}" for p in item.get('phases', [])),
        )) + ' |')
    lines += ['', '证据只保留时间、接口名、状态、分类、耗时和数量，不含 Cookie、Token 或账号标识。',
              '签到由服务端记账，不可撤销；表中的「已还原」对签到如实记为否。', '']
    return '\n'.join(lines)


def save_evidence(work, evidence):
    artifact = work / 'write-artifact'
    audit.save(artifact / 'data/write-evidence.json', evidence)
    (artifact / 'reports').mkdir(parents=True, exist_ok=True)
    (artifact / 'reports/WRITE_EVIDENCE.md').write_text(
        render_markdown(evidence), encoding='utf-8', newline='\n')
    return artifact


def probe(work, site_key):
    catalog = audit.validate_catalog(audit.load(ROOT / 'monitor/catalog.json'))
    plan = accounts.validate_plan(audit.load(ROOT / 'monitor/accounts.json'), catalog)
    items = {i['id']: i for i in catalog['sources']}
    site = next((s for s in plan['sites'] if s['key'] == site_key), None)
    metadata = audit.load(work / 'cli.json')
    assert set(metadata['clientProfiles']) == {'venerax'}
    item = items[site['buildId']] if site and site.get('buildId') else None
    payload = {'runUrl': os.environ.get('AUDIT_RUN_URL'), 'ref': os.environ.get('GITHUB_REF')}
    evidence = base_evidence(site or {'site': site_key, 'key': site_key},
                             item or {'id': '', 'sample': {}}, metadata, payload)
    ok, reason = authorized(os.environ, site_key)
    if not ok:
        evidence['reason'] = reason
        return save_evidence(work, evidence), evidence
    assert site is not None, '站点未在账号白名单内'
    assert site.get('loginReviewed') is True, '站点登录尚未复核，不允许写入'
    assert site.get('authMode', 'password') == 'password', '仅支持口令登录的白名单站点'
    secret = os.environ.get(site['secret'], '')
    assert secret, '缺少本站 Secret'
    credentials = accounts.credentials_from_secret(secret, site)
    secret = json.dumps({site['key']: {'credentials': credentials}}, ensure_ascii=False)
    data = audit.request(item['url'])
    assert audit.sha(data) == item['sha256'], '账号源源码哈希不匹配，停止执行'
    if audit.run('git', 'ls-remote', accounts.CLI_URL, 'HEAD', capture_output=True,
                 text=True).stdout.split()[0] != metadata['commit']:
        raise ValueError('写入前 CLI 已更新，停止并重新获取最新版本')

    plan_for_site = PLANS[site_key]
    work_id = str(item['sample']['comicId'])

    def run(cases, allow_mutations):
        source = run_phase(work, metadata, item, site, data, secret, cases, allow_mutations)
        return {s['path']: s for s in source['stages']}, source

    evidence['status'] = 'partial'
    favorites = plan_for_site.get('favorites')
    if favorites:
        entry = {'item': 'favorites', 'path': favorites['path'], 'status': 'not_run',
                 'restored': None, 'counts': {}, 'phases': []}
        evidence['items'].append(entry)
        read = favorite_read_cases(favorites, work_id)
        stages, _ = run(read, False)
        before = favorite_count(stages.get('favorites.loadComics'))
        entry['phases'].append(stage_evidence('read-before', stages.get('favorites.loadComics')))
        if before is None:
            # 还没发生写入，只是无法快照；不影响另一项的独立判断。
            entry['status'] = 'blocked'
            entry['reason'] = '登录后无法读取收藏列表，未执行写入'
        else:
            entry['counts']['before'] = before
            added, _ = run(favorite_write_cases(favorites, work_id, True), True)
            add_stage = added.get(favorites['path'])
            entry['phases'].append(stage_evidence('write-add', add_stage))
            add_passed = bool(add_stage and add_stage['status'] == 'passed')
            # 无论写入是否成功都重新取数：失败时也可能已经落地，需要据实决定回滚。
            after_add, _ = run(read, False)
            after = favorite_count(after_add.get('favorites.loadComics'))
            entry['phases'].append(stage_evidence('read-after-add', after_add.get('favorites.loadComics')))
            if after is not None:
                entry['counts']['after'] = after
            step = favorites_next(add_passed, before, after)
            if step in ('stop', 'rollback'):
                entry['status'] = 'failed'
                entry['reason'] = '收藏写入接口未通过'
                if step == 'rollback':
                    removed = run(favorite_write_cases(favorites, work_id, False), True)[0]
                    entry['phases'].append(stage_evidence('write-remove', removed.get(favorites['path'])))
            elif step == 'blocked':
                # 没有多出这一条：作品本来就在收藏里或服务端未生效。此时不能再删，
                # 否则会误删既有收藏，所以按停处理。
                entry['status'] = 'blocked'
                entry['reason'] = '写入后收藏数量未按预期加一，为避免误删既有收藏未执行删除'
            else:
                entry['status'] = 'passed'
                removed = run(favorite_write_cases(favorites, work_id, False), True)[0]
                remove_stage = removed.get(favorites['path'])
                entry['phases'].append(stage_evidence('write-remove', remove_stage))
                if not (remove_stage and remove_stage['status'] == 'passed'):
                    entry['status'] = 'failed'
                    entry['reason'] = '收藏还原接口未通过'
            restored_stages, _ = run(read, False)
            final = favorite_count(restored_stages.get('favorites.loadComics'))
            entry['phases'].append(stage_evidence('read-restored', restored_stages.get('favorites.loadComics')))
            if final is not None:
                entry['counts']['restored'] = final
            if entry['status'] == 'blocked':
                entry['restored'] = None
            else:
                entry['restored'] = restored(before, final)
                if not entry['restored']:
                    entry['status'] = 'failed'
                    entry['reason'] = '收藏列表未回到写入前的数量'
            if entry['status'] != 'passed' and not evidence['stopReason']:
                evidence['stopReason'] = entry.get('reason') or '收藏写入或还原阶段失败'

    if plan_for_site.get('sign') and not evidence['stopReason']:
        sign = plan_for_site['sign']
        entry = {'item': 'sign', 'path': sign['path'], 'status': 'not_run', 'restored': False,
                 'irreversible': True, 'phases': []}
        evidence['items'].append(entry)
        stages, _ = run(sign_cases(sign), True)
        stage = stages.get(sign['path'])
        entry['phases'].append(stage_evidence('write-sign', stage))
        entry['status'] = 'passed' if stage and stage['status'] == 'passed' else 'failed'
        if entry['status'] == 'passed':
            again, _ = run(sign_cases(sign), True)
            repeat = again.get(sign['path'])
            entry['phases'].append(stage_evidence('verify-sign', repeat))
            entry['alreadySigned'] = bool(
                repeat and repeat['status'] == 'failed'
                and '已签到' in str(repeat.get('reason', '')))
            if not entry['alreadySigned']:
                entry['status'] = 'unverified'
                entry['reason'] = '重复签到时未得到「今日已签到」回执，无法确认签到已生效'
        else:
            entry['reason'] = '签到接口未通过'
        if entry['status'] != 'passed' and not evidence['stopReason']:
            evidence['stopReason'] = entry.get('reason') or '签到未通过'
        # 签到不可撤销，如实记录「未还原」，并说明没有可逆操作。
        if not entry.get('reason'):
            entry['reason'] = '签到由服务端记账，不可撤销'

    evidence['items'].append(dict(COMMENT))
    failed = [i for i in evidence['items'] if i['status'] in ('failed', 'unverified', 'blocked')]
    evidence['status'] = 'failed' if any(
        i['status'] in ('failed', 'unverified') for i in failed) else (
        'partial' if failed else 'passed')
    return save_evidence(work, evidence), evidence


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['probe'])
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--site', required=True)
    args = parser.parse_args()
    artifact, result = probe(args.work.resolve(), args.site)
    print(f"一次性写入探针：{result['status']}（{result['key']}）；证据在 {artifact}")
