"""自托管源的验收：契约级验证、强制扩展订阅、描述标注、不参与自动摘除。

自托管源的真实形态是「用户填自己的实例地址 + API Key」，清单里的默认地址只是示例，
所以演示实例搜不搜得到东西不能当健康结论；这一类单独划开，不与公开站点混判。
"""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cloud_audit as audit
import freeze_patrol as freeze
import release_index as release
import release_index_test
import stage_account_delta
import subscription_lanes as lanes

HEAT = {'hot': {'site': 'hot.example', 'qualified': True}, 'needlogin': {'site': 'login.example', 'qualified': False}}


def build(key, repository, mark, version='1.0.0', **fields):
    digest = mark * 64
    return {
        'id': digest, 'sha256': digest, 'key': key, 'name': key,
        'repository': repository, 'version': version, 'fileName': key + '.js',
        'runtimeProfile': 'venerax', 'verifyProfiles': [],
        'url': f'https://raw.githubusercontent.com/{repository}/' + 'b' * 40 + f'/sources/{key}.js',
        'minAppVersion': '1.0.0', 'sample': {'comicId': '1', 'epId': '2'},
        **fields,
    }


def contract_stages(declared=('api', 'apiKey')):
    """演示实例不可达时的证据：只有加载、设置项声明和配置应用通过。"""
    return [
        {'path': 'source.load', 'status': 'passed'},
        {'path': 'configuration.apply', 'status': 'passed'},
        {'path': 'settings', 'status': 'passed', 'output': {'type': 'object', 'keys': list(declared)}},
        {'path': 'search.load', 'status': 'failed', 'category': 'http_error',
         'reason': 'Invalid status code: 400'},
    ]


def core_stages():
    return [{'path': path, 'status': 'passed'} for path in (
        'source.load', 'search.load', 'comic.loadInfo', 'comic.loadEp', 'image.download', 'image.decode')]


