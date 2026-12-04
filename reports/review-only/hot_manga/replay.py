"""python -B replay.py PREPARED_PATROL_CHECKOUT > paired.json"""
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'reports/mods-client-fixtures'))
import pin_compare_five as pair


def digest(data):
    return hashlib.sha256(data).hexdigest()


def replay(base, work):
    build = json.loads((ROOT / 'reports/BUILD_INPUT_EVIDENCE.json').read_bytes())
    cli = work / 'cli'
    pin = pair.fixture.CLI
    assert subprocess.check_output(['git', '-C', base, 'rev-parse', 'HEAD'], text=True).strip() == pin
    archive = subprocess.check_output(['git', '-c', 'core.autocrlf=false', '-C', base, 'archive', '--format=zip', pin, 'bin', 'src', 'package.json', 'package-lock.json'])
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        files.extractall(cli)
    assert digest((cli / 'package-lock.json').read_bytes()) == build['packageLockSha256']
    subprocess.run(['git', 'init', '-q', cli], check=True, stdout=sys.stderr)
    patches = pair.audit.apply_cli_patches(cli)
    bridge = pair.prepare(cli)
    assert bridge == build['adapterSha256']
    for name, sha in pair.fixture.PROFILE['files'].items():
        src = base / 'client-profiles/venerax' / name
        assert digest(src.read_bytes()) == sha
        dst = cli / 'client-profiles/venerax' / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    pair.fixture.restrict_anonymous_reading(cli)
    shutil.copytree(base / 'node_modules', cli / 'node_modules')
    index_url = 'https://raw.githubusercontent.com/laincat/vensrc/a7bac5c1629b1f4af514ab8398683e1fd6a1173b/subscriptions/mods.json'
    index = urllib.request.urlopen(index_url, timeout=30).read()
    assert digest(index) == 'fc4a85bbd225097fb35b064cec5f783246302a2a901ad48493ca0747e1036ec6'
    entry, = [x for x in json.loads(index) if x['key'] == 'hot_manga']
    published = urllib.request.urlopen(entry['url'], timeout=30).read()
    frozen = subprocess.check_output(['git', '-C', ROOT, 'show', '896f1ec:sources/hot_manga.js'])
    assert published == frozen and digest(published) == '26d00d38f6fe285e3faab89cb1913c5de2c94603458a28725a19a2c98623c322'
    sample = next(x['sample'] for x in pair.audit.load(ROOT / 'monitor/catalog.json')['sources'] if x['key'] == 'hot_manga')
    runs = {}
    candidate = (HERE / 'hot_manga.js').read_bytes()
    for role, data, ep in [('base', published, sample['epId']), ('candidate', candidate, sample['epId']), ('legacy', candidate, 'ep_' + sample['epId'])]:
        sha = digest(data)
        (work / (sha + '.js')).write_bytes(data)
        inputs = {**sample, 'epId': ep}
        result = pair.run('hot_manga', role, work, cli, {'sha256': sha}, inputs)
        runs[role] = {'inputs': inputs, **result}
        if any(stage.get('category') in ('access_stop', 'anti_bot') for stage in result['stages']):
            break
    return {'cli': pin, 'node': subprocess.check_output(['node', '-v'], text=True).strip(), 'profile': pair.fixture.PROFILE, 'lockfile': build['packageLockSha256'], 'adapter': bridge, 'patches': patches, 'publication': {'index': index_url, 'sha256': digest(index), 'script': entry['url']}, 'runs': runs}


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='hot-review-') as stage:
        print(json.dumps(replay(Path(sys.argv[1]).resolve(), Path(stage)), indent=2))
