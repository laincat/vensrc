import copy
import os
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import account_patrol as accounts
import cloud_audit as audit
import picacg_evidence as evidence
import release_index as release
from release_index_test import fixture


class PicacgEvidenceTests(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.root = Path(private.name)
        data = fixture(self.root)
        self.catalog = audit.load(self.root / 'monitor/catalog.json')
        base = self.catalog['sources'][0]
        self.item = {**base, 'id': evidence.DIGEST, 'sha256': evidence.DIGEST, 'url': evidence.URL,
                     'key': 'picacg', 'fileName': 'picacg.js', 'version': '1.0.6', 'sample': {'keyword': '火影'},
                     'repository': audit.OFFICIAL_REPOSITORY}
        self.catalog['sources'].append(self.item)
        audit.save(self.root / 'monitor/catalog.json', self.catalog)
        site = {'site': '哔咔漫画', 'key': 'picacg', 'secret': 'PATROL_AUTH_PICACG',
                'loginReviewed': True, 'buildId': evidence.DIGEST}
        audit.save(self.root / 'monitor/accounts.json', {'schemaVersion': 1, 'sites': [site]})
        state = data['audit-status.json']
        state['runUrl'] = 'https://github.com/laincat/vensrc/actions/runs/1'
        self.now = datetime.fromisoformat(state['checkedAt'])
        self.enterContext(patch.object(evidence, 'utc_now', return_value=self.now))
        cli = {**state['cli'], 'repository': 'Gandum2077/venera-patrol-cli', 'version': '1', 'packageLockSha256': 'f' * 64,
               'nodeVersion': 'v22', 'patches': [], 'image': 'review', 'imageId': 'anonymous'}
        records = data['client-results.json']['records']
        auth_records = []
        for r in copy.deepcopy(records):
            r.update(id=evidence.DIGEST, inputs=self.item['sample'])
            source = r['source']
            source.update(key='picacg', version='1.0.6', sourceSha256=evidence.DIGEST)
            source['stages'].insert(2, {'path': 'account.login', 'status': 'passed'})
            auth_records.append(accounts.sanitized(r))
            source['status'] = 'failed'
            source['stages'][2:] = [{'path': 'account.login', 'status': 'skipped', 'category': 'credentials_missing'}]
            for path in ('search.load', 'categoryComics.load', 'categoryComics.ranking.load',
                         *(f'explore[{n}].load' for n in range(5))):
                source['stages'].append({'path': path, 'status': 'failed', 'reason': 'Not logged in',
                                         'category': 'config_error' if path.startswith('explore') else 'auth_required'})
            records.append(r)
        self.payload = {**state, 'schemaVersion': 1, 'runAttempt': '2', 'cli': cli,
                        'catalogSha256': audit.sha((self.root / 'monitor/catalog.json').read_bytes()),
                        'officialExclusions': data['official-exclusions.json'],
                        'records': [r for r in records if r['runtimeProfile'] == 'venerax'],
                        'clientRecords': [r for r in records if r['runtimeProfile'] == 'venera-next']}
        audit.save(self.root / 'data/access-results.json',
                   {**data['access-results.json'], 'patrolRunUrl': state['runUrl'],
                    'catalogSha256': self.payload['catalogSha256']})
        self.anon = self.payload['records'][1]
        self.account = {**data['account-results.json'], 'schemaVersion': 1, 'runAttempt': '2',
                        'checkedAt': state['checkedAt'], 'runUrl': state['runUrl'],
                        'cli': {**cli, 'imageId': 'account'}, 'catalogSha256': self.payload['catalogSha256'],
                        'accountPlanSha256': audit.sha((self.root / 'monitor/accounts.json').read_bytes()),
                        'sites': [{'site': site['site'], 'key': 'picacg', 'records': auth_records}]}
        for name in ('scripts/client_bridge.mjs', 'scripts/prepare_client.py', 'monitor/clients.json'):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((audit.ROOT / name).read_bytes())
        self.enterContext(patch.object(audit, 'ROOT', self.root))
        self.enterContext(patch.dict(os.environ, AUDIT_RUN_URL=state['runUrl'], GITHUB_RUN_ATTEMPT='2'))

    def proof(self, account):
        return evidence.proof(self.root, self.catalog, self.payload, account, self.item, self.anon)

    def test_generate_validate_stage(self):
        audit.publish(self.payload, self.root)
        baseline = audit.load(self.root / 'data/sources.lock.json')
        audit.publish(self.payload, self.root, self.account)
        locks = audit.load(self.root / 'data/sources.lock.json')
        self.assertEqual(locks[:-1], baseline)
        self.assertEqual(locks[-1]['readingProof']['anonymousStatus'], 'failed')
        self.assertIn('需登录', locks[-1]['description'])
        audit.save(self.root / 'data/account-results.json', self.account)
        release.stage(self.root, self.root / 'stage', 'example/source')
        self.assertEqual(audit.load(self.root / 'stage/extended.json')[0]['key'], 'picacg')
        proof = locks[-1].pop('readingProof')
        audit.save(self.root / 'data/sources.lock.json', locks)
        with self.assertRaises(AssertionError):
            release.validate(self.root)
        locks[-1]['readingProof'] = proof
        audit.save(self.root / 'data/sources.lock.json', locks)
        self.account['runAttempt'] = '1'
        audit.save(self.root / 'data/account-results.json', self.account)
        with self.assertRaises(AssertionError):
            release.validate(self.root)
        audit.publish(self.payload, self.root, self.account)
        self.assertEqual(audit.load(self.root / 'data/sources.lock.json'), baseline)

    def test_unrelated_anonymous_failures(self):
        stages = self.anon['source']['stages']
        for path, category, reason in [('image.download', 'auth_required', 'Not logged in'),
                                       ('search.load', 'network_error', 'Not logged in'),
                                       ('explore[0].load', 'config_error', 'Unknown setting')]:
            stages.append(dict(path=path, category=category, reason=reason, status='failed'))
            self.assertIsNone(self.proof(self.account))
            stages.pop()

    def test_only_approved_official_pin_and_key(self):
        for field in ('key', 'url', 'repository', 'runtimeProfile', 'id', 'sha256'):
            with patch.dict(self.item, {field: 'other'}):
                self.assertIsNone(self.proof(self.account))
        path = self.root / 'monitor/accounts.json'
        audit.save(path, {'schemaVersion': 1, 'sites': []})
        self.account['accountPlanSha256'] = audit.sha(path.read_bytes())
        self.assertIsNone(self.proof(self.account))

    def test_same_attempt_timestamp_limits(self):
        for checked in ('', '2026-10-24', (self.now + timedelta(minutes=1)).isoformat(),
                        (self.now - timedelta(hours=3, seconds=1)).isoformat()):
            self.assertIsNone(self.proof({**self.account, 'checkedAt': checked}))
        with patch.object(evidence, 'utc_now', return_value=self.now + timedelta(days=1, seconds=1)):
            self.assertIsNone(self.proof(self.account))

    def test_account_identity_and_required_stages(self):
        for field in ('catalogSha256', 'accountPlanSha256', 'runUrl', 'runAttempt'):
            self.assertIsNone(self.proof({**self.account, field: 'stale'}))
        for field in ('commit', 'packageLockSha256', 'nodeVersion', 'adapterSha256', 'patches', 'clientProfiles'):
            self.assertIsNone(self.proof({**self.account, 'cli': {**self.account['cli'], field: 'wrong'}}))
        record = self.account['sites'][0]['records'][0]
        for stage in record['source']['stages']:
            stage['status'] = 'skipped'
            self.assertIsNone(self.proof(self.account))
            stage['status'] = 'passed'
        record['source']['sourceSha256'] = 'wrong'
        self.assertIsNone(self.proof(self.account))
        self.account['sites'][0]['records'].pop(0)
        self.assertIsNone(self.proof(self.account))
