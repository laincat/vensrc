"""一次性真实写入探针：只做「收藏一个已知作品后删除」和「签到」。

默认关闭，只有同时满足下列条件才可能执行写操作：
  1. 环境变量 VENSRS_ONESHOT_WRITE=1；工作流只在手动触发且输入不是 none 时设置它；
  2. 环境变量 VENSRS_WRITE_SITE 与 --site 完全一致（手动触发的输入就是它）；
  3. 站点出现在本文件的 PLANS 白名单，并在 monitor/accounts.json 中已复核登录；
  4. GITHUB_EVENT_NAME=workflow_dispatch 且 GITHUB_REF=refs/heads/main。
条件不足时只记录一条「未启用」证据，不构造写操作用例，也不启动容器。

评论固定为「无法还原」：白名单内已审阅源码都没有删除评论的能力，写入后无法复原，
因此评论路径不在允许发出的写路径里，本模块不可能构造评论用例，只如实记录阻塞原因。
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import cloud_audit as audit
import account_patrol as accounts

ROOT = Path(__file__).resolve().parents[1]

SWITCH = 'VENSRS_ONESHOT_WRITE'
SITE_INPUT = 'VENSRS_WRITE_SITE'
PHASE_TIMEOUT = 600

# 允许发出的写路径。评论不在其中：白名单内没有可删评论的源，代码层面就不允许构造它的用例。
WRITE_PATHS = {'favorites.addOrDelFavorite', 'settings.dailyCheckIn.callback'}
READ_PATHS = {'favorites.loadComics', 'favorites.loadFolders'}

# 每个站点只登记自己确实能做的项；{work} 是被验证作品，{folder} 是默认收藏夹。
PLANS = {
    # 收藏：拷贝漫画的 loadFolders 会逐个账号回报该作品是否已收藏，判定是精确的 0/1，
    # 不受收藏列表分页影响；加收藏和取消收藏也分别用 is_collect=1/0。
    'copy_manga_multi_accounts': {
        'work': 'huoyingrenzhetedian',
        'favorites': {
            'path': 'favorites.addOrDelFavorite',
            'folder': '0',
            'membership': {'favorites.loadFolders': {'args': ['{work}']}},
            'add': {'args': ['{work}', '{folder}', True]},
            'remove': {'args': ['{work}', '{folder}', False]},
        },
    },
    # 禁漫天堂：收藏用收藏列表条目数核对（加一条 / 删一条），签到由服务端记账，不可撤销。
    'jm': {
        'work': '1485211',
        'favorites': {
            'path': 'favorites.addOrDelFavorite',
            'folder': '0',
            'read': {'favorites.loadComics': {'args': [1, '{folder}']}},
            'add': {'args': ['{work}', '{folder}', True]},
            'remove': {'args': ['{work}', '{folder}', False]},
        },
        'sign': {'path': 'settings.dailyCheckIn.callback', 'args': []},
        # 默认域 1=www.cdnhjk.net 打不通时，3=www.cdngwc.net 是本站自己的备用线路。
        'mirror': {'apiDomain': '3'},
        'mirrorName': 'www.cdngwc.net',
        'defaultDomain': 'www.cdnhjk.net',
    },
}

# 计划里这些键是站点元数据，不参与「只允许写哪些接口」的校验。
PLAN_META = {'work', 'mirror', 'mirrorName', 'defaultDomain'}

# 登录探测只发这两个请求，用来区分「凭据失效」和「默认域服务端坏了」。
JM_LOGIN_CLIENT = {'jmVersion': '2.0.16', 'authKey': '18comicAPPContent',
                   'userAgent': 'Mozilla/5.0 (Linux; Android 10; K; wv) AppleWebKit/537.36 '
                                '(KHTML, like Gecko) Version/4.0 Chrome/130.0.0.0 Mobile Safari/537.36'}

COMMENT = {
    'item': 'comment',
    'path': 'comic.sendComment',
    'status': 'blocked',
    'result': '接口存在、无删除能力、未实测',
    'restored': None,
    'reason': '接口存在、无删除能力、未实测：6 个已审阅源只有 sendComment、没有删评论能力，'
              '发了就无法还原，所以不冒险发送',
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


def requested_items(value):
    """允许只跑其中一项；空值和 all 表示两项都跑。"""
    if not value or value == 'all':
        return None
    items = {part for part in value.split(',') if part}
    assert items and items <= {'favorites', 'sign'}, '只能选择 favorites 或 sign'
    return items


def rendered(value, work, folder):
    if isinstance(value, str):
        return value.replace('{work}', work).replace('{folder}', folder)
    if isinstance(value, list):
        return [rendered(v, work, folder) for v in value]
    if isinstance(value, dict):
        return {k: rendered(v, work, folder) for k, v in value.items()}
    return value


def favorite_membership_cases(plan, work):
    return rendered(plan['membership'], work, plan['folder'])


def favorite_read_cases(plan, work):
    return rendered(plan['read'], work, plan['folder'])


def favorite_mode(plan):
    """membership：有收藏状态查询；count：只能数收藏列表条目。"""
    return 'membership' if plan.get('membership') else 'count'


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
    """loadFolders 回报该作品命中几个账号，loadComics 回报收藏条目数；两种都取整数。"""
    output = (stage or {}).get('output') or {}
    counts = output.get('counts') if isinstance(output, dict) else None
    if isinstance(counts, dict):
        for key in ('favorited', 'comics'):
            if isinstance(counts.get(key), int):
                return counts[key]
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


def restored(before, after):
    return isinstance(before, int) and before == after


def favorite_present(value):
    """loadFolders 的命中数：0 表示该作品不在收藏里，1 表示在。"""
    if value == 0:
        return False
    if value == 1:
        return True
    return None


def config_for(item, site, secret, allow_mutations, cases, settings=None):
    source = {
        'inputs': item['sample'],
        'settings': {**item.get('settings', {}), **(settings or {})},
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


def run_phase(work, metadata, item, site, data, secret, cases, allow_mutations, settings=None):
    """在一个隔离容器里跑一次完整巡检，返回该次运行的阶段结果。"""
    if cases:
        assert_allowed(cases)
    with tempfile.TemporaryDirectory(prefix='write-', dir=work) as directory:
        private = Path(directory)
        (private / 'source.js').write_bytes(data)
        audit.save(private / 'index.json', [{'key': item['key'], 'fileName': '/private/source.js'}])
        audit.save(private / 'config.json',
                   config_for(item, site, secret, allow_mutations, cases, settings))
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
        'login': None,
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
        '| 项目 | 接口 | 结果 | 计数（前 → 写后 → 还原后） | 已还原 | 说明 |',
        '| --- | --- | --- | --- | --- | --- |',
    ]
    for item in evidence['items']:
        counts = item.get('counts') or {}
        before_after = ''
        if counts:
            before_after = ' → '.join(str(counts[k]) for k in
                                      ('before', 'afterWrite', 'afterAdd', 'restored')
                                      if isinstance(counts.get(k), int))
        lines.append('| ' + ' | '.join(audit.text(v) for v in (
            item['item'], item['path'], item['status'], before_after or '—',
            {True: '是', False: '否'}.get(item.get('restored'), '—'),
            (f"{item['mirror']}；" if item.get('mirror') else '') + (
                item.get('reason') or item.get('result') or '；'.join(
                    f"{p['phase']}={p['status']}" for p in item.get('phases', []))),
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


def login_status(status, has_uid):
    """把一次登录请求的结果归到可公开的几类，不涉及任何账号内容。"""
    if status is None:
        return 'network_error'
    if status >= 500:
        return 'server_error'
    if status in (401, 403):
        return 'auth_rejected'
    if status == 200 and has_uid:
        return 'credential_ok'
    if status == 200:
        return 'response_without_uid'
    return 'http_error'


def login_conclusion(default, mirror):
    if default['category'] == 'credential_ok':
        return '凭据可用：默认域正常登录'
    if mirror['category'] == 'credential_ok':
        return '凭据可用：镜像能登录，默认域服务端故障'
    if mirror['category'] == 'auth_rejected':
        return '凭据可疑：镜像按鉴权失败拒绝'
    return '无法判定'


def login_attempt(host, credentials, timeout=20):
    """向一个域发一次登录请求；只回报状态码和「响应里有没有 uid」。"""
    time = int(datetime.now(timezone.utc).timestamp())
    token = hashlib.md5(f"{time}{JM_LOGIN_CLIENT['authKey']}".encode()).hexdigest()
    headers = {
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
        'Origin': 'https://localhost',
        'Referer': 'https://localhost/',
        'Authorization': 'Bearer',
        'token': token,
        'tokenparam': f"{time},{JM_LOGIN_CLIENT['jmVersion']}",
        'User-Agent': JM_LOGIN_CLIENT['userAgent'],
        'X-Requested-With': 'com.example.app',
        'Content-Type': 'application/x-www-form-urlencoded',
    }
    body = urlencode({'username': credentials['username'],
                      'password': credentials['password']}).encode()
    request = Request(f"https://{host}/login", data=body, headers=headers, method='POST')
    status = None
    has_uid = False
    try:
        with urlopen(request, timeout=timeout) as response:
            status = response.status
            if status == 200:
                has_uid = response_has_uid(response.read(200000))
    except HTTPError as error:
        status = error.code
        error.close()
    except (URLError, OSError):
        status = None
    return {'host': host, 'status': status,
            'category': login_status(status, has_uid), 'hasUid': has_uid}


def response_has_uid(payload):
    """只看响应里有没有 uid 字段，不保留它的值。"""
    try:
        data = json.loads(payload.decode('utf-8', 'replace'))
    except ValueError:
        return False
    return bool(isinstance(data, dict) and data.get('uid'))


def login_probe(work, site_key):
    """只做两次登录请求：默认域一次、可用镜像一次，发完就停。"""
    ok, reason = authorized(os.environ, site_key)
    catalog = audit.validate_catalog(audit.load(ROOT / 'monitor/catalog.json'))
    plan = accounts.validate_plan(audit.load(ROOT / 'monitor/accounts.json'), catalog)
    site = next((s for s in plan['sites'] if s['key'] == site_key), None)
    evidence = {'schemaVersion': 1, 'probe': 'vensrc-login-probe',
                'checkedAt': datetime.now(timezone.utc).isoformat(),
                'key': site_key, 'runUrl': os.environ.get('AUDIT_RUN_URL'),
                'ref': os.environ.get('GITHUB_REF'), 'status': 'disabled',
                'attempts': [], 'conclusion': None}
    artifact = work / 'login-artifact'
    if not ok:
        evidence['reason'] = reason
        audit.save(artifact / 'data/login-probe.json', evidence)
        return artifact, evidence
    plan_for_site = PLANS[site_key]
    assert plan_for_site.get('defaultDomain') and plan_for_site.get('mirrorName'), '站点未登记域名'
    credentials = accounts.credentials_from_secret(os.environ[site['secret']], site)
    default = login_attempt(plan_for_site['defaultDomain'], credentials)
    mirror = login_attempt(plan_for_site['mirrorName'], credentials)
    evidence['attempts'] = [{'domain': '默认域', **default}, {'domain': '镜像域', **mirror}]
    evidence['conclusion'] = login_conclusion(default, mirror)
    evidence['status'] = 'passed'
    audit.save(artifact / 'data/login-probe.json', evidence)
    (artifact / 'reports').mkdir(parents=True, exist_ok=True)
    lines = ['# 登录探测', '',
             f"时间：{evidence['checkedAt']}（UTC）；站点：`{site_key}`。", '',
             '| 域名 | 主机 | 状态码 | 类别 | 响应含 uid |', '| --- | --- | --- | --- | --- |']
    for attempt in evidence['attempts']:
        lines.append(f"| {attempt['domain']} | {attempt['host']} | {attempt['status']} | "
                     f"{attempt['category']} | {'是' if attempt['hasUid'] else '否'} |")
    lines += ['', f"结论：{evidence['conclusion']}。", '',
              '只发两次 POST /login，不签到、不收藏、不发评论；'
              '不记录账号、口令、响应原文或 uid 值。', '']
    (artifact / 'reports/LOGIN_PROBE.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    return artifact, evidence


def probe(work, site_key, items=None):
    wanted = set(items) if items else {'favorites', 'sign'}
    catalog = audit.validate_catalog(audit.load(ROOT / 'monitor/catalog.json'))
    plan = accounts.validate_plan(audit.load(ROOT / 'monitor/accounts.json'), catalog)
    by_id = {i['id']: i for i in catalog['sources']}
    site = next((s for s in plan['sites'] if s['key'] == site_key), None)
    metadata = audit.load(work / 'cli.json')
    assert set(metadata['clientProfiles']) == {'venerax'}
    item = by_id[site['buildId']] if site and site.get('buildId') else None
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
    work_id = plan_for_site.get('work') or str(item['sample'].get('comicId'))

    def run(cases, allow_mutations, settings=None):
        source = run_phase(work, metadata, item, site, data, secret, cases,
                           allow_mutations, settings)
        stages = {s['path']: s for s in source['stages']}
        if evidence['login'] is None and 'account.login' in stages:
            # 登录结果只记一次，用来区分「账号进不去」和「写接口本身有问题」。
            evidence['login'] = stage_evidence('account.login', stages['account.login'])
        return stages, source

    evidence['status'] = 'partial'
    favorites = plan_for_site.get('favorites')
    if favorites and 'favorites' in wanted:
        mode = favorite_mode(favorites)
        entry = {'item': 'favorites', 'path': favorites['path'], 'status': 'not_run',
                 'restored': None, 'counts': {}, 'phases': []}
        evidence['items'].append(entry)
        read_cases = (favorite_membership_cases(favorites, work_id) if mode == 'membership'
                      else favorite_read_cases(favorites, work_id))
        read_path = 'favorites.loadFolders' if mode == 'membership' else 'favorites.loadComics'

        def read(label):
            stages, _ = run(read_cases, False)
            stage = stages.get(read_path)
            entry['phases'].append(stage_evidence(label, stage))
            return favorite_count(stage)

        def write(adding, label):
            stages, _ = run(favorite_write_cases(favorites, work_id, adding), True)
            stage = stages.get(favorites['path'])
            entry['phases'].append(stage_evidence(label, stage))
            return bool(stage and stage['status'] == 'passed')

        before = read('read-before')
        entry['counts']['before'] = before
        if before is None:
            # 还没发生写入，只是无法快照；不影响另一项的独立判断。
            entry['status'] = 'blocked'
            entry['reason'] = '登录后无法读取收藏数量，未执行写入'
        elif mode == 'membership':
            present = favorite_present(before)
            if present is None:
                entry['status'] = 'blocked'
                entry['reason'] = '无法判定该作品的收藏状态，未执行写入'
            else:
                # 先切到相反状态，再切回原状态：两次写入都能核对，且一定回到原样。
                first_add = not present
                first_ok = write(first_add, 'write-add' if first_add else 'write-remove')
                flipped = read('read-after-write')
                entry['counts']['afterWrite'] = flipped
                if first_ok and flipped == (0 if present else 1):
                    second_ok = write(not first_add, 'write-restore')
                else:
                    second_ok = False
                    entry['reason'] = '首次写入后收藏状态未按预期翻转，已停止后续写入'
                final = read('read-restored')
                entry['counts']['restored'] = final
                entry['restored'] = present == favorite_present(final)
                entry['status'] = 'passed' if second_ok and entry['restored'] else 'failed'
                if not second_ok:
                    entry['reason'] = entry.get('reason') or '还原写入接口未通过'
                elif not entry['restored']:
                    entry['reason'] = '收藏状态未回到写入前的原状，需要人工核对'
        else:
            # 只能数条目：加一条后必须正好多一，删掉后必须正好回到原值。
            add_ok = write(True, 'write-add')
            after_add = read('read-after-add')
            entry['counts']['afterAdd'] = after_add
            if add_ok and after_add == before + 1:
                remove_ok = write(False, 'write-remove')
            else:
                remove_ok = False
                entry['reason'] = '加收藏后数量未按预期加一，已停止后续写入'
                if isinstance(after_add, int) and after_add != before:
                    # 写入可能已部分落地，先回滚再报。
                    write(False, 'write-rollback')
            final = read('read-restored')
            entry['counts']['restored'] = final
            entry['restored'] = restored(before, final)
            entry['status'] = 'passed' if remove_ok and entry['restored'] else 'failed'
            if not remove_ok:
                entry['reason'] = entry.get('reason') or '取消收藏接口未通过'
            elif not entry['restored']:
                entry['reason'] = '收藏数量未回到写入前的原值，需要人工核对'
        # blocked 表示还没发生写入（读不到快照或判不了状态），不该因此挡住另一项。
        if entry['status'] == 'failed' and not evidence['stopReason']:
            evidence['stopReason'] = entry.get('reason') or '收藏写入或还原阶段失败'

    if plan_for_site.get('sign') and 'sign' in wanted and not evidence['stopReason']:
        sign = plan_for_site['sign']
        entry = {'item': 'sign', 'path': sign['path'], 'status': 'not_run', 'restored': False,
                 'irreversible': True, 'attempts': [], 'phases': []}
        evidence['items'].append(entry)
        # 第一步：默认域只用真实凭据探一次登录，不发签到也不发评论。
        stages, _ = run({}, False)
        login = stages.get('account.login')
        entry['attempts'].append({'domain': '默认域', 'login': stage_evidence('login', login)})
        logged_in = bool(login and login['status'] == 'passed')
        settings = None
        domain = '默认域'
        if not logged_in:
            # 默认域登不进去（服务端错误而不是鉴权失败）时才换本站备用线路，只换这一次。
            settings = plan_for_site.get('mirror')
            if not settings:
                entry['status'] = 'failed'
                entry['reason'] = '默认域登录未通过，且没有登记可用镜像，已停手'
            else:
                domain = f"镜像域 apiDomain={settings['apiDomain']}（{plan_for_site['mirrorName']}）"
                entry['mirror'] = domain
        if entry['status'] != 'failed':
            entry['domain'] = domain
            stages, _ = run(sign_cases(sign), True, settings)
            stage = stages.get(sign['path'])
            if settings is not None:
                # 换域后的登录结果也留档，区分「镜像也进不去」和「签到接口本身不行」。
                entry['attempts'].append({'domain': domain,
                                          'login': stage_evidence('login', stages.get('account.login'))})
            entry['phases'].append(stage_evidence('write-sign', stage))
            entry['status'] = 'passed' if stage and stage['status'] == 'passed' else 'failed'
            if entry['status'] == 'passed':
                again, _ = run(sign_cases(sign), True, settings)
                repeat = again.get(sign['path'])
                entry['phases'].append(stage_evidence('verify-sign', repeat))
                entry['alreadySigned'] = bool(
                    repeat and repeat['status'] == 'failed'
                    and '已签到' in str(repeat.get('reason', '')))
                if entry['alreadySigned']:
                    entry['reason'] = ('未还原（服务端已记账，接口无回退）；'
                                       '重复签到时被拒为「今日已签到」')
                else:
                    entry['status'] = 'unverified'
                    entry['reason'] = '重复签到时未得到「今日已签到」回执，无法确认签到已生效'
            else:
                entry['reason'] = '签到接口未通过，未产生签到记录'
        if entry['status'] != 'passed' and not evidence['stopReason']:
            evidence['stopReason'] = entry.get('reason') or '签到未通过'

    evidence['items'].append(dict(COMMENT))
    failed = [i for i in evidence['items'] if i['status'] in ('failed', 'unverified', 'blocked')]
    evidence['status'] = 'failed' if any(
        i['status'] in ('failed', 'unverified') for i in failed) else (
        'partial' if failed else 'passed')
    return save_evidence(work, evidence), evidence


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['probe', 'login-probe'])
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--site', required=True)
    args = parser.parse_args()
    if args.command == 'login-probe':
        artifact, result = login_probe(args.work.resolve(), args.site)
        print(f"登录探测：{result['conclusion']}；证据在 {artifact}")
    else:
        artifact, result = probe(args.work.resolve(), args.site,
                                 requested_items(os.environ.get('VENSRS_WRITE_ITEMS', '')))
        print(f"一次性写入探针：{result['status']}（{result['key']}）；证据在 {artifact}")
