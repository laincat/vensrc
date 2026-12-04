import io
import json
from email.message import Message
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import BaseHandler, build_opener
from urllib.response import addinfourl

import cloud_audit as audit
import publish_approved as frozen
import release_index as release
from auto_inclusion_test import SAMPLE, Workspace, build, record, source
from release_index_test import fixture


def upstream(version="1.10.0", commit="e"):
    raw = source(version, key="jm")
    item = build(raw, repository=audit.JM_REPO, commit=commit, file=audit.JM_FILE)
    note = f"v{version}\n- 原作者说明。\n"
    entry = {field: item[field] for field in ("name", "key", "fileName", "version", "minAppVersion")}
    entry.update(url=audit.JM_LATEST, description=note)
    base = item["url"].rsplit("/", 1)[0]
    files = {item["url"]: raw, base + "/index.json": json.dumps([entry], indent=2).encode(),
             base + "/version.json": json.dumps({"version": version, "notes": note}).encode()}
    return item, files, note


class JmAuthorTests(unittest.TestCase):
    def test_saved_versions_bind_their_own_complete_author_text(self):
        items = audit.load(audit.ROOT / "monitor/catalog.json")["sources"]
        records = audit.jm_records(audit.ROOT, items)
        for version, count in (("1.9.2", 3), ("1.9.3", 10), ("1.9.4", 4)):
            item, = [i for i in items if audit.author_jm(i) and i["version"] == version]
            evidence = records[item["id"]]
            note = audit.source_annotation(item, {item["id"]: "旧摘要"}, records)
            self.assertEqual(note, json.loads(evidence["version.json"]["text"])["notes"])
            self.assertTrue(note.startswith(f"v{version} 更新内容：\n- "))
            self.assertEqual(note.count("\n- "), count)
        other = dict(item, key="jmx")
        self.assertEqual(audit.source_annotation(other, {}), f"引用源：{audit.JM_REPO}")

    def test_frozen_public_jm_matches_verified_metadata_in_96_entries(self):
        files = {asset: (audit.ROOT / frozen.BATCH / asset).read_bytes() for asset in frozen.ASSETS}
        frozen.verify(files)
        entries = [row for data in files.values() for row in json.loads(data)]
        self.assertEqual(len(entries), 96)
        entry, = [row for row in entries if row["key"] == "jm"]
        items = audit.load(audit.ROOT / "monitor/catalog.json")["sources"]
        item, = [item for item in items if item["url"] == entry["url"]]
        evidence = audit.jm_records(audit.ROOT, [item])
        self.assertEqual(entry, {**{key: item[key] for key in entry if key != "description"},
                                 "description": audit.source_annotation(item, {}, evidence)})

    def test_wrong_origins_aliases_and_paths_are_ineligible_even_with_higher_priority(self):
        item, _, _ = upstream()
        for override in ({"repository": "other/source"}, {"repository": audit.JM_REPO.lower()}, {"key": "JM"},
                         {"url": item['url'].replace(audit.JM_REPO, 'other/source')}, {"fileName": "jm.js"},
                         {"url": item['url'] + '?mirror'}, {"url": item['url'].replace('githubusercontent.com', 'example.com')},
                         {"url": item['url'].replace('/recode-', '/copy/recode-')}):
            with self.subTest(override=override):
                other = dict(item, version="99.0.0", priority=1000, **override)
                self.assertTrue(audit.excluded_jm(other))
                self.assertEqual(audit.candidate_gate(other, {}, set(), {}, None)["lane"], "excluded")
                with patch.object(audit, 'request') as fetch, self.assertRaises(AssertionError):
                    audit.fetch_jm_record(other)
                fetch.assert_not_called()

    def test_rejects_wrong_bytes_versions_paths_and_divergent_notes(self):
        item, files, _ = upstream()
        index, version = list(files)[1:]
        for url, value in ((item['url'], files[item['url']] + b' '),
                           (version, b'{"version":"1.10.0","notes":"wrong"}'),
                           (version, files[version].replace(b'1.10.0', b'1.10.1')),
                           (index, files[index].replace(b'/download/', b'/download/other/')),
                           (index, files[index].replace(b'BB-CHICKEN', b'bb-chicken'))):
            with self.subTest(url=url), patch.object(audit, "request", side_effect={**files, url: value}.__getitem__), self.assertRaises(AssertionError):
                audit.fetch_jm_record(item)
        wrong = source("99.0.0", key="jm")
        with self.assertRaises(AssertionError):
            audit.fetch_jm_record(dict(item, sha256=audit.sha(wrong), id=audit.sha(wrong)), wrong)

    def test_pinned_source_and_metadata_do_not_follow_redirects(self):
        item, files, _ = upstream()
        attempted = []

        class Redirect(BaseHandler):
            handler_order = 100

            def https_open(self, request):
                attempted.append(request.full_url)
                headers = Message()
                headers['Location'] = audit.JM_LATEST
                response = addinfourl(io.BytesIO(b''), headers, request.full_url, 302)
                response.msg = 'Found'
                return response

        def opener(handler):
            return build_opener(handler, Redirect)

        with patch.object(audit, 'build_opener', side_effect=opener):
            for url in files:
                with self.assertRaises(HTTPError) as redirected:
                    audit.request(url)
                redirected.exception.close()
        self.assertEqual(attempted, list(files))

    def test_publish_uses_the_selected_rollback_versions_notes(self):
        catalog = audit.load(audit.ROOT / 'monitor/catalog.json')
        items = sorted((i for i in catalog['sources'] if audit.author_jm(i)), key=lambda i: i['version'])
        evidence = audit.jm_records(audit.ROOT, items)
        space = Workspace(self)
        space.catalog(items)
        audit.save(space.root / 'data/jm-author-notes.json', evidence)
        comparison = [record(item, 'venera-next') for item in items]
        for row, item in zip(comparison, items, strict=True):
            row['inputs'] = item['sample']
        for count in (3, 2, 1):
            records = [record(item, 'venerax', ok=n < count) for n, item in enumerate(items)]
            for row, item in zip(records, items, strict=True):
                row['inputs'] = item['sample']
            audit.publish({**space.payload(records=records), 'clientRecords': comparison}, space.root)
            selected, = audit.load(space.root / 'subscriptions/index.json')
            locked, = audit.load(space.root / 'data/sources.lock.json')
            item = items[count - 1]
            expected = json.loads(evidence[item['id']]['version.json']['text'])['notes']
            self.assertEqual(locked['buildId'], item['id'])
            for output in (selected, locked):
                self.assertEqual((output['version'], output['description']), (item['version'], expected))
                if count < len(items):
                    failed = evidence[items[count]['id']]
                    self.assertNotEqual(output['description'], json.loads(failed['version.json']['text'])['notes'])

    def test_discovery_queue_and_promotion_reread_same_commit(self):
        space = Workspace(self)
        old, old_files, _ = upstream("1.9.4", "a")
        item, files, note = upstream()
        space.catalog([{**old, "settings": {}, "sample": SAMPLE, "runtimeProfile": "venerax",
                        "verifyProfiles": ["venera-next"]}])
        space.files.update(old_files | files)
        audit.save(space.root / 'monitor/upstreams.json', {"repositories": [audit.JM_REPO], "priorityRepositories": []})
        def request(url, api=False):
            if api and '/commits?' in url:
                return json.dumps([{'sha': 'e' * 40}]).encode()
            if api and '/search/repositories?' in url:
                return b'{"items": []}'
            return space.files[url]
        with patch.object(audit, 'request', side_effect=request), patch.object(audit, 'refresh_official_policy', return_value=space.exclusions):
            audit.discover(space.root)
        candidate, = audit.load(space.root / 'artifact/discovery.json')['updates']
        self.assertEqual((candidate['description'], candidate['url'], candidate['fileName']), (note, item['url'], audit.JM_FILE))
        state, _ = space.publish(space.payload([candidate]), [candidate])
        self.assertEqual(len(state['pending']), 1)
        metadata = item['url'].rsplit('/', 1)[0] + '/version.json'
        space.files[metadata] = b'{}'
        self.assertIn(item['id'], space.promote()['rejected'])
        space.files[metadata] = files[metadata]
        audit.save(space.root / 'data/auto-inclusion.json', state)
        result = space.promote()
        self.assertEqual(result['rejected'], {})
        promoted, = result['added']
        self.assertEqual({k: promoted[k] for k in item if k not in ('priority', 'trackedBy')},
                         {k: item[k] for k in item if k not in ('priority', 'trackedBy')})

    def test_normal_publish_offline_stage_and_refresh(self):
        item, files, note = upstream()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = fixture(root)
            for name in ('scripts/client_bridge.mjs', 'scripts/prepare_client.py', 'monitor/clients.json'):
                dest = root / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes((audit.ROOT / name).read_bytes())
            catalog = audit.load(root / 'monitor/catalog.json')
            catalog['sources'][0].update(item)
            audit.save(root / 'monitor/catalog.json', catalog)
            digest = audit.sha((root / 'monitor/catalog.json').read_bytes())
            state = data['audit-status.json']
            main, comparison = data['client-results.json']['records']
            for row in (main, comparison):
                row['id'] = item['id']
                row['source'].update(key='jm', sourceSha256=item['id'], version=item['version'], name=item['name'])
            cli = {**state['cli'], 'version': 'fixture', 'packageLockSha256': 'd' * 64}
            for name in ('account-results.json', 'access-results.json'):
                audit.save(root / 'data' / name, {**data[name], 'cli': cli, 'catalogSha256': digest})
            payload = {'schemaVersion': 1, 'checkedAt': state['checkedAt'], 'cli': cli,
                       'catalogSha256': digest, 'records': [main], 'clientRecords': [comparison]}
            with patch.object(audit, 'ROOT', root), patch.dict(audit.os.environ, AUDIT_RUN_URL=state['runUrl']), patch.object(audit, 'request', side_effect=files.__getitem__):
                main['source']['version'] = '99.0.0'
                with self.assertRaisesRegex(AssertionError, 'CLI 实际加载版本'):
                    audit.publish(payload, root)
                main['source']['version'] = item['version']
                audit.publish(payload, root)
            with patch.object(audit, 'request', side_effect=AssertionError('unexpected network')):
                release.stage(root, root / 'offline', 'example/source')
            self.assertEqual(audit.load(root / 'offline/index.json')[0]['description'], note)
            with patch.object(audit, 'refresh_official_policy', return_value=data['official-exclusions.json']), patch.object(audit, 'request', side_effect=files.__getitem__) as fetch:
                release.stage(root, root / 'refreshed', 'example/source', check_latest=True)
                self.assertEqual([args.args[0] for args in fetch.call_args_list], list(files))
                files[item['url']] += b' '
                with self.assertRaises(AssertionError):
                    release.stage(root, root / 'changed', 'example/source', check_latest=True)
            lock = audit.load(root / 'data/sources.lock.json')
            lock[0]['authorNotesSha256']['version.json'] = '0' * 64
            audit.save(root / 'data/sources.lock.json', lock)
            with self.assertRaises(AssertionError):
                release.validate(root)
