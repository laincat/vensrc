"""Windows replay: python -B pin_compare_five.py PATH_TO_PREPARED_CLI

Use a CLI checkout with installed dependencies and populated client-profiles/venerax.
Private temporary files are discarded when the batch ends.
"""
import concurrent.futures
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from urllib.parse import quote

import prepare_run as fixture

ROOT = fixture.ROOT
sys.path.insert(0, str(ROOT / 'scripts'))
import cloud_audit as audit
from prepare_client import prepare

KEYS = ('ffppt', 'hachiraw', 'private_drmh3', 'private_myhl', 'xiutaku')
STAGES = ('runtime.load', 'source.load', 'configuration.apply', 'configuration.capabilities', 'init', 'search.load', 'comic.loadInfo', 'comic.loadEp', 'comic.onImageLoad', 'image.download', 'comic.onImageLoad.onResponse', 'comic.onImageLoad.modifyImage', 'image.decode')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'anonymous-pin-review'})
    with urllib.request.urlopen(req, timeout=40) as response:
        return response.read()


def upstream(repo):
    api = 'https://api.github.com/repos/' + repo
    meta = json.loads(get(api))
    head = json.loads(get(api + '/commits/' + quote(meta['default_branch'], safe='')))
    releases = json.loads(get(api + '/releases?per_page=1'))
    return {'repository': meta['full_name'], 'branch': meta['default_branch'], 'commit': head['sha'], 'committedAt': head['commit']['committer']['date'], 'mostRecentPublicRelease': {k: releases[0][k] for k in ('tag_name', 'published_at', 'prerelease')} if releases else None}


