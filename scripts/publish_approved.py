"""Publish a frozen approval, checking its exact delta against the previous release."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.request import Request, urlopen

from rolling_release_archive import public_rolling, retire

REPO = 'laincat/vensrc'
COMMIT = 'ec5e246bf6761997b446d4bef537f6f0bc2186f5'
BATCH = 'reports/batches/official-four-a04e055'
TAG = 'rolling-81e82523a37eff89'
PREVIOUS = 'rolling-7fa5ce36435a0eeb'
PREVIOUS_COMMIT = '0a3f5c0d6c9f79a11d4838c2834f145a13ca6d4e'
PREVIOUS_BATCH = 'reports/batches/jm-original-1.9.4'
PREVIOUS_SHA = {
    'index.json': '7cebb10c70a4d87bac2dd1c00c126d94d1c9d2def62a575f74712e49eb675fb7',
    'extended.json': '45ee8aee7cad0a35392dfe7c9e98fe1057c3a7aba1598a2fd5ba05a7cada5c89',
    'mods.json': '5834ebffb08eca8caa90d400f56233d8d00d3420283fa12132190acaacf4d28f',
}
ASSETS = {
    'index.json': (28, '4158d99ca33414038fc311b70f3498022f605b01fa7d88d76d968529adbbe0e3'),
    'extended.json': (64, 'fc3392600461b006a7198e7f169ed65e900ec1e3a921ce52bb85cec8901371a6'),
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
    require(len(keys) == sum(count for count, _ in ASSETS.values()), 'Unexpected key count')
    checksums = ''.join(f'{ASSETS[n][1]}  {n}\n' for n in sorted(ASSETS))
    require(TAG == 'rolling-' + hashlib.sha256(checksums.encode()).hexdigest()[:16], 'Wrong tag')


def verify_delta(files):
    from official_four import approved_rows
    evidence = download(f'https://raw.githubusercontent.com/{REPO}/{COMMIT}/{BATCH}/reading-evidence.json')
    additions = approved_rows(download, json.loads(evidence))
    old_base = f'https://raw.githubusercontent.com/{REPO}/{PREVIOUS_COMMIT}/{PREVIOUS_BATCH}'
    for name in ASSETS:
        old = download(f'{old_base}/{name}')
        require(hashlib.sha256(old).hexdigest() == PREVIOUS_SHA[name], 'Previous asset differs: ' + name)
        require(json.loads(files[name]) == json.loads(old) + additions[name], 'Unapproved delta: ' + name)
        if not additions[name]:
            require(files[name] == old, 'Unchanged asset bytes differ: ' + name)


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


def list_releases():
    pages = json.loads(gh('api', '--paginate', '--slurp', f'repos/{REPO}/releases'))
    return [record for page in pages for record in page]


def verify_latest():
    latest = api(f'repos/{REPO}/releases/latest')
    require(latest['tag_name'] == TAG and not latest['draft'] and set(a['name'] for a in latest['assets']) == set(ASSETS), 'Latest assets differ')
    require(api(f'repos/{REPO}/commits/{TAG}')['sha'] == COMMIT, 'Tag commit differs')
    public = {n: download(f'https://github.com/{REPO}/releases/latest/download/{n}') for n in ASSETS}
    verify(public)
    verify_delta(public)
    return latest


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
        releases = list_releases()
        previous = public_rolling(releases)
        release = next((r for r in releases if r['tag_name'] == TAG), None)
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
        latest = verify_latest()
        backup = Path(os.environ['RUNNER_TEMP']) / 'vensrc-rolling-backup'
        archived = retire(REPO, previous, latest, list_releases=list_releases, api=api, gh=gh,
                          download=download, verify_latest=verify_latest, backup=backup)
        print(f'Verified {latest["html_url"]}, commit {COMMIT}, 28/64/4, 96 unique keys.')
        print(f'Archived rolling releases as drafts: {", ".join(archived) or "none"}')


if __name__ == '__main__':
    publish()
