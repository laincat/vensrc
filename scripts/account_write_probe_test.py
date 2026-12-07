"""一次性写入探针的回归测试：开关关闭时行为不变，写路径只能是白名单里的三类。"""

import json
from pathlib import Path
import unittest

import account_write_probe as probe
import account_patrol as accounts
import cloud_audit as audit

ROOT = Path(__file__).resolve().parents[1]
OPEN = {'VENSRS_ONESHOT_WRITE': '1', 'VENSRS_WRITE_SITE': 'jm',
        'GITHUB_EVENT_NAME': 'workflow_dispatch', 'GITHUB_REF': 'refs/heads/main'}


class SwitchTests(unittest.TestCase):
    def test_every_gate_must_be_explicitly_open(self):
        self.assertEqual(probe.authorized(OPEN, 'jm'), (True, ''))
        for missing in ('VENSRS_ONESHOT_WRITE', 'VENSRS_WRITE_SITE', 'GITHUB_EVENT_NAME', 'GITHUB_REF'):
            closed = {k: v for k, v in OPEN.items() if k != missing}
            with self.subTest(missing=missing):
                self.assertFalse(probe.authorized(closed, 'jm')[0])
        for key, value in (('VENSRS_ONESHOT_WRITE', '0'), ('VENSRS_WRITE_SITE', 'picacg'),
                           ('GITHUB_EVENT_NAME', 'schedule'), ('GITHUB_REF', 'refs/heads/topic')):
            closed = dict(OPEN, **{key: value})
            with self.subTest(key=key, value=value):
                self.assertFalse(probe.authorized(closed, 'jm')[0])

    def test_items_can_be_narrowed_to_one_kind(self):
        self.assertIsNone(probe.requested_items(''))
        self.assertIsNone(probe.requested_items('all'))
        self.assertEqual(probe.requested_items('sign'), {'sign'})
        self.assertEqual(probe.requested_items('favorites,sign'), {'favorites', 'sign'})
        for bad in ('comment', 'favorites,comment', ','):
            with self.subTest(bad=bad), self.assertRaises(AssertionError):
                probe.requested_items(bad)

    def test_jm_has_a_registered_mirror_for_the_broken_default_domain(self):
        plan = probe.PLANS['jm']
        self.assertEqual(plan['mirror'], {'apiDomain': '3'})
        self.assertEqual(plan['mirrorName'], 'www.cdngwc.net')

    def test_unknown_site_is_refused_even_with_every_switch_open(self):
        self.assertFalse(probe.authorized(dict(OPEN, VENSRS_WRITE_SITE='picacg'), 'picacg')[0])
        self.assertFalse(probe.authorized(OPEN, 'ManHuaGui')[0])

    def test_dispatch_defaults_to_none(self):
        workflow = (ROOT / '.github/workflows/account-write-probe.yml').read_text(encoding='utf-8')
        self.assertIn('default: none', workflow)
        self.assertIn("inputs.site != 'none'", workflow)
        self.assertIn("inputs.confirm == 'CONFIRM'", workflow)