def record(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def run(key, role, work, cli, pin, sample):
    stage = work / key / role
    stage.mkdir(parents=True)
    record(stage / 'index.json', [{'key': key, 'fileName': str(work / (pin['sha256'] + '.js'))}])
    record(stage / 'config.json', {'version': 1, 'configPaths': [str(stage / 'index.json')], 'defaults': {**audit.POLICY, 'concurrency': 1}, 'sources': {key: {'inputs': sample}}})
    env = {k: os.environ[k] for k in ('SystemRoot', 'PATH', 'ComSpec') if k in os.environ}
    env.update({k: str(stage) for k in ('USERPROFILE', 'APPDATA', 'LOCALAPPDATA', 'TEMP', 'TMP')})
    env.update(VENERA_CLIENT_PROFILE='venerax', VENERA_RUNTIME_DATA_DIR=str(stage / 'runtime'))
    result = subprocess.run([shutil.which('node'), cli / 'bin/venera-patrol.js', 'check', key, '--no-env', '--json', '--config', stage / 'config.json', '--output', stage / 'out'], env=env, cwd=stage, capture_output=True, timeout=140)
    report = json.loads(result.stdout)
    source, = report['sources']
    assert source['sourceSha256'] == pin['sha256']
    traces = list((stage / 'out').rglob('*.jsonl'))
    events = [json.loads(line) for f in traces for line in f.read_bytes().splitlines()]
    stages = []
    for item in source['stages']:
        path = item['path']
        if path not in STAGES or item.get('category') == 'outside_reading':
            continue
        row = {k: item[k] for k in ('path', 'status', 'durationMs', 'category') if k in item}
        out = item.get('output', {})
        for name in ('comics', 'images', 'tags', 'chapters'):
            if name in out.get('counts', {}):
                row[name] = out['counts'][name]
        if out.get('type') == 'bytes':
            row['bytes'] = out['length']
        if path == 'comic.loadInfo':
            row['metadataFields'] = sorted(set(out.get('keys', [])) & {'title', 'cover', 'chapters', 'tags', 'description', 'author', 'subTitle'})
        if path == 'runtime.load' and item['status'] == 'passed':
            runtime = json.loads(out['value']); assert runtime['commit'] == fixture.PROFILE['commit'] and runtime['name'] == 'venerax'
        ev = [e for e in events if e.get('stage') == path]
        row['responses'] = [{k: e[k] for k in ('status','responseBytes','durationMs','category') if k in e} for e in ev if e.get('event') in ('http.response','http.error')]
        for e in ev:
            if e.get('event') == 'capability.call' and path in ('comic.loadInfo','comic.loadEp'):
                expected = [sample['comicId']] if path == 'comic.loadInfo' else [sample['comicId'], sample['epId']]
                assert e['args'] == expected
                row['fixedArgsVerified'] = True
        stages.append(row)
    return {'startedAt': source['startedAt'], 'durationMs': source['durationMs'], 'version': source['version'], 'sha256': source['sourceSha256'], 'exit': result.returncode, 'stages': stages}


def main(base, work):
    checked = datetime.now(timezone.utc).isoformat()
    prior = audit.load(ROOT / 'data/source-update-review.json')
    rows = {r['key']: r for r in prior['rows'] if r['key'] in KEYS}
    catalog = {r['key']: r for r in audit.load(ROOT / 'monitor/catalog.json')['sources'] if r['key'] in KEYS}
    build = audit.load(ROOT / 'reports/BUILD_INPUT_EVIDENCE.json')
    cli = work / 'cli'
    commit = subprocess.check_output(['git','-C',base,'rev-parse','HEAD'],text=True).strip()
    assert commit == fixture.CLI
    archive = subprocess.check_output(['git','-c','core.autocrlf=false','-C',base,'archive','--format=zip',commit,'src','bin','package.json','package-lock.json'])
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        files.extractall(cli)
    assert digest((cli/'package-lock.json').read_bytes()) == build['packageLockSha256']
    subprocess.run(['git','init','-q',cli],check=True)
    patches = audit.apply_cli_patches(cli)
    bridge = prepare(cli)
    assert bridge == build['adapterSha256']
    for name, sha in fixture.PROFILE['files'].items():
        src = base / 'client-profiles/venerax' / name
        assert digest(src.read_bytes()) == sha
        dst = cli / 'client-profiles/venerax' / name
        dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dst)
    fixture.restrict_anonymous_reading(cli)
    shutil.copytree(base / 'node_modules', cli / 'node_modules')
    repos = sorted({r['repository'] for r in rows.values()})
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        heads = dict(zip(repos, pool.map(upstream,repos)))
    evidence = {'checkedAt': checked, 'priorReviewUTC': prior['lookupDayUTC'], 'node': subprocess.check_output(['node','-v'],text=True).strip(), 'client': fixture.PROFILE, 'cliCommit': commit, 'packageLockSha256': build['packageLockSha256'], 'adapter': bridge, 'patches': patches, 'policy': {**audit.POLICY, 'concurrency': 1}, 'repositories': heads, 'pairs': {}}
    def pair(key):
        row = rows[key]; repo = row['repository']; head = heads[repo]; sample = catalog[key]['sample']; pins = {}
        for role, ref, path, expected in [('old',row['pinRef'],row['path'],row['pinSha256']),('new',row['headRef'],row['headPath'],row['headSha256']),('current',head['commit'],row['headPath'],None)]:
            url = f'https://raw.githubusercontent.com/{repo}/{ref}/{quote(path)}'
            raw = get(url); sha = digest(raw)
            assert expected is None or sha == expected
            (work / (sha + '.js')).write_bytes(raw)
            version = re.search(rb'\bversion\s*=\s*["\']([^"\']+)',raw).group(1).decode()
            pins[role] = dict(commit=ref,path=path,sha256=sha,bytes=len(raw),version=version)
        results = {role: run(key,role,work,cli,pins[role],sample) for role in ('old','new')}
        print(key, 'complete', flush=True)
        return {'repository':repo,'pins':pins,'headMoved':row['headRef'] != head['commit'],'sampleLocation':f'monitor/catalog.json sources[key={key}].sample','sampleSha256':digest(json.dumps(sample,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode()),'runs':results}
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        evidence['pairs'] = dict(zip(KEYS,pool.map(pair,KEYS)))
    record(ROOT / 'reports/PIN_COMPARE_FIVE.json', evidence)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='five-') as stage:
        main(Path(sys.argv[1]).resolve(), Path(stage))
