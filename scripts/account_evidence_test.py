import copy
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import account_evidence as evidence
import account_patrol as accounts
import cloud_audit as audit
import publish_approved as frozen
import release_index as release
from auto_inclusion_test import Workspace
from release_index_test import fixture


class AccountEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.data = fixture(self.root)
        self.catalog = audit.load(self.root / 'monitor/catalog.json')
        base = self.catalog['sources'][0]
        self.item = {**base, 'id': 'b' * 64, 'sha256': 'b' * 64,
                     'key': 'reviewed', 'repository': audit.OFFICIAL_REPOSITORY,
                     'url': f'https://raw.githubusercontent.com/{audit.OFFICIAL_REPOSITORY}/' + 'a' * 40 + '/reviewed.js',
                     'sample': {'keyword': 'review'}}
        self.catalog['sources'].append(self.item)
        self.site = {'site': 'Reviewed site', 'key': self.item['key'], 'secret': 'PATROL_AUTH_REVIEWED',
                     'buildId': self.item['id'], 'loginReviewed': True}
        self.plan = {'schemaVersion': 1, 'sites': [self.site]}
        self.now = datetime.now(timezone.utc)
        state = self.data['audit-status.json']
        cli = {**state['cli'], 'repository': 'Gandum2077/venera-patrol-cli', 'version': '1',
               'packageLockSha256': 'f' * 64, 'nodeVersion': 'v22', 'patches': [], 'image': 'fixture'}
        self.envelope = {'schemaVersion': 1, 'runAttempt': '2', 'cli': cli,
                         'ref': 'refs/heads/main', 'checkedAt': self.now.isoformat(),
                         'runUrl': 'https://github.com/laincat/vensrc/actions/runs/1'}
        original, = self.data['client-results.json']['records']
        authenticated = self.clone(original, self.item)
        authenticated['source']['stages'].insert(2, {'path': 'account.login', 'status': 'passed'})
        authenticated['readingReceipt'] = dict(searchCount=1, downloadBytes=72, imageWidth=4, imageHeight=7,
                                               detailFromSearch=True, episodeFromDetail=True)
        self.anonymous = self.clone(original, self.item)
        self.anonymous['source']['status'] = 'failed'
        self.anonymous['source']['stages'][2:] = [
            {'path': 'account.login', 'status': 'skipped', 'category': 'credentials_missing'},
            {'path': 'search.load', 'status': 'failed', 'category': 'auth_required', 'reason': 'Not logged in'},
            {'path': 'explore[3].load', 'status': 'failed', 'category': 'config_error', 'reason': 'Not logged in'},
        ]
        self.patrol = {**self.envelope, 'records': [original, self.anonymous]}
        self.account = {**self.envelope, 'sites': [{'site': self.site['site'], 'key': self.item['key'],
                                                   'records': [accounts.sanitized(authenticated)]}]}
        self.account['cli'] = {**cli, 'imageId': 'separate-build'}
        for name in (f'{frozen.BATCH}/{asset}' for asset in frozen.ASSETS):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((audit.ROOT / name).read_bytes())
        self.write_plan()
        self.write_catalog()
        self.enterContext(patch.object(audit, 'ROOT', self.root))
        self.enterContext(patch.dict(os.environ, AUDIT_RUN_URL=self.envelope['runUrl'],
                                     GITHUB_RUN_ATTEMPT='2', GITHUB_REF=self.envelope['ref']))

    def write_plan(self):
        path = self.root / 'monitor/accounts.json'
        audit.save(path, self.plan)
        self.account['accountPlanSha256'] = audit.sha(path.read_bytes())

    def write_catalog(self):
        path = self.root / 'monitor/catalog.json'
        audit.save(path, self.catalog)
        digest = audit.sha(path.read_bytes())
        self.patrol['catalogSha256'] = self.account['catalogSha256'] = digest
        audit.save(self.root / 'data/access-results.json', {**self.data['access-results.json'],
                   'catalogSha256': digest, 'patrolRunUrl': self.envelope['runUrl'], 'cli': self.envelope['cli']})

    @staticmethod
    def clone(record, item):
        record = copy.deepcopy(record)
        record.update(id=item['id'], inputs=item['sample'])
        record['source'].update(key=item['key'], sourceSha256=item['sha256'], version=item['version'])
        return record

    def proof(self):
        return evidence.proof(self.root, self.catalog, self.patrol, self.account, self.item, self.anonymous)

    def locks(self):
        return audit.load(self.root / 'data/sources.lock.json')

    def test_publish_validate_and_stage_overlays_the_production_assets(self):
        audit.publish(self.patrol, self.root)
        baseline = self.locks()
        audit.publish(self.patrol, self.root, self.account)
        locks = self.locks()
        self.assertEqual(locks[:-1], baseline)
        self.assertEqual((locks[-1]['status'], locks[-1]['channel']), ('failed', 'extended'))
        self.assertEqual(locks[-1]['readingProof']['accountStatus'], 'passed')
        audit.save(self.root / 'data/account-results.json', self.account)
        stage = self.root / 'stage'
        release.stage(self.root, stage, frozen.REPO)
        for name in ('index.json', 'mods.json'):
            self.assertEqual((stage / name).read_bytes(), (self.root / frozen.BATCH / name).read_bytes())
        extended = audit.load(stage / 'extended.json')
        self.assertEqual(extended[:-1], audit.load(self.root / frozen.BATCH / 'extended.json'))
        self.assertEqual(extended[-1]['key'], self.item['key'])
        self.assertTrue(extended[-1]['description'].endswith('需登录'))
        locks[-1]['readingProof']['readingReceipt']['imageWidth'] += 1
        audit.save(self.root / 'data/sources.lock.json', locks)
        with self.assertRaises(AssertionError):
            release.validate(self.root)

    def test_missing_run_identity_fails_instead_of_dropping_the_proof(self):
        audit.save(self.root / 'data/account-results.json', self.account)
        for key, message in (('GITHUB_RUN_ATTEMPT', '缺少 run 身份'), ('AUDIT_RUN_URL', '缺少 run 身份'),
                             ('GITHUB_REF', '缺少 run 身份')):
            with self.subTest(missing=key), patch.dict(os.environ, {key: ''}), \
                    self.assertRaisesRegex(ValueError, message):
                audit.publish(self.patrol, self.root, self.account)
        for key, value in (('GITHUB_RUN_ATTEMPT', '1'), ('AUDIT_RUN_URL', self.envelope['runUrl'] + '9'),
                           ('GITHUB_REF', 'refs/heads/other')):
            with self.subTest(wrong=key), patch.dict(os.environ, {key: value}), \
                    self.assertRaisesRegex(ValueError, '身份不一致'):
                audit.publish(self.patrol, self.root, self.account)
        with patch.dict(os.environ, {'AUDIT_RUN_URL': '', 'GITHUB_RUN_ATTEMPT': '', 'GITHUB_REF': ''}):
            audit.publish(self.patrol, self.root)

    def test_jm_account_proof_keeps_author_notes_and_protected_public_assets(self):
        repository = Path(__file__).resolve().parents[1]
        item = next(item for item in audit.load(repository / 'monitor/catalog.json')['sources']
                    if audit.author_jm(item) and item['version'] == '1.9.2')
        self.item.update(item)
        self.item.pop('rollbackFor', None)
        self.site.update(key='jm', buildId=item['id'])
        self.write_plan()
        self.write_catalog()
        self.anonymous = self.patrol['records'][1] = self.clone(self.anonymous, item)
        site = self.account['sites'][0]
        site['key'] = 'jm'
        site['records'] = [self.clone(record, item) for record in site['records']]
        notes = audit.jm_records(repository, [item])
        audit.save(self.root / 'data/jm-author-notes.json', notes)
        audit.save(self.root / 'data/account-results.json', self.account)

        self.assertIsNotNone(self.proof())
        audit.publish(self.patrol, self.root, self.account)
        lock, = [row for row in self.locks() if row['key'] == 'jm']
        self.assertEqual(lock['readingProof']['channel'], 'extended')
        self.assertEqual(lock['description'], audit.source_annotation(item, {}, notes))
        destination = self.root / 'stage'
        self.assertEqual(release.stage(self.root, destination, frozen.REPO), frozen.TAG)
        for name in frozen.ASSETS:
            self.assertEqual((destination / name).read_bytes(), (self.root / frozen.BATCH / name).read_bytes())

    def test_proof_requires_exact_receipt_types_and_every_chain_step(self):
        record = self.account['sites'][0]['records'][0]
        receipt = record['readingReceipt']
        self.assertIsNotNone(self.proof())
        for field in ('searchCount', 'downloadBytes', 'imageWidth', 'imageHeight'):
            with patch.dict(receipt, {field: True}):
                self.assertIsNone(self.proof())
            with patch.dict(receipt, {field: 0}):
                self.assertIsNone(self.proof())
        for field in ('detailFromSearch', 'episodeFromDetail'):
            with patch.dict(receipt, {field: 1}):
                self.assertIsNone(self.proof())
        for stage in record['source']['stages']:
            with patch.dict(stage, status='skipped'):
                self.assertIsNone(self.proof())
        self.account['sites'][0]['records'].append(record)
        self.assertIsNone(self.proof())

    def test_mixed_client_evidence_cannot_admit_a_reviewed_build(self):
        self.assertIsNotNone(self.proof())
        record, = self.account['sites'][0]['records']
        next_record = {**record, 'runtimeProfile': 'venera-next'}
        with patch.dict(self.account['sites'][0], records=[record, next_record]):
            self.assertIsNone(self.proof())
        with patch.dict(self.patrol, clientRecords=[next_record]):
            self.assertIsNone(self.proof())
        with patch.dict(self.patrol, records=[*self.patrol['records'], next_record]):
            self.assertIsNone(self.proof())
        profiles = self.account['cli']['clientProfiles']
        with patch.dict(self.account['cli'], clientProfiles={**profiles, 'venera-next': {}}):
            self.assertIsNone(self.proof())

    def test_receipt_must_be_the_same_main_run_and_exact_reviewed_build(self):
        for field in ('ref', 'runUrl', 'runAttempt', 'catalogSha256', 'accountPlanSha256', 'schemaVersion'):
            with patch.dict(self.account, {field: 'unrelated'}):
                self.assertIsNone(self.proof())
        with patch.dict(self.account['cli'], commit='f' * 40):
            self.assertIsNone(self.proof())
        with patch.dict(self.account, checkedAt=(self.now - timedelta(hours=4)).isoformat()):
            self.assertIsNone(self.proof())
        with patch.dict(self.account['sites'][0]['records'][0], id='e' * 64):
            self.assertIsNone(self.proof())
        self.site['loginReviewed'] = False
        self.write_plan()
        self.assertIsNone(self.proof())

    def test_forbidden_and_other_anonymous_failures_cannot_be_overridden(self):
        stages = self.anonymous['source']['stages']
        with patch.dict(stages[3], reason='HTTP 403 Forbidden', loginRequired=True):
            self.assertIsNone(self.proof())
        stages.append({'path': 'configuration.apply', 'status': 'failed', 'category': 'config_error'})
        self.assertIsNone(self.proof())

    def test_official_source_remains_excluded_when_community_build_exists(self):
        alternative = {**self.item, 'id': 'e' * 64, 'sha256': 'e' * 64, 'repository': 'user/repo',
                       'url': 'https://raw.githubusercontent.com/user/repo/' + 'e' * 40 + '/reviewed.js'}
        self.catalog['sources'].append(alternative)
        self.write_catalog()
        self.assertIsNone(self.proof())

    def test_rollback_uses_reviewed_account_build_only_when_anonymous_replacement_fails(self):
        self.item.update(repository='user/repo', url='https://raw.githubusercontent.com/user/repo/' + 'a' * 40 + '/reviewed.js')
        replacement = {**self.item, 'id': 'e' * 64, 'sha256': 'e' * 64, 'version': '1.1.0', 'priority': 10,
                       'autoIncluded': {'at': self.envelope['checkedAt'], 'replaces': self.item['id'],
                                        'replacesVersion': self.item['version'], 'runUrl': self.envelope['runUrl'],
                                        'cliCommit': self.envelope['cli']['commit']}}
        self.item['rollbackFor'] = replacement['id']
        self.catalog['sources'].append(replacement)
        self.write_catalog()
        self.patrol['records'].append(self.clone(self.anonymous, replacement))
        audit.publish(self.patrol, self.root, self.account)
        self.assertEqual(self.locks()[-1]['buildId'], self.item['id'])
        self.patrol['records'][-1] = self.clone(self.patrol['records'][0], replacement)
        self.assertIsNone(self.proof())
        audit.publish(self.patrol, self.root, self.account)
        self.assertEqual(self.locks()[-1]['buildId'], replacement['id'])
        self.assertNotIn('readingProof', self.locks()[-1])

    def test_mod_channel_requires_exact_production_pin_and_changelog(self):
        item = audit.load(self.root / frozen.BATCH / 'mods.json')[0]
        item.update(repository=audit.SELF_MAINTAINED)
        self.assertEqual(evidence.account_channel(self.root, item), 'mods')
        self.assertTrue(evidence.description(self.root, item, {}, 'mods').startswith(item['description']))
        self.assertIsNone(evidence.account_channel(self.root, {**item, 'version': '9.9.9'}))
        self.assertIsNone(evidence.account_channel(self.root, {**item, 'key': 'new_mod'}))

    def test_scoped_sanitized_anonymous_record(self):
        self.anonymous = accounts.sanitized(self.anonymous)
        self.account['anonymousCheckedAt'] = self.patrol['checkedAt']
        self.account['sites'][0]['anonymousRecords'] = [self.anonymous]
        self.assertIsNotNone(self.proof())
        with patch.dict(self.account, anonymousCheckedAt=(self.now - timedelta(minutes=1)).isoformat()):
            self.assertIsNone(self.proof())


class CandidateAccountEvidenceTests(unittest.TestCase):
    def test_candidate_queue_and_promotion_reject_account_receipts(self):
        space = Workspace(self)
        candidate = space.candidate()
        path = space.root / 'monitor/accounts.json'
        audit.save(path, {'schemaVersion': 1, 'sites': [{
            'site': 'Reviewed baseline', 'key': space.old['key'], 'buildId': space.old['id'],
            'secret': 'PATROL_AUTH_FIXTURE', 'loginReviewed': True,
        }]})
        before = path.read_bytes()
        payload = space.payload([candidate])
        payload['candidateRecords'][0]['readingReceipt'] = {}
        state, result = space.publish(payload, [candidate])
        self.assertEqual(state['pending'], [])
        self.assertEqual(result[candidate['id']]['outcome'], 'rejected')
        state, _ = space.publish(space.payload([candidate]), [candidate])
        state['pending'][0]['records']['venerax']['readingReceipt'] = {}
        audit.save(space.root / 'data/auto-inclusion.json', state)
        self.assertIn(candidate['id'], space.promote()['rejected'])
        self.assertEqual(path.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