class ConfigurationTests(unittest.TestCase):
    item = {'key': 'jm', 'sample': {'comicId': '1485211'}, 'settings': {'dailyCheckInTask': False}}
    site = {'key': 'jm'}

    def test_read_only_configuration_is_the_default(self):
        config = probe.config_for(self.item, self.site, '', False, None)
        source = config['sources']['jm']
        self.assertIs(source['allowMutations'], False)
        self.assertNotIn('cases', source)
        self.assertEqual(source['inputs'], self.item['sample'])

    def test_only_the_three_allowed_paths_may_be_written(self):
        for path in ('favorites.addOrDelFavorite', 'settings.dailyCheckIn.callback'):
            self.assertEqual(probe.assert_allowed({path: {'args': []}}).keys(), {path})
        for path in ('comic.sendComment', 'comic.sendChapterComment', 'account.logout', 'comic.likeComic',
                     'comic.likeComment', 'favorites.addFolder', 'favorites.deleteFolder',
                     'account.login', 'settings.password'):
            with self.subTest(path=path), self.assertRaises(AssertionError):
                probe.assert_allowed({path: {'args': []}})

    def test_sign_is_called_through_the_mutation_path_only_when_enabled(self):
        cases = probe.sign_cases(probe.PLANS['jm']['sign'])
        self.assertEqual(list(cases), ['settings.dailyCheckIn.callback'])
        config = probe.config_for(self.item, self.site, '', True, cases)
        self.assertIs(config['sources']['jm']['allowMutations'], True)
        self.assertEqual(config['sources']['jm']['cases'], cases)

    def test_plans_stay_inside_the_write_allowlist(self):
        for key, plan in probe.PLANS.items():
            for name, entry in plan.items():
                if name in probe.PLAN_META:
                    continue
                with self.subTest(site=key, item=name):
                    self.assertIn(entry['path'], probe.WRITE_PATHS)
                    self.assertIn(name, ('favorites', 'sign'))
            self.assertEqual(set(plan) - probe.PLAN_META, set(plan) & {'favorites', 'sign'})

    def test_every_case_path_a_plan_can_emit_is_declared(self):
        for key, plan in probe.PLANS.items():
            favorites = plan.get('favorites')
            if not favorites:
                continue
            work, folder = plan.get('work', '1'), favorites['folder']
            reader = (probe.favorite_membership_cases if probe.favorite_mode(favorites) == 'membership'
                      else probe.favorite_read_cases)
            for cases in (reader(favorites, work),
                          probe.favorite_write_cases(favorites, work, True),
                          probe.favorite_write_cases(favorites, work, False)):
                with self.subTest(site=key, cases=cases):
                    probe.assert_allowed(cases)

    def test_jm_counts_the_favorites_list_because_it_has_no_membership_query(self):
        plan = probe.PLANS['jm']['favorites']
        work = probe.PLANS['jm']['work']
        self.assertEqual(probe.favorite_mode(plan), 'count')
        self.assertEqual(probe.favorite_read_cases(plan, work),
                         {'favorites.loadComics': {'args': [1, '0']}})
        self.assertEqual(probe.favorite_write_cases(plan, work, True),
                         {'favorites.addOrDelFavorite': {'args': [work, '0', True]}})
        self.assertEqual(probe.favorite_write_cases(plan, work, False),
                         {'favorites.addOrDelFavorite': {'args': [work, '0', False]}})
        self.assertEqual(probe.favorite_mode(probe.PLANS['copy_manga_multi_accounts']['favorites']),
                         'membership')

    def test_favorites_plan_reads_membership_of_the_work_it_writes(self):
        plan = probe.PLANS['copy_manga_multi_accounts']['favorites']
        work = probe.PLANS['copy_manga_multi_accounts']['work']
        read = probe.favorite_membership_cases(plan, work)
        add = probe.favorite_write_cases(plan, work, True)
        remove = probe.favorite_write_cases(plan, work, False)
        self.assertEqual(read, {'favorites.loadFolders': {'args': [work]}})
        self.assertEqual(add, {'favorites.addOrDelFavorite': {'args': [work, '0', True]}})
        self.assertEqual(remove, {'favorites.addOrDelFavorite': {'args': [work, '0', False]}})


class ProbeSourceTests(unittest.TestCase):
    def test_probe_keeps_the_items_argument(self):
        # 曾经把目录映射也命名为 items，覆盖了参数，导致两项都被静默跳过。
        source = probe.probe.__code__.co_consts and __import__('inspect').getsource(probe.probe)
        self.assertNotRegex(source, r'\bitems\s*=\s*\{i\[')
        self.assertIn('wanted = set(items) if items else', source)


class LoginProbeTests(unittest.TestCase):
    def test_status_is_reduced_to_public_categories(self):
        self.assertEqual(probe.login_status(500, False), 'server_error')
        self.assertEqual(probe.login_status(401, False), 'auth_rejected')
        self.assertEqual(probe.login_status(403, False), 'auth_rejected')
        self.assertEqual(probe.login_status(200, True), 'credential_ok')
        self.assertEqual(probe.login_status(200, False), 'response_without_uid')
        self.assertEqual(probe.login_status(None, False), 'network_error')

    def test_conclusion_separates_credentials_from_a_broken_domain(self):
        server = {'category': 'server_error'}
        mirror_ok = {'category': 'credential_ok'}
        rejected = {'category': 'auth_rejected'}
        self.assertIn('凭据可用', probe.login_conclusion(server, mirror_ok))
        self.assertIn('凭据可疑', probe.login_conclusion(server, rejected))
        self.assertIn('无法判定', probe.login_conclusion(server, {'category': 'network_error'}))
        self.assertEqual(probe.login_conclusion(mirror_ok, mirror_ok), '凭据可用：默认域正常登录')

    def test_response_uid_detection_keeps_no_value(self):
        self.assertTrue(probe.response_has_uid(b'{"uid": 123456}'))
        self.assertFalse(probe.response_has_uid(b'{"errorMsg":"x"}'))
        self.assertFalse(probe.response_has_uid(b'<html></html>'))

    def test_jm_login_probe_uses_the_registered_default_and_mirror(self):
        plan = probe.PLANS['jm']
        self.assertEqual(plan['defaultDomain'], 'www.cdnhjk.net')
        self.assertEqual(plan['mirrorName'], 'www.cdngwc.net')
        workflow = (ROOT / '.github/workflows/account-write-probe.yml').read_text(encoding='utf-8')
        self.assertIn('login-probe', workflow)
        self.assertIn('vensrc-login-evidence', workflow)


