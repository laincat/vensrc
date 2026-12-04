"""Tests for read-only staging against the frozen production release."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import account_evidence
import account_patrol as accounts
import cloud_audit as audit
from official_four import SPECS
import publish_approved as frozen
import stage_account_delta as stage

ROOT = Path(__file__).resolve().parents[1]
FILES = {name: (ROOT / frozen.BATCH / name).read_bytes() for name in frozen.ASSETS}
CATALOG = audit.validate_catalog(audit.load(ROOT / 'monitor/catalog.json'))
ITEMS = {item['id']: item for item in CATALOG['sources']}
PLAN = audit.load(ROOT / 'monitor/accounts.json')
PICACG = next(site for site in PLAN['sites'] if site['key'] == 'picacg')
PROFILES = audit.load(ROOT / 'monitor/clients.json')['profiles']


def account_artifact(sites, **overrides):
    value = {
        'schemaVersion': 1, 'ref': 'refs/heads/main',
        'runUrl': 'https://github.com/laincat/vensrc/actions/runs/47000000000',
        'runAttempt': '7', 'checkedAt': '2026-12-04T00:00:00+00:00',
        'catalogSha256': audit.sha((ROOT / 'monitor/catalog.json').read_bytes()),
        'accountPlanSha256': audit.sha((ROOT / 'monitor/accounts.json').read_bytes()),
        'cli': {'commit': 'a' * 40, 'clientProfiles': PROFILES}, 'sites': sites,
    }
    value.update(overrides)
    return value


def picacg_site(records, anonymous=None):
    site = {'site': PICACG['site'], 'key': 'picacg', 'note': '', 'records': records}
    if anonymous is not None:
        site['anonymousRecords'] = anonymous
    return site


def diagnostic_account(records, anonymous):
    return account_artifact([picacg_site(records, anonymous)],
                            anonymousCheckedAt='2026-12-04T00:00:00+00:00',
                            cli={'commit': accounts.DIAGNOSTIC_CLI, 'clientProfiles': PROFILES})


def anonymous_record(build):
    item = ITEMS[build]
    return {
        'id': build, 'runtimeProfile': 'venerax', 'inputs': item['sample'],
        'source': {'key': item['key'], 'sourceSha256': build, 'version': item['version'],
                   'status': 'failed', 'stages': []},
    }


class StageTest(unittest.TestCase):
    def test_empty_account_changes_nothing_and_reports_exact_baseline(self):
        account = diagnostic_account([], [])
        staged, report = stage.stage(ROOT, FILES, account)
        self.assertEqual(staged, FILES)
        self.assertEqual(report['assets'], {
            name: {'count': count, 'sha256': digest} for name, (count, digest) in frozen.ASSETS.items()})
        self.assertEqual(report['tag'], frozen.TAG)
        self.assertEqual(report['uniqueKeys'], 96)
        self.assertEqual(report['changes'], {})
        self.assertEqual(report['addedKeys'], [])
        self.assertEqual(report['updatedKeys'], [])
        self.assertEqual(report['baselineAssets'], report['assets'])
        self.assertEqual(len(report['unchangedKeys']), 96)
        self.assertEqual(report['eligibility']['picacg'], {'status': 'empty'})

    def test_unproven_account_row_is_not_added(self):
        build = next(site['buildId'] for site in PLAN['sites'] if site['key'] == 'jm')
        account = account_artifact([{'site': '禁漫天堂', 'key': 'jm', 'note': '', 'records': [
            {'id': build, 'runtimeProfile': 'venerax', 'inputs': ITEMS[build]['sample'],
             'source': {'key': 'jm', 'sourceSha256': build, 'version': ITEMS[build]['version'],
                        'status': 'passed', 'stages': []}}]}])
        staged, report = stage.stage(ROOT, FILES, account, {'records': [], 'cli': account['cli']})
        self.assertEqual(staged, FILES)
        self.assertEqual(report['changes'], {})

    def test_actual_shared_proof_rejects_hand_forged_addition(self):
        site = next(site for site in PLAN['sites'] if site['key'] == 'copy_manga_multi_accounts')
        build = site['buildId']
        forged = {'id': build, 'runtimeProfile': 'venerax', 'inputs': ITEMS[build]['sample'],
                  'source': {'key': site['key'], 'sourceSha256': build,
                             'version': ITEMS[build]['version'], 'status': 'passed', 'stages': []}}
        account = account_artifact([{'site': site['site'], 'key': site['key'], 'note': '', 'records': [forged]}])
        with mock.patch.object(stage.account_evidence, 'proof', wraps=account_evidence.proof) as proof:
            staged, report = stage.stage(ROOT, FILES, account, {'records': [forged], 'cli': account['cli']})
        self.assertEqual(staged, FILES)
        self.assertEqual(report['changes'], {})
        self.assertEqual(report['eligibility'][site['key']], {'status': 'unproven'})
        proof.assert_called_once()
        self.assertEqual(proof.call_args.args[4], ITEMS[build])

    def test_unknown_account_site_is_rejected(self):
        account = account_artifact([{'site': '伪造', 'key': 'fake_site', 'note': '', 'records': []}])
        with self.assertRaisesRegex(ValueError, 'Unexpected or duplicate account site'):
            stage.stage(ROOT, FILES, account, {'records': [], 'cli': account['cli']})

    def test_full_run_without_patrol_is_rejected(self):
        account = account_artifact([picacg_site([], None)])
        with self.assertRaisesRegex(ValueError, 'requires patrol evidence'):
            stage.stage(ROOT, FILES, account)

    def test_diagnostic_account_with_patrol_is_rejected(self):
        account = diagnostic_account([], [])
        with self.assertRaisesRegex(ValueError, 'Diagnostic evidence'):
            stage.stage(ROOT, FILES, account, {'records': []})

    def test_full_run_stage_rejects_mixed_client_evidence(self):
        principal = anonymous_record(PICACG['buildId'])
        comparison = {**principal, 'runtimeProfile': 'venera-next'}
        account = account_artifact([picacg_site([principal, comparison])])
        patrol = {'cli': account['cli'], 'records': [principal]}
        with self.assertRaisesRegex(ValueError, 'VeneraX-only account evidence'):
            stage.stage(ROOT, FILES, account, patrol)
        account['sites'][0]['records'] = [principal]
        for malformed in ({'records': [comparison]}, {'clientRecords': [comparison]}):
            with self.subTest(malformed=malformed.keys()), \
                    self.assertRaisesRegex(ValueError, 'VeneraX-only patrol evidence'):
                stage.stage(ROOT, FILES, account, {**patrol, **malformed})

    def test_accepted_picacg_is_single_round_scope_and_keeps_every_other_row(self):
        from datetime import datetime, timezone
        build = next(item['id'] for item in CATALOG['sources'] if item['key'] == 'picacg')
        item = ITEMS[build]
        now = datetime.now(timezone.utc).isoformat()
        cli = {
            'repository': 'Gandum2077/venera-patrol-cli', 'commit': accounts.DIAGNOSTIC_CLI,
            'packageLockSha256': 'b' * 64, 'version': '3.0.0', 'patches': [],
            'image': 'fixture', 'nodeVersion': '22',
            'clientProfiles': audit.load(ROOT / 'monitor/clients.json')['profiles'],
            'adapterSha256': {name: audit.sha((ROOT / name).read_bytes()) for name in (
                'scripts/client_bridge.mjs', 'scripts/prepare_client.py', 'monitor/clients.json')},
        }
        anonymous = {'id': build, 'runtimeProfile': 'venerax', 'inputs': item['sample'], 'source': {
            'key': 'picacg', 'sourceSha256': build, 'version': item['version'], 'status': 'failed',
            'stages': [
                {'path': 'runtime.load', 'status': 'passed'},
                {'path': 'source.load', 'status': 'passed'},
                {'path': 'account.login', 'status': 'skipped', 'category': 'credentials_missing'},
                {'path': 'search.load', 'status': 'failed', 'category': 'auth_required', 'loginRequired': True},
                {'path': 'comic.loadInfo', 'status': 'skipped', 'category': 'missing_input'},
            ]}}
        authenticated = {
            'id': build, 'runtimeProfile': 'venerax', 'inputs': item['sample'],
            'readingReceipt': {'searchCount': 1, 'imageWidth': 1, 'imageHeight': 1,
                               'downloadBytes': 1, 'detailFromSearch': True, 'episodeFromDetail': True},
            'source': {'key': 'picacg', 'sourceSha256': build, 'version': item['version'],
                       'status': 'passed',
                       'stages': [{'path': path, 'status': 'passed'} for path in account_evidence.CHAIN]}}
        account = account_artifact(
            [picacg_site([authenticated], [anonymous])], cli=cli, checkedAt=now,
            anonymousCheckedAt=now)
        staged, report = stage.stage(ROOT, FILES, account)
        self.assertEqual(staged['index.json'], FILES['index.json'])
        self.assertEqual(staged['mods.json'], FILES['mods.json'])
        baseline = json.loads(FILES['extended.json'])
        extended = json.loads(staged['extended.json'])
        self.assertEqual(extended[:len(baseline)], baseline)
        self.assertEqual(extended[-1]['key'], 'picacg')
        self.assertEqual(extended[-1]['version'], item['version'])
        self.assertTrue(extended[-1]['description'].endswith('；需登录'))
        self.assertEqual(report['assets']['extended.json']['count'], 65)
        self.assertEqual(report['uniqueKeys'], 97)
        self.assertEqual(report['changes'], {'picacg': {'before': None, 'after': 'extended.json'}})
        self.assertEqual(report['addedKeys'], ['picacg'])
        self.assertEqual(report['updatedKeys'], [])
        self.assertEqual(report['baselineAssets']['extended.json']['count'], 64)
        self.assertEqual(report['eligibility']['picacg']['readingProof']['readingReceipt'],
                         authenticated['readingReceipt'])
        self.assertNotEqual(report['tag'], frozen.TAG)

    def test_protected_jm_and_four_originals_cannot_be_staged(self):
        for key in ('jm', *SPECS):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'protected key'):
                stage.apply_verified(FILES, [('extended', {'key': key, 'description': '伪造'})])

    def test_maintained_mod_keeps_both_paragraphs_and_uses_mods_only(self):
        mod = json.loads(FILES['mods.json'])[0]
        row = {**mod, 'description': mod['description'] + '\n需登录'}
        staged, report = stage.apply_verified(FILES, [('mods', row)])
        updated = json.loads(staged['mods.json'])
        self.assertEqual(updated[0], row)
        first, second = mod['description'].split('\n', 1)
        self.assertTrue(updated[0]['description'].startswith(first + '\n' + second))
        self.assertTrue(updated[0]['description'].endswith('\n需登录'))
        self.assertEqual(json.loads(staged['index.json']), json.loads(FILES['index.json']))
        self.assertEqual(json.loads(staged['extended.json']), json.loads(FILES['extended.json']))
        self.assertEqual(report['changes'], {mod['key']: {'before': 'mods.json', 'after': 'mods.json'}})

    def test_mod_description_cannot_drop_frozen_notes(self):
        mod = json.loads(FILES['mods.json'])[0]
        with self.assertRaisesRegex(ValueError, 'Frozen MOD notes changed'):
            stage.apply_verified(FILES, [('mods', {**mod, 'description': '需登录'})])

    def test_prepare_and_verify_are_reproducible_and_read_only(self):
        account = diagnostic_account([], [])
        files, report = stage.stage(ROOT, FILES, account)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'stage'
            stage.write_stage(output, files, report)
            before = {path.name: path.read_bytes() for path in output.iterdir()}
            stage.verify_stage(output, files, report)
            self.assertEqual(before, {path.name: path.read_bytes() for path in output.iterdir()})
            (output / 'index.json').write_bytes(b'[]')
            with self.assertRaisesRegex(ValueError, 'Staged bytes differ'):
                stage.verify_stage(output, files, report)


if __name__ == '__main__':
    unittest.main()
