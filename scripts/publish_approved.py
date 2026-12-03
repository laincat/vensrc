"""Publish a frozen approval, checking its exact delta against the previous release."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.request import Request, urlopen

REPO = 'laincat/vensrc'
COMMIT = '0a3f5c0d6c9f79a11d4838c2834f145a13ca6d4e'
BATCH = 'reports/batches/jm-original-1.9.4'
TAG = 'rolling-7fa5ce36435a0eeb'
PREVIOUS = 'rolling-d089cb8b3f4fb454'
PREVIOUS_INDEX_SHA = 'fe26ac74c255eb8289ef252e18e4ff9bf93cad1a1a7401fac13bc1eb5a976f16'
CANDIDATE = 'b57d52ab8aa927a11d143e7539a8115a4372a185'
AUTHOR_ROOT = 'https://raw.githubusercontent.com/BB-CHICKEN/venera-jm/5996229a5b7387c66082b19ba5dc5d4e0f3e1aef'
SCRIPT_SHA = 'fc26300c3e48c82eabb670c1a425d02a3e63c98b3ca8c6366a1b0dae5f6ca584'
ASSETS = {
    'index.json': (26, '7cebb10c70a4d87bac2dd1c00c126d94d1c9d2def62a575f74712e49eb675fb7'),
    'extended.json': (62, '45ee8aee7cad0a35392dfe7c9e98fe1057c3a7aba1598a2fd5ba05a7cada5c89'),
    'mods.json': (4, '5834ebffb08eca8caa90d400f56233d8d00d3420283fa12132190acaacf4d28f'),
}
MOD_KEYS = {'hot_manga', 'wnacg', 'private_myhl', 'hachiraw'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def gh(*args):
    return subprocess.check_output(['gh', *args])


def api(path):
    return json.loads(gh('api', path))


def download(url):
    with urlopen(Request(url, headers={'User-Agent': 'vensrc-release-check'}), timeout=45) as response:
        return response.read()


def verify(files):
    require(set(files) == set(ASSETS), 'Attachment set differs')
    keys = set()
    for name, (count, digest) in ASSETS.items():
        require(hashlib.sha256(files[name]).hexdigest() == digest, name + ' hash differs')
        rows = json.loads(files[name])
        members = {row['key'] for row in rows}
        require(len(rows) == len(members) == count and not members & keys, name + ' membership differs')
        keys.update(members)
        if name == 'mods.json':
            require(members == MOD_KEYS, 'Unexpected MOD keys')
    require(len(keys) == 92, 'Unexpected key count')
    checksums = ''.join(f'{ASSETS[n][1]}  {n}\n' for n in sorted(ASSETS))
    require(TAG == 'rolling-' + hashlib.sha256(checksums.encode()).hexdigest()[:16], 'Wrong tag')


def verify_delta(files):
    candidate, = json.loads(download(f'https://raw.githubusercontent.com/{REPO}/{CANDIDATE}/reports/candidates/BB-CHICKEN-jm-1.9.4.json'))
    script_url = AUTHOR_ROOT + '/recode-jm.js'
    author, = json.loads(download(AUTHOR_ROOT + '/index.json'))
    version = json.loads(download(AUTHOR_ROOT + '/version.json'))
    require(author['key'] == 'jm' and author['name'] == '禁漫天堂' and author['version'] == '1.9.4', 'Unexpected author identity')
    require(author['url'] in (script_url, 'https://github.com/BB-CHICKEN/venera-jm/releases/latest/download/recode-jm.js'), 'Unexpected author URL')
    require(version['version'] == author['version'] and author['description'] == version['notes'], 'Author text differs')
    require(candidate == {**author, 'url': script_url}, 'Author entry differs from approval')
    require(hashlib.sha256(download(script_url)).hexdigest() == SCRIPT_SHA, 'JM script differs')
    old_base = f'https://github.com/{REPO}/releases/download/{PREVIOUS}'
    old = download(old_base + '/index.json')
    require(hashlib.sha256(old).hexdigest() == PREVIOUS_INDEX_SHA, 'Previous main index differs')
    require(json.loads(files['index.json']) == json.loads(old) + [candidate], 'Delta must be exactly one JM row')
    for name in ('extended.json', 'mods.json'):
        require(files[name] == download(f'{old_base}/{name}'), f'Previous asset differs: {name}')


def stage(directory):
    base = f'https://raw.githubusercontent.com/{REPO}/{COMMIT}/{BATCH}'
    files = {name: download(f'{base}/{name}') for name in ASSETS}
    verify(files)
    verify_delta(files)
    for name, data in files.items():
        (directory / name).write_bytes(data)
    notes = download(base + '/release-notes.md').decode('utf8')
    notes += f'\n批准快照：[{COMMIT}](https://github.com/{REPO}/tree/{COMMIT}/{BATCH})\n'
    (directory / 'notes.md').write_text(notes, encoding='utf8')


def publish():
    require(os.environ['GITHUB_EVENT_NAME'] == 'workflow_dispatch' and
            os.environ['GITHUB_REF'] == 'refs/heads/main' and os.environ['GITHUB_REPOSITORY'] == REPO and
            os.environ['APPROVED_TAG'] == TAG and os.environ['APPROVED_COMMIT'] == COMMIT,
            'Requires the exact approved main dispatch')
    require(api('users/' + os.environ['GITHUB_ACTOR'])['type'] == 'User', 'Expected a user dispatch')
    prefix = f'repos/{REPO}/releases'
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        stage(directory)
        latest = api(prefix + '/latest')['tag_name']
        require(latest in (PREVIOUS, TAG), 'Latest changed since approval')
        pages = json.loads(gh('api', '--paginate', '--slurp', prefix))
        release = next((r for page in pages for r in page if r['tag_name'] == TAG), None)
        tags = subprocess.check_output(['git', 'ls-remote', '--tags', f'https://github.com/{REPO}.git',
                                        'refs/tags/' + TAG, 'refs/tags/' + TAG + '^{}'], text=True).splitlines()
        if tags:
            require(tags[-1].split()[0] == COMMIT, 'Tag already points to a different commit')
        if release is None:
            gh('release', 'create', TAG, '--repo', REPO, '--target', COMMIT, '--draft',
               '--title', 'Vensrc 最新订阅', '--notes-file', str(directory / 'notes.md'))
        if release is None or release['draft']:
            if release:
                require(release['target_commitish'] == COMMIT, 'Existing draft target differs')
            gh('release', 'upload', TAG, '--repo', REPO, '--clobber', *[str(directory / n) for n in ASSETS])
        remote = directory / 'remote'
        gh('release', 'download', TAG, '--repo', REPO, '--dir', str(remote))
        verify({p.name: p.read_bytes() for p in remote.iterdir()})
        require(api(prefix + '/latest')['tag_name'] == latest, 'Concurrent release change')
        gh('release', 'edit', TAG, '--repo', REPO, '--draft=false', '--latest', '--notes-file', str(directory / 'notes.md'))
        latest = api(prefix + '/latest')
        require(latest['tag_name'] == TAG and not latest['draft'] and set(a['name'] for a in latest['assets']) == set(ASSETS), 'Latest assets differ')
        require(api(f'repos/{REPO}/commits/{TAG}')['sha'] == COMMIT, 'Tag commit differs')
        public = {n: download(f'https://github.com/{REPO}/releases/latest/download/{n}') for n in ASSETS}
        verify(public)
        verify_delta(public)
        print(f'Verified {latest["html_url"]}, commit {COMMIT}, 26/62/4, 92 unique keys.')


if __name__ == '__main__':
    publish()