class EvidenceTests(unittest.TestCase):
    def test_comment_is_never_scheduled(self):
        self.assertEqual(probe.COMMENT['status'], 'blocked')
        self.assertEqual(probe.COMMENT['result'], '接口存在、无删除能力、未实测')
        self.assertFalse(any('comment' in plan for plan in probe.PLANS.values()))
        self.assertIsNone(probe.COMMENT['restored'])
        self.assertNotIn('comic.sendComment', probe.WRITE_PATHS)

    def test_membership_is_binary(self):
        self.assertIs(probe.favorite_present(0), False)
        self.assertIs(probe.favorite_present(1), True)
        self.assertIsNone(probe.favorite_present(2))
        self.assertIsNone(probe.favorite_present(None))

    def test_stage_evidence_drops_reasons_and_private_values(self):
        private = 'fixture-private-value'
        row = probe.stage_evidence('write-sign', {
            'path': 'settings.dailyCheckIn.callback', 'status': 'failed',
            'category': 'contract_violation', 'durationMs': 12, 'reason': private,
            'output': {'value': private}, 'input': {'value': private},
        })
        self.assertEqual(row, {'phase': 'write-sign', 'path': 'settings.dailyCheckIn.callback',
                               'status': 'failed', 'category': 'contract_violation', 'durationMs': 12})
        self.assertNotIn(private, json.dumps(row))

    def test_missing_stage_is_reported_as_not_run(self):
        self.assertEqual(probe.stage_evidence('read-before', None),
                         {'phase': 'read-before', 'path': None, 'status': 'not_run'})

    def test_count_and_restore_verification(self):
        self.assertEqual(probe.favorite_count({'output': {'type': 'object', 'counts': {'favorited': 1}}}), 1)
        self.assertEqual(probe.favorite_count({'output': {'type': 'object', 'counts': {'comics': 7}}}), 7)
        self.assertEqual(probe.favorite_count({'output': {'type': 'array', 'length': 3}}), 3)
        self.assertIsNone(probe.favorite_count({'output': {'type': 'object', 'keys': []}}))
        self.assertIsNone(probe.favorite_count(None))
        self.assertTrue(probe.restored(7, 7))
        self.assertFalse(probe.restored(7, 8))
        self.assertFalse(probe.restored(None, 7))

    def test_markdown_has_no_account_identifiers(self):
        evidence = {
            'checkedAt': '2026-12-07T00:00:00+00:00', 'site': '禁漫天堂', 'key': 'jm',
            'buildId': 'a' * 64, 'cliCommit': 'b' * 40, 'runUrl': 'https://example/run',
            'status': 'passed', 'stopReason': None,
            'items': [
                {'item': 'favorites', 'path': 'favorites.addOrDelFavorite', 'status': 'passed',
                 'restored': True,
                 'counts': {'before': 0, 'afterWrite': 1, 'restored': 0},
                 'phases': [{'phase': 'write-add', 'status': 'passed'}]},
                dict(probe.COMMENT),
            ],
        }
        markdown = probe.render_markdown(evidence)
        self.assertIn('favorites.addOrDelFavorite', markdown)
        self.assertIn('0 → 1 → 0', markdown)
        self.assertIn('comic.sendComment', markdown)


class PatrolUnchangedTests(unittest.TestCase):
    def test_account_patrol_still_disables_mutations(self):
        source = (ROOT / 'scripts/account_patrol.py').read_text(encoding='utf-8')
        self.assertIn("'allowMutations': False", source)
        self.assertNotIn('allowMutations\': True', source)
        self.assertIn('mutation_disabled', (ROOT / 'scripts/account_evidence.py').read_text(encoding='utf-8'))

    def test_probe_is_not_wired_into_the_patrol_workflow(self):
        workflow = (ROOT / '.github/workflows/patrol.yml').read_text(encoding='utf-8')
        self.assertNotIn('account_write_probe', workflow)
        self.assertNotIn('VENSRS_ONESHOT_WRITE', workflow)

    def test_whitelisted_build_is_still_the_reviewed_one(self):
        catalog = audit.validate_catalog(audit.load(ROOT / 'monitor/catalog.json'))
        plan = accounts.validate_plan(audit.load(ROOT / 'monitor/accounts.json'), catalog)
        site = next(s for s in plan['sites'] if s['key'] == 'jm')
        item = next(i for i in catalog['sources'] if i['id'] == site['buildId'])
        self.assertTrue(site['loginReviewed'])
        self.assertEqual(item['runtimeProfile'], 'venerax')
        self.assertFalse(item.get('allowMutations'))


if __name__ == '__main__':
    unittest.main()
