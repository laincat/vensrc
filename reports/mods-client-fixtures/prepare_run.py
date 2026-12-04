"""Prepare the VeneraX Windows migration fixture and optional anonymous reading run."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
from contextlib import closing
import subprocess
import sys
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.regression-x'
BASE = '5be681c46cd266f3596b46545dd4d6f989c89951'
CLI = 'dd6ded39844e56902d3880b1fc1c201a6d1d1fda'
PROFILE = json.loads((ROOT / 'monitor/clients.json').read_bytes())['profiles']['venerax']
VERSIONS = {'hot_manga': '1.0.1', 'wnacg': '1.4.2', 'jm': '1.9.4', 'jmx': '2.1.0',
            'copy_web_routes': '2.3.2', 'copy_manga_multi_accounts': '1.4.1',
            'copy_manga': '1.4.8', 'source_05_1be182': '0.2.0', 'bh3': '1.0.2'}


def baseline():
    WORK.mkdir(exist_ok=True)
    for name in ['index', 'extended']:
        data = subprocess.check_output(['git', 'show', f'{BASE}:subscriptions/{name}.json'], cwd=ROOT)
        (WORK / f'{name}.json').write_bytes(data)
        for item in json.loads(data):
            key = item['key']
            if key in {'hot_manga', 'wnacg'}:
                pin = item['url'].split('/')[-3]
                source = subprocess.check_output(['git', 'show', f'{pin}:sources/{key}.js'], cwd=ROOT)
                (WORK / f'{key}.old.js').write_bytes(source)


def reopen(directory):
    directory = directory.resolve()
    expected = [('397513', 823512256, 'wnacg'), ('huoyingrenzhetedian', 29663848, 'hot_manga')]
    for file, query, rows in [
        ('history.db', 'SELECT id,type,page FROM history ORDER BY id', [(i, t, 7) for i, t, _ in expected]),
        ('local_favorite.db', 'SELECT id,type,name FROM Shelf ORDER BY id', expected),
    ]:
        with closing(sqlite3.connect((directory / file).as_uri() + '?mode=ro', uri=True)) as db:
            if db.execute(query).fetchall() != rows:
                raise ValueError(f'Unexpected reopened rows in {file}')
    for _, _, key in expected:
        if (directory / 'comic_source' / f'{key}.js').read_bytes() != (ROOT / 'sources' / f'{key}.js').read_bytes():
            raise ValueError(f'Reopened script mismatch for {key}')
    print('Reopened both page-7 histories, Shelf entries and installed scripts.')


def verified(path, url, digest):
    data = path.read_bytes() if path.exists() else urllib.request.urlopen(url, timeout=30).read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'{path.name} digest mismatch')
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(data)


def live(keys):
    sys.path.insert(0, str(ROOT / 'scripts'))
    import cloud_audit as audit

    cli = WORK / 'cli'
    pin = subprocess.check_output(['git', '-C', str(cli), 'rev-parse', 'HEAD'], text=True).strip()
    if pin != CLI:
        raise ValueError('Unexpected CLI revision')
    run = Path(tempfile.mkdtemp(dir=WORK, prefix='reading-'))
    # Keep the checkout intact for subsequent production setup checks.
    for directory in ['src', 'bin']:
        shutil.copytree(cli / directory, run / directory)
    shutil.copy2(cli / 'package.json', run)
    subprocess.run(['cmd.exe', '/d', '/c', 'mklink', '/J', str(run / 'node_modules'),
                    str(cli / 'node_modules')], check=True)
    # Apply the production patches in a disposable Git work tree.
    subprocess.run(['git', 'init', '-q', str(run)], check=True)
    patches = audit.apply_cli_patches(run)
    adapter = audit.prepare(run)
    profile_root = run / 'client-profiles' / 'venerax'
    for file, digest in PROFILE['files'].items():
        cached = WORK / 'profile-cache' / file
        verified(cached, f"https://raw.githubusercontent.com/{PROFILE['repository']}/{PROFILE['commit']}/{file}", digest)
        target = profile_root / file
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(cached, target)
    restrict_anonymous_reading(run)
    return run_cases(run, keys, pin, adapter, patches)


def restrict_anonymous_reading(run):
    # Restrict the CLI stage scheduler and latch the first denial at the transport,
    # before any source-internal fallback or following stage can issue a request.
    for file, edits in {
        'engine.js': [('const reason = brokenReason(settings, path);', '''if (observer.denied) skip("access_stop", observer.denied);
      if (!/^(runtime\\.load|source\\.load|configuration\\.(apply|capabilities)|init|search\\.load|comic\\.(loadInfo|loadEp|onImageLoad(\\.(modifyImage|onResponse))?)|image\\.(download|decode))$/.test(path))
        skip("outside_reading", "Outside anonymous reading sample");
      const reason = brokenReason(settings, path);''')],
        'observer.js': [('let requests = 0,', 'let denied;\n  let requests = 0,'),
                        ('const response = await nativeFetch', '''if (/\\/(?:favorites?|login|logout|checkin|user|account)(?:\\/|$)/i.test(new URL(url).pathname))
          denied ??= `Account endpoint blocked locally during ${stage}`;
        if (denied) throw new PatrolError("access_stop", denied);
        const response = await nativeFetch'''),
                        ('const retry = method', '''if ([210, 401, 403, 407, 429, 451].includes(response.status) ||
            category === "anti_bot" || response.headers.get("cf-mitigated") === "challenge" ||
            /"code"\\s*:\\s*210\\b/.test(body.subarray(0, 1024).toString())) {
          denied = `Stopped at ${stage}, HTTP ${response.status} (${category ?? "permission"})`;
          throw new PatrolError("access_stop", denied);
        }
        const retry = method'''), ('    evidence,', '    get denied() { return denied; },\n    evidence,')]
    }.items():
        target = run / 'src' / file
        text = target.read_text(encoding='utf8')
        for before, after in edits:
            if text.count(before) != 1:
                raise ValueError(f'Unexpected {file} fixture anchor')
            text = text.replace(before, after)
        target.write_text(text, encoding='utf8', newline='\n')


def run_cases(run, keys, pin, adapter, patches):
    import cloud_audit as audit

    catalog = audit.load(ROOT / 'monitor/catalog.json')['sources']
    pending = audit.load(ROOT / 'data/pending-updates.json')['updates']
    originals = {item['key']: item for item in catalog if item['key'] in ('hot_manga', 'jm')
                 and item['version'] == VERSIONS[item['key']]}
    inputs, index, pins = {}, [], {}
    for key in keys:
        pool = pending if key == 'copy_manga' else catalog
        item, = [i for i in pool if i['key'] == key and i['version'] == VERSIONS[key]
                 and (key != 'copy_manga' or i['repository'] == 'yuxuanmian/venera-configs')]
        source = ROOT / 'sources' / f'{key}.js' if key in ('hot_manga', 'wnacg') else WORK / f'{key}.js'
        if key == 'bh3':
            relative = 'reports/review-only/bh3/bh3.js'
            source = ROOT / relative
            item = {**item, 'url': relative, 'sha256': '00739362260289967d4dc82d7a906df7aba58e81f5e95f1f1dea2bc548650008'}
        verified(source, item['url'], item['sha256'])
        sample = dict(item['sample'])
        settings = dict(item.get('settings', {}))
        if key in ('jm', 'jmx'):
            sample = originals['jm']['sample']
            settings['dailyCheckInTask'] = False
        if key.startswith('copy_') or key == 'source_05_1be182':
            sample = dict(originals['hot_manga']['sample'])
            if key == 'copy_web_routes':
                sample['epId'] = 'ep_' + sample['epId']
        inputs[key] = {'inputs': sample, 'settings': settings}
        index.append({'key': key, 'fileName': str(source)})
        pins[key] = {field: item[field] for field in ['url', 'version', 'sha256']}
    audit.save(run / 'index.json', index)
    audit.save(run / 'config.json', {'version': 1, 'configPaths': [str(run / 'index.json')],
               'output': str(run / 'reports'), 'defaults': {**audit.POLICY, 'concurrency': 1}, 'sources': inputs})
    audit.save(run / 'pins.json', {'cli': pin, 'bridge': adapter, 'patches': patches, 'sources': pins})
    env = {k: os.environ[k] for k in ['SystemRoot', 'PATH', 'ComSpec'] if k in os.environ}
    env.update({k: str(run) for k in ['TEMP', 'TMP', 'USERPROFILE', 'APPDATA', 'LOCALAPPDATA']})
    env.update(VENERA_CLIENT_PROFILE='venerax', VENERA_RUNTIME_DATA_DIR=str(run / 'runtime'))
    print(run, flush=True)
    result = subprocess.run([shutil.which('node'), str(run / 'bin/venera-patrol.js'), 'check-all',
                             '--config', str(run / 'config.json')], cwd=run, env=env)
    if result.returncode and not list((run / 'reports').glob('*/report.json')):
        raise RuntimeError(f'CLI exited {result.returncode} without a report')
    return result.returncode


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', nargs='+', choices=VERSIONS, metavar='KEY')
    parser.add_argument('--reopen', type=Path, metavar='TEST_DATA_DIR')
    args = parser.parse_args()
    baseline()
    if args.reopen:
        reopen(args.reopen)
    if args.live:
        sys.exit(live(args.live))