class SelfHostedTests(unittest.TestCase):
    def round(self, root, items, stages, *, heat=None, status='passed'):
        """以 release_index_test 的固定环境为基础，跑一轮 publish 并留下可校验的产物。"""
        release_index_test.fixture(root)
        catalog = audit.load(root / 'monitor/catalog.json')
        catalog['sources'] = items
        audit.save(root / 'monitor/catalog.json', catalog)
        base = audit.load(root / 'data/client-results.json')['records'][0]
        runtime = [stage for stage in base['source']['stages'] if stage['path'] == 'runtime.load']
        records = []
        for item in items:
            records.append({
                **json.loads(json.dumps(base)), 'id': item['id'], 'inputs': item['sample'],
                'source': {'key': item['key'], 'name': item['name'], 'version': item['version'],
                           'sourceSha256': item['sha256'], 'status': stages[item['key']][0],
                           'stages': [*json.loads(json.dumps(runtime)),
                                      *stages[item['key']][1]]}})
        audit.save(root / 'data/client-results.json',
                   {**audit.load(root / 'data/client-results.json'), 'records': records})
        state = audit.load(root / 'data/audit-status.json')
        state.update(builds=len(items), catalogSha256=audit.sha(
            (root / 'monitor/catalog.json').read_bytes()))
        audit.save(root / 'data/audit-status.json', state)
        payload = {'schemaVersion': 1, 'catalogSha256': state['catalogSha256'],
                   'checkedAt': state['checkedAt'],
                   'cli': {**state['cli'], 'version': 'fixture', 'packageLockSha256': 'd' * 64},
                   'records': records,
                   'officialExclusions': audit.load(root / 'data/official-exclusions.json')}
        with patch.object(audit, 'ROOT', root):
            audit.publish(payload, root, heat=HEAT if heat is None else heat)
        return payload

    def channels(self, root):
        def rows(name):
            path = root / f'subscriptions/{name}'
            return [row['key'] for row in audit.load(path)] if path.is_file() else []
        return {name: rows(name) for name in lanes.ASSETS}

    def release_ready(self, root):
        """把 fixture 里与清单哈希/运行身份绑定的账号与访问证据对齐本轮产物，便于跑发布闸门。"""
        catalog_sha = audit.sha((root / 'monitor/catalog.json').read_bytes())
        for name in ('account-results.json', 'access-results.json'):
            value = audit.load(root / f'data/{name}')
            value.update(catalogSha256=catalog_sha,
                         **({'runUrl': '', 'patrolRunUrl': ''} if name == 'account-results.json'
                            else {'patrolRunUrl': ''}))
            audit.save(root / f'data/{name}', value)

    def test_self_hosted_never_enters_main_subscription(self):
        hosted = build('selfhosted_demo', 'community/source', 'e', '1.3.1', selfHosted=True)
        # 热度达标也不能进主订阅：自托管强制扩展，热度对私有实例没有意义。
        self.assertEqual(lanes.lane('selfhosted_demo', False, False,
                                    {'selfhosted_demo': {'site': 'lrr.example', 'qualified': True}},
                                    set(), self_hosted=True)[0], 'extended.json')
        self.assertEqual(lanes.lane('selfhosted_demo', False, True, HEAT, set(),
                                    self_hosted=True)[0], 'extended.json')
        # 演示实例能读通也不改成通过：整次状态不是契约级结论的一部分。
        reachable = {'status': 'failed', 'stages': [*contract_stages(), *core_stages()]}
        self.assertTrue(audit.core(reachable))
        self.assertEqual(audit.published_status(hosted, reachable), audit.SELF_HOSTED_UNVERIFIED)
        self.assertEqual(audit.published_status({**hosted, 'selfHosted': False}, reachable), 'failed')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.round(root, [hosted], {'selfhosted_demo': ('failed', contract_stages())})
            channels = self.channels(root)
            self.assertEqual(channels['index.json'], [])
            self.assertEqual(channels['extended.json'], ['selfhosted_demo'])
            lock, = audit.load(root / 'data/sources.lock.json')
            self.assertEqual((lock['channel'], lock['status']), ('extended', audit.SELF_HOSTED_UNVERIFIED))
            self.assertTrue(lock['selfHosted'])
            # 契约级通过即可进扩展，并且能过发布闸门。
            state = audit.load(root / 'data/audit-status.json')
            self.assertEqual(state['selfHostedUnverified'], 1)
            self.release_ready(root)
            with patch.object(audit, 'refresh_official_policy', return_value=audit.load(
                    root / 'data/official-exclusions.json')):
                release.validate(root)
                # 把自托管构建擑到主订阅，发布闸门必须拒收。
                locks = audit.load(root / 'data/sources.lock.json')
                locks[0]['channel'] = 'main'
                audit.save(root / 'data/sources.lock.json', locks)
                entry, = audit.load(root / 'subscriptions/extended.json')
                audit.save(root / 'subscriptions/index.json', [entry])
                audit.save(root / 'subscriptions/extended.json', [])
                audit.save(root / 'data/audit-status.json',
                           {**state, 'main': 1, 'extended': 0})
                with self.assertRaisesRegex(AssertionError, '自托管源只能进扩展订阅'):
                    release.validate(root)

    def test_self_hosted_mod_takes_mods_lane_on_contract_evidence(self):
        mod = build('lanraragi', audit.SELF_MAINTAINED, 'f', '1.3.2', selfHosted=True)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.round(root, [mod], {'lanraragi': ('failed', contract_stages())})
            # 本仓维护的自托管源仍归 mods，不会因为自托管被挤回 extended。
            self.assertEqual(self.channels(root), {'index.json': [], 'extended.json': [],
                                                   'mods.json': ['lanraragi']})
            lock, = audit.load(root / 'data/sources.lock.json')
            self.assertEqual((lock['channel'], lock['status'], lock['selfHosted']),
                             ('mods', audit.SELF_HOSTED_UNVERIFIED, True))
            # 版本必须高于官方基线（lanraragi 1.1.0），否则发布闸门会整条排除。
            policy = audit.load(root / 'data/official-exclusions.json')
            self.assertTrue(audit.excluded_official({**mod, 'version': '1.0.0'}, policy, {'lanraragi'}))
            self.assertFalse(audit.excluded_official(mod, policy, {'lanraragi'}))
            # 冻结侧：MOD 分支同样认契约级，不要求演示实例跑通。
            records = {mod['id']: {'source': {'status': 'failed', 'stages': contract_stages()}}}
            self.assertEqual(freeze.choose('lanraragi', [mod], {'buildId': mod['id']}, records,
                                           {'lanraragi'}, {'versions': {}}, {'lanraragi'}), mod)
            self.release_ready(root)
            with patch.object(audit, 'refresh_official_policy', return_value=policy):
                release.validate(root)

    def test_unreachable_demo_instance_does_not_remove_the_build(self):
        hosted = build('selfhosted_demo', 'community/source', 'e', '1.3.1', selfHosted=True)
        records = {hosted['id']: {'source': {'status': 'failed', 'stages': contract_stages()}}}
        self.assertEqual(freeze.choose('selfhosted_demo', [hosted], {'buildId': hosted['id']},
                                       records, set(), {}, set()), hosted)
        broken = {hosted['id']: {'source': {'status': 'failed', 'stages': [
            {'path': 'source.load', 'status': 'failed', 'category': 'config_parse'}]}}}
        self.assertIsNone(freeze.choose('selfhosted_demo', [hosted], {'buildId': hosted['id']},
                                        broken, set(), {}, set()))
        prior = {'name': 'Lanraragi', 'key': 'selfhosted_demo', 'version': '1.2.1',
                 'fileName': 'selfhosted_demo.js', 'url': hosted['url'], 'minAppVersion': '1.4.0',
                 'description': '引用源：community/source；' + audit.SELF_HOSTED_NOTE}
        previous = {'index.json': b'[]', 'extended.json': freeze.encoded([prior]), 'mods.json': b'[]'}
        decision = {'hourlyBuildId': None, 'hourlyChannel': None}
        kept = freeze.self_hosted_fallback('selfhosted_demo', [hosted],
                                           {'selfhosted_demo': prior}, decision)
        self.assertEqual(kept[0], 'extended.json')
        self.assertEqual(decision['status'], audit.SELF_HOSTED_UNVERIFIED)
        # 本轮没选到构建，但已批准的构建留在订阅里，不产生“移除”。
        files, changes = freeze.assemble(previous, {'selfhosted_demo': kept},
                                         {'selfhosted_demo': decision})
        self.assertEqual(changes, [])
        self.assertEqual(json.loads(files['extended.json']), [prior])
        # 没有已批准版本时才允许空发布，不能凭空留下一个构建。
        self.assertIsNone(freeze.self_hosted_fallback('selfhosted_demo', [hosted], {}, {}))

    def test_published_entries_carry_self_hosted_only_when_true(self):
        """客户端靠这个字段决定「自托管、别自动装」：为真才写，普通条目一个键都不多。"""
        hosted = build('selfhosted_demo', 'community/source', 'e', '1.3.1', selfHosted=True)
        plain = build('opendemo', 'community/source', 'a', '1.2.0')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.round(root, [plain, hosted], {
                'opendemo': ('passed', core_stages()),
                'selfhosted_demo': ('failed', contract_stages()),
            })
            channels = [name for name in lanes.ASSETS
                        if (root / f'subscriptions/{name}').is_file()]
            entries = {row['key']: row for name in channels
                       for row in audit.load(root / f'subscriptions/{name}')}
            self.assertIs(entries['selfhosted_demo'].get('selfHosted'), True)
            # 缺失即 false：普通条目不能写个 false 顶上去。
            self.assertNotIn('selfHosted', entries['opendemo'])
            self.assertEqual(set(entries['opendemo']),
                             {*audit.SUBSCRIPTION_FIELDS, 'description'})
            self.assertEqual(set(entries['selfhosted_demo']),
                             {*audit.SUBSCRIPTION_FIELDS, 'description', 'selfHosted'})
            # 冻结端按同一份契约出条目，与巡检候选逐键一致。
            self.assertEqual(set(freeze.public_row(hosted)) | {'description'},
                             set(entries['selfhosted_demo']))
            self.assertEqual(set(freeze.public_row(plain)) | {'description'},
                             set(entries['opendemo']))
            # 整条发布闸门也得放行：白名单漏字段会在这里报「公开订阅含白名单以外字段」。
            self.release_ready(root)
            policy = audit.load(root / 'data/official-exclusions.json')
            with patch.object(audit, 'refresh_official_policy', return_value=policy):
                release.validate(root)

    def test_subscription_contract_fields_are_shared_by_every_producer(self):
        """巡检、冻结、账号增量与发布白名单读同一份契约：谁再手写一份字段表，这里就红。"""
        self.assertEqual(freeze.PUBLIC, audit.SUBSCRIPTION_FIELDS)
        self.assertEqual(freeze.PUBLIC_OPTIONAL, audit.SUBSCRIPTION_OPTIONAL_FIELDS)
        self.assertEqual(stage_account_delta.SUBSCRIPTION_FIELDS, audit.SUBSCRIPTION_FIELDS)
        self.assertEqual(stage_account_delta.SUBSCRIPTION_OPTIONAL_FIELDS,
                         audit.SUBSCRIPTION_OPTIONAL_FIELDS)
        hosted = build('selfhosted_demo', 'community/source', 'e', '1.3.1', selfHosted=True)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.round(root, [hosted], {'selfhosted_demo': ('failed', contract_stages())})
            self.release_ready(root)
            policy = audit.load(root / 'data/official-exclusions.json')
            extended = audit.load(root / 'subscriptions/extended.json')
            # 白名单多收一个字段、或把可选标记写成 false，都是契约被改坏了。
            cases = (
                (lambda row: row.update(unexpected=True), '公开订阅含白名单以外字段'),
                (lambda row: row.update(selfHosted=False), 'selfHosted 只能写成 true'),
            )
            for mutate, message in cases:
                broken = json.loads(json.dumps(extended))
                mutate(broken[0])
                audit.save(root / 'subscriptions/extended.json', broken)
                with self.subTest(message=message), patch.object(
                        audit, 'refresh_official_policy', return_value=policy):
                    with self.assertRaisesRegex(AssertionError, message):
                        release.validate(root)
                audit.save(root / 'subscriptions/extended.json', extended)

    def test_self_hosted_description_carries_the_placeholder_note(self):
        hosted = build('selfhosted_demo', 'community/source', 'e', '1.3.1', selfHosted=True)
        description = audit.item_annotation(hosted, '引用源：community/source')
        self.assertTrue(description.endswith(audit.SELF_HOSTED_NOTE))
        self.assertIn('需自行填写实例地址（与 API Key）', description)
        self.assertIn('不可达不代表源失效', description)
        # 幂等，并且和「需登录」可以共存，需登录标记仍在末尾，订阅表据此加标注。
        self.assertEqual(audit.item_annotation(hosted, description), description)
        both = audit.item_annotation({**hosted, 'loginRequired': True}, '引用源：community/source')
        self.assertTrue(both.endswith('；需登录'))
        self.assertIn(audit.SELF_HOSTED_NOTE, both)
        # 说明本身以句号结尾（MOD 的源备注就是这样）时不再拼出「。；」，需登录标记仍留在末尾。
        sentence = audit.item_annotation(hosted, '引用源：laincat/vensrc。')
        self.assertNotIn('。；', sentence)
        self.assertTrue(sentence.endswith(audit.SELF_HOSTED_NOTE))
        self.assertTrue(audit.item_annotation({**hosted, 'loginRequired': True},
                                              '引用源：laincat/vensrc。').endswith('需登录'))
        self.assertNotIn('自托管', audit.item_annotation(
            {**hosted, 'selfHosted': False}, '引用源：community/source'))
        # 清单里的 lanraragi 构建都标成自托管，且不是靠登录标注混过去。
        catalog = audit.load(Path(__file__).resolve().parents[1] / 'monitor/catalog.json')
        hosted_entries = [item for item in catalog['sources'] if item['key'] == 'lanraragi']
        self.assertEqual({item['version'] for item in hosted_entries}, {'1.2.1', '1.3.1', '1.3.2'})
        self.assertTrue(all(item['selfHosted'] is True for item in hosted_entries))
        self.assertFalse(any(item.get('loginRequired') for item in hosted_entries))
        # 静态契约：声明了 api／apiKey，且基址归一化、URL 拼接、请求头、分页都在。
        code = ('class S extends ComicSource {\n'
                '    settings = { api: { title: "API", type: "input" },'
                ' apiKey: { title: "APIKEY", type: "input" } }\n'
                '    get baseUrl() { return (this.loadSetting("api") || "").replace(/\\/$/, "") }\n'
                '    get headers() { return {} }\n'
                '    async load() { const url = `${this.baseUrl}/api/search?start=0`'
                '; await Network.get(url, this.headers) }\n'
                '}\n')
        self.assertTrue(audit.self_hosted_declaration(code))
        self.assertEqual(audit.selfhosted_conventions(code), [])
        self.assertEqual(audit.selfhosted_conventions('class S {}'),
                         ['基址归一化', 'URL 拼接', '请求头', '分页'])
        self.assertFalse(audit.self_hosted_declaration('class S { sample = 1 }'))

    def test_three_source_classes_are_layered_without_interference(self):
        hot = build('hot', 'community/source', 'c')
        login = build('needlogin', 'community/source', 'd', loginRequired=True)
        hosted = build('selfhosted_demo', 'community/source', 'e', '1.3.1', selfHosted=True)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.round(root, [hot, login, hosted], {
                'hot': ('passed', core_stages()),
                'needlogin': ('passed', core_stages()),
                'selfhosted_demo': ('failed', contract_stages()),
            })
            self.assertEqual(self.channels(root),
                             {'index.json': ['hot'], 'extended.json': ['needlogin', 'selfhosted_demo'],
                              'mods.json': []})
            entries = {row['key']: row for name in ('index.json', 'extended.json')
                       for row in audit.load(root / f'subscriptions/{name}')}
            self.assertTrue(entries['needlogin']['description'].endswith('；需登录'))
            self.assertNotIn('自托管', entries['needlogin']['description'])
            self.assertTrue(entries['selfhosted_demo']['description'].endswith(audit.SELF_HOSTED_NOTE))
            self.assertNotIn('需登录', entries['selfhosted_demo']['description'])
            self.assertFalse(entries['hot']['description'].endswith(audit.SELF_HOSTED_NOTE))
            locks = {row['key']: row for row in audit.load(root / 'data/sources.lock.json')}
            self.assertEqual({key: (row['channel'], row['status']) for key, row in locks.items()}, {
                'hot': ('main', 'passed'), 'needlogin': ('extended', 'passed'),
                'selfhosted_demo': ('extended', audit.SELF_HOSTED_UNVERIFIED)})
            self.assertTrue(locks['hot']['heatQualified'])
            self.assertFalse(locks['selfhosted_demo']['heatQualified'])
            # 自托管源只进了扩展，报告单列一行，不影响另外两类。
            report = (root / 'reports/RESULTS.md').read_text(encoding='utf-8')
            self.assertIn('## 自托管源（契约级验证）', report)
            self.assertIn(audit.SELF_HOSTED_UNVERIFIED, report)
            self.assertIn('主索引 **1** 项，扩展索引 **2** 项', report)


if __name__ == '__main__':
    unittest.main()
