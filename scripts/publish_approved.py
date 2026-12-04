"""Publish a frozen approval, checking its exact delta against the previous release."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.request import Request, urlopen

from rolling_release_archive import identity, retire

# Old drafts verified against the four-release backup before the retention change.
LEGACY = {467665715: 'rolling-d4ca032832fcfdc9', 467673770: 'rolling-d089cb8b3f4fb454',
          467997174: 'rolling-7fa5ce36435a0eeb'}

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
    previous = {}
    for name in ASSETS:
        old = download(f'{old_base}/{name}')
        require(hashlib.sha256(old).hexdigest() == PREVIOUS_SHA[name], 'Previous asset differs: ' + name)
        require(json.loads(files[name]) == json.loads(old) + additions[name], 'Unapproved delta: ' + name)
        previous[name] = old
        if not additions[name]:
            require(files[name] == old, 'Unchanged asset bytes differ: ' + name)
    return previous


def changelog(previous, current):
    def entries(files):
        return {row['key']: (name, row) for name, data in files.items() for row in json.loads(data)}

    before, after = entries(previous), entries(current)
    lines = [f'## 订阅更新日志（`{PREVIOUS}` → `{TAG}`）', '']
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        if old == new:
            continue
        def label(entry):
            return f"{entry[0]} · {entry[1]['version']}"
        if old and new:
            detail = f'变更 {label(old)} → {label(new)}'
        elif new:
            detail = '新增 ' + label(new)
        else:
            detail = '移除 ' + label(old)
        lines.append(f'- `{key}` {detail}')
    if len(lines) == 2:
        lines.append('本期订阅条目无变更。')
    lines += ['', '| 固定下载 | 条数 | SHA-256 |', '| --- | ---: | --- |']
    for name, (count, digest) in ASSETS.items():
        lines.append(f'| [{name}](https://github.com/{REPO}/releases/latest/download/{name}) | {count} | `{digest}` |')
    return '\n'.join(lines) + '\n'


def stage(directory):
    base = f'https://raw.githubusercontent.com/{REPO}/{COMMIT}/{BATCH}'
    files = {name: download(f'{base}/{name}') for name in ASSETS}
    verify(files)
    previous = verify_delta(files)
    for name, data in files.items():
        (directory / name).write_bytes(data)
    notes = download(base + '/release-notes.md').decode('utf8')
    notes = notes.partition('| 下载 | 条数 | SHA-256 |')[0].rstrip() + '\n\n' + changelog(previous, files)
    notes += f'\n批准快照：[{COMMIT}](https://github.com/{REPO}/tree/{COMMIT}/{BATCH})\n'
    (directory / 'notes.md').write_text(notes, encoding='utf8')


def list_releases():
    pages = json.loads(gh('api', '--paginate', '--slurp', f'repos/{REPO}/releases'))
    return [record for page in pages for record in page]


def verify_latest():
    latest = api(f'repos/{REPO}/releases/latest')
    require(latest['tag_name'] == TAG and not latest['draft'] and set(a['name'] for a in latest['assets']) == set(ASSETS), 'Latest assets differ')
    require(len(latest['assets']) == len(ASSETS) and all(a['digest'] == 'sha256:' + ASSETS[a['name']][1]
            for a in latest['assets']), 'Latest attachment digests differ')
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
        prior_latest = api(prefix + '/latest')
        require(prior_latest['tag_name'] in (PREVIOUS, TAG), 'Latest changed since approval')
        releases = list_releases()
        require(all(r['tag_name'] in (PREVIOUS, TAG) or LEGACY.get(r['id']) == r['tag_name']
                    for r in releases), 'Unexpected Release outside approved history')
        require(all(r['tag_name'] not in LEGACY.values() or LEGACY.get(r['id']) == r['tag_name']
                    for r in releases), 'Historical Release ID differs')
        require(len({r['tag_name'] for r in releases}) == len(releases), 'Duplicate Release tag')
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
        require(identity(api(prefix + '/latest')) == identity(prior_latest), 'Concurrent release change')
        candidates = [r for r in list_releases() if r['tag_name'] == TAG]
        require(len(candidates) == 1 and (not release or candidates[0]['id'] == release['id']),
                'Candidate Release identity changed')
        gh('release', 'edit', TAG, '--repo', REPO, '--draft=false', '--latest', '--notes-file', str(directory / 'notes.md'))
        latest = verify_latest()
        require(latest['id'] == candidates[0]['id'], 'Published Release ID differs')
        require(latest['body'].strip() == (directory / 'notes.md').read_text(encoding='utf8').strip(),
                'Published changelog differs')
        archived = retire(REPO, releases, latest, list_releases=list_releases, api=api, gh=gh,
                          verify_latest=verify_latest)
        print(f'Verified {latest["html_url"]}, commit {COMMIT}, 28/64/4, 96 unique keys.')
        print(f'Deleted superseded rolling releases: {", ".join(archived) or "none"}')


if __name__ == '__main__':
    publish()
