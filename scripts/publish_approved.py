"""Publish the explicitly approved snapshot from its verified patrol artifact."""
import hashlib
import io
import json
import os
import re
from pathlib import Path
import subprocess
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZipFile

REPO = 'laincat/vensrc'
COMMIT = '40a05023bb3d94ecaf498cba20991d442b54b640'
RUN = '47089568749'
ARTIFACT = '15711081733'
ZIP_SHA = 'be10ace2aff52c94b1bce22215cc2552a6a30adbe7729116f3c18f5b35e75705'
TAG = 'rolling-d089cb8b3f4fb454'
PREVIOUS = 'rolling-d4ca032832fcfdc9'
ASSETS = {
    'index.json': (25, 'fe26ac74c255eb8289ef252e18e4ff9bf93cad1a1a7401fac13bc1eb5a976f16'),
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
    require(len(keys) == 91, 'Unexpected key count')
    checksums = ''.join(f'{ASSETS[n][1]}  {n}\n' for n in sorted(ASSETS))
    require(TAG == 'rolling-' + hashlib.sha256(checksums.encode()).hexdigest()[:16], 'Wrong tag')


def stage(archive, directory):
    require(hashlib.sha256(archive).hexdigest() == ZIP_SHA, 'Patrol artifact hash differs')
    batch = f'reports/batches/{RUN}'
    with ZipFile(io.BytesIO(archive)) as z:
        files = {n: z.read('evidence/staged/' + n) for n in ASSETS}
        verify(files)
        for n, data in files.items():
            fixed = download(f'https://raw.githubusercontent.com/{REPO}/{COMMIT}/{batch}/{n}')
            require(fixed == data, 'Approved Git bytes differ: ' + n)
            (directory / n).write_bytes(data)
        notes = z.read('evidence/release-notes.md').decode()
    notes = notes.replace('发布后才清理旧版，最终只保留一个 Release。', '发布后保留上一标签供回退。')
    # Point the run-specific diagnostics to the artifact rather than a moving main report.
    artifact_url = f'https://github.com/{REPO}/actions/runs/{RUN}/artifacts/{ARTIFACT}'
    notes = re.sub(r'https://github\.com/laincat/vensrc/blob/main/(?:data|reports)/[^)\s]+', artifact_url, notes)
    notes += f'\n批准快照：[{COMMIT}](https://github.com/{REPO}/tree/{COMMIT}/{batch})\n'
    (directory / 'notes.md').write_text(notes, encoding='utf8')


def publish():
    require(os.environ['GITHUB_EVENT_NAME'] == 'workflow_dispatch' and
            os.environ['GITHUB_REF'] == 'refs/heads/main' and os.environ['GITHUB_REPOSITORY'] == REPO and
            os.environ['APPROVED_TAG'] == TAG and os.environ['APPROVED_COMMIT'] == COMMIT,
            'Requires the exact approved main dispatch')
    require(api('users/' + os.environ['GITHUB_ACTOR'])['type'] == 'User', 'Expected a user dispatch')
    prefix = f'repos/{REPO}/releases'
    archive = gh('api', f'repos/{REPO}/actions/artifacts/{ARTIFACT}/zip')
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        stage(archive, directory)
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
        verify({n: download(f'https://github.com/{REPO}/releases/latest/download/{n}') for n in ASSETS})
        print(f'Verified {latest["html_url"]}, commit {COMMIT}, 25/62/4, 91 unique keys.')


if __name__ == '__main__':
    publish()
