import json
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import account_patrol as accounts
import cloud_audit as audit
import picacg_login_diagnostic as diagnostic

PRIVATE = 'fixture-secret-only'


def login_record():
    return {'id': diagnostic.DIGEST, 'runtimeProfile': 'venerax', 'inputs': {'keyword': '火影'},
            'source': {'key': 'picacg', 'sourceSha256': diagnostic.DIGEST, 'version': '1.0.6', 'status': 'failed',
                       'stages': [{'id': 'stage-1', 'path': 'account.login', 'status': 'failed',
                                   'category': 'auth_required', 'reason': PRIVATE}]}}


def stage_trace(record, *observations):
    stage = record['source']['stages'][0]
    return [{'kind': 'stage.start', 'path': stage['path'], 'id': stage['id']},
            *observations, {'kind': 'stage.result', 'result': stage}]


def event(stage='account.login', **values):
    return {'kind': 'trace', 'event': 'login.diagnostic', 'stage': stage, 'httpStatus': 401,
            'present': False, 'category': 'http_denied', 'url': PRIVATE, 'headers': {'cookie': PRIVATE},
            'body': {'token': PRIVATE}, **values}


class PicacgLoginDiagnosticTests(unittest.TestCase):
    def test_scopes_to_exact_login_stage_not_search_or_relogin(self):
        record = login_record()
        start, finish = stage_trace(record)
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / 'trace.jsonl'
            def read(*lines):
                path.write_text('\n'.join(map(json.dumps, lines)), encoding='utf-8')
                return diagnostic.from_trace(record, path)

            self.assertEqual(read(event(), start, event('search.load'), event(), finish, event()),
                             {'httpStatus': 401, 'tokenPresent': False, 'errorCategory': 'http_denied'})
            unknown = {'httpStatus': None, 'tokenPresent': None, 'errorCategory': 'unknown'}
            self.assertEqual(read(start, event('account.reLogin'), event('search.load'), finish), unknown)
            self.assertEqual(read(start, event(), event(), finish), unknown)
            self.assertEqual(read(start, event(), {'kind': 'stage.start', 'path': 'search.load', 'id': 'stage-2'}, finish), unknown)
            no_response = dict(event(), httpStatus=None, present=None, category='no_response')
            self.assertEqual(read(start, no_response, finish),
                             {'httpStatus': None, 'tokenPresent': None, 'errorCategory': 'no_response'})
            record['inputs'] = {'keyword': 'different'}
            self.assertIsNone(read(start, event(), finish))

    def test_existing_sanitizer_keeps_optional_field_only_for_exact_record(self):
        record = login_record()
        historical = accounts.sanitized(record)
        self.assertNotIn('loginDiagnostic', historical)
        self.assertEqual(historical, accounts.sanitized(historical))
        record['loginDiagnostic'] = {'httpStatus': True, 'tokenPresent': PRIVATE, 'errorCategory': PRIVATE,
                                     'rawBody': PRIVATE, 'token': PRIVATE, 'cookie': PRIVATE}
        public = accounts.sanitized(record)
        self.assertNotIn(PRIVATE, json.dumps(public))
        self.assertEqual(public['loginDiagnostic'], {'httpStatus': None, 'tokenPresent': None, 'errorCategory': 'unknown'})
        self.assertEqual(public, accounts.sanitized(public))
        for altered in ({'id': 'f' * 64}, {'runtimeProfile': 'venera-next'}, {'inputs': {'keyword': 'other'}}):
            self.assertNotIn('loginDiagnostic', accounts.sanitized({**record, **altered}))
        record['source']['stages'][0]['status'] = 'skipped'
        self.assertNotIn('loginDiagnostic', accounts.sanitized(record))

    def test_observer_instrumentation_requires_unique_anchors(self):
        fragment = '        const body = Buffer.concat(chunks);\n      } catch (error) {\n        const category = controller.signal.aborted'
        patched = diagnostic.instrument(fragment)
        self.assertIn('observePicacgLogin(emit, stage, method, url, response, body)', patched)
        self.assertIn('observePicacgLogin(emit, stage, method, url, null, null)', patched)
        with self.assertRaises(ValueError):
            diagnostic.instrument(fragment + fragment)

    def test_normal_producer_emits_clean_observation_and_validator_accepts_it(self):
        # No actual subprocess, network, GitHub token or Secret is used. Execute the production producer
        # and consumer against a fake runner and a disposable config with the approved site tuple.
        item = next(i for i in audit.load(accounts.ROOT / 'monitor/catalog.json')['sources'] if i['key'] == 'picacg')
        client_profiles = audit.load(accounts.ROOT / 'monitor/clients.json')['profiles']
        site = {'key': 'picacg', 'site': 'Picacg', 'buildId': diagnostic.DIGEST,
                'secret': 'PATROL_AUTH_PICACG', 'loginReviewed': True}
        env = {'GITHUB_REF': 'refs/heads/main', 'AUDIT_RUN_URL': 'https://github.com/laincat/vensrc/actions/runs/1',
               'GITHUB_RUN_ATTEMPT': '1', site['secret']: json.dumps({'picacg': {'credentials': {'username': 'fixture', 'password': PRIVATE}}})}
        env.update(PATROL_AUTH_OTHER=PRIVATE, GH_TOKEN=PRIVATE, GITHUB_TOKEN=PRIVATE)
        fake_observer = '        const body = Buffer.concat(chunks);\n      } catch (error) {\n        const category = controller.signal.aborted'
        fake_engine = SimpleNamespace(stdout='c' * 40)
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            audit.save(root / 'monitor/catalog.json', {'schemaVersion': 1, 'sources': [item]})
            audit.save(root / 'monitor/accounts.json', {'schemaVersion': 1, 'sites': [site]})
            cli = {'commit': 'c' * 40, 'image': 'fixture-only', 'clientProfiles': client_profiles}
            audit.save(root / 'cli.json', cli)
            (root / 'latest-cli/src').mkdir(parents=True)
            (root / 'latest-cli/src/engine.js').write_text('fixture', encoding='utf-8')
            (root / 'latest-cli/src/observer.js').write_text(fake_observer, encoding='utf-8')
            profiles = []
            def docker(command, **kwargs):
                assert command[:2] == ['docker', 'run']
                profile = next(x.split('=', 1)[1] for x in command if x.startswith('VENERA_CLIENT_PROFILE='))
                profiles.append(profile)
                mount = next(x for x in command if x.endswith(',target=/private'))
                private = Path(mount.split('source=', 1)[1].split(',target=', 1)[0])
                hook_mounted = any('target=/opt/patrol/src/observer.js,readonly' in x for x in command)
                runner_env = kwargs['env']
                self.assertFalse(set(runner_env) & {site['secret'], 'PATROL_AUTH_OTHER', 'GH_TOKEN', 'GITHUB_TOKEN'})
                self.assertEqual(hook_mounted, 'PATROL_AUTH' in runner_env)
                record = login_record()
                if hook_mounted:
                    self.assertEqual(runner_env['PATROL_AUTH'], env[site['secret']])
                    self.assertIn('observePicacgLogin', (private / 'account-observer.js').read_text(encoding='utf-8'))
                else:
                    record['source']['stages'][0].update(status='skipped', category='credentials_missing')
                report = private / 'reports/run/report.json'
                audit.save(report, {'schemaVersion': 1, 'sources': [record['source']]})
                report.with_name('0-picacg.trace.jsonl').write_text('\n'.join(map(json.dumps, stage_trace(record, event()))), encoding='utf-8')
                return SimpleNamespace(returncode=1)
            real_hash = audit.sha
            def fixture_hash(data):
                return diagnostic.DIGEST if data == b'fake-source' else real_hash(data)

            with patch.object(accounts, 'ROOT', root), patch.dict(os.environ, env, clear=True), \
                 patch.object(audit, 'request', return_value=b'fake-source'), patch.object(audit, 'run', return_value=fake_engine), \
                 patch.object(audit, 'validate_client_record'), patch.object(accounts.evidence, 'instrument', return_value='instrumented'), \
                 patch.object(audit, 'sha', side_effect=fixture_hash), patch.object(subprocess, 'run', side_effect=docker), \
                 patch.object(os, 'getuid', return_value=1000, create=True), patch.object(os, 'getgid', return_value=1000, create=True):
                accounts.patrol(root)
                output = root / 'account-artifact/data/account-results.json'
                records = audit.load(output)['sites'][0]['records']
                self.assertEqual(profiles, ['venerax'])
                diagnostic_receipt = {'httpStatus': 401, 'tokenPresent': False, 'errorCategory': 'http_denied'}
                self.assertEqual(records[0]['loginDiagnostic'], diagnostic_receipt)
                self.assertNotIn(PRIVATE, output.read_text(encoding='utf-8'))
                accounts.publish(output)
                self.assertEqual(audit.load(root / 'data/account-results.json')['sites'][0]['records'], records)

                audit.save(root / 'cli.json', {**cli, 'commit': accounts.DIAGNOSTIC_CLI})
                accounts.patrol(root, 'anonymous')
                with patch.dict(os.environ, GITHUB_RUN_ATTEMPT='2'), self.assertRaises(AssertionError):
                    accounts.patrol(root, 'authenticated')
                accounts.patrol(root, 'authenticated')
                self.assertEqual(profiles, ['venerax'] * 3)
                scoped, = audit.load(output)['sites']
                self.assertEqual(scoped['records'][0]['loginDiagnostic'], diagnostic_receipt)
                self.assertNotIn('loginDiagnostic', scoped['anonymousRecords'][0])
                self.assertNotIn(PRIVATE, output.read_text(encoding='utf-8'))
