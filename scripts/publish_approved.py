"""Publish a frozen approval, checking its exact delta against the previous release."""
import hashlib
import json
import os
from pathlib import Path
import re
from datetime import datetime
from dataclasses import dataclass
import subprocess
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from rolling_release_archive import identity, retire
import subscription_lanes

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
MOD_KEYS = set(subscription_lanes.MOD_KEYS)
LEGACY_MOD_KEYS = set(subscription_lanes.LEGACY_MOD_KEYS)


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
            require(members == LEGACY_MOD_KEYS, 'Unexpected MOD keys')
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


def verify_mod_gaps(manifest, before, after):
    """Reject newly removed maintained MOD keys without a valid pinned exception."""
    entries = manifest.get('modGaps', [])
    require(isinstance(entries, list), 'Expected MOD gap list')
    declared = [subscription_lanes.validate_transient_mod_gap(gap) for gap in entries]
    require(len(set(declared)) == len(declared) and not set(declared) & after.keys(),
            'Duplicate MOD gap or declared key still present')
    removed = {key for key in MOD_KEYS & before.keys() - after.keys()
               if before[key][0] == 'mods.json'}
    require(removed <= set(declared), 'Undeclared MOD removal: ' + ', '.join(sorted(removed - set(declared))))


def mod_gap_note(manifest):
    """本批显式放行的 MOD 缺口：写进 Release 说明，谁缺席、什么类别、是否瞬时。"""
    gaps = manifest.get('modGaps') or []
    if not gaps:
        return ''
    parts = []
    for gap in gaps:
        categories = '、'.join(gap.get('categories') or []) or '未记录类别'
        parts.append(f"{gap['key']}（{categories}，{'瞬时' if gap.get('transient') else '非瞬时'}）")
    return '本批 MOD 缺：' + '；'.join(parts) + '\n'


def note_section(manifest):
    """本批说明：MOD 自己的说明（相对上游改了什么）跟着更新日志一起发出去。"""
    notes = [note.strip() for note in (manifest.get('notes') or [])
             if isinstance(note, str) and note.strip()]
    if not notes:
        return ''
    return '\n### 本批说明\n\n' + ''.join(f'- {note}\n' for note in notes)


def changelog(previous, current, *, previous_tag=PREVIOUS, tag=TAG, assets=ASSETS, reasons=None):
    def entries(files):
        return {row['key']: (name, row) for name, data in files.items() for row in json.loads(data)}

    before, after = entries(previous), entries(current)
    lines = [f'## 订阅更新日志（`{previous_tag}` → `{tag}`）', '']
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
        if reasons is not None:
            if old and new:
                labels = {'name': '名称', 'version': '版本', 'url': '脚本地址', 'description': '说明',
                          'minAppVersion': '最低客户端版本', 'fileName': '文件名',
                          'selfHosted': '自托管标记'}
                fields = [labels.get(field, field) for field in sorted(old[1].keys() | new[1].keys())
                          if field not in old[1] or field not in new[1] or old[1][field] != new[1][field]]
                if old[0] != new[0]:
                    fields.insert(0, '订阅归属')
                detail += '（' + '、'.join(fields) + '）'
            detail += '。原因：' + reasons[key]
        lines.append(f'- `{key}` {detail}')
    if len(lines) == 2:
        lines.append('本期订阅条目无变更。')
    lines += ['', '| 固定下载 | 条数 | SHA-256 |', '| --- | ---: | --- |']
    for name, (count, digest) in assets.items():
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


NAMES = ('index.json', 'extended.json', 'mods.json')
TAG_PATTERN = r'rolling-[0-9a-f]{16}'
COMMIT_PATTERN = r'[0-9a-f]{40}'


def pinned_file(commit, batch, name):
    return subprocess.check_output(['git', 'cat-file', 'blob', f'{commit}:{batch}/{name}'])


def ancestor(older, newer):
    subprocess.run(['git', 'merge-base', '--is-ancestor', older, newer], check=True)


def asset_specs(value):
    require(isinstance(value, dict) and set(value) == set(NAMES), 'Unexpected manifest asset set')
    result = {}
    for name in NAMES:
        count, digest = value[name]['count'], value[name]['sha256']
        require(type(count) is int and count >= 0 and re.fullmatch(r'[0-9a-f]{64}', digest),
                'Invalid manifest asset: ' + name)
        result[name] = (count, digest)
    return result


def frozen_rows(files, assets, tag, *, check_lanes=False):
    require(set(files) == set(assets), 'Attachment set differs')
    sums = ''.join(f'{assets[n][1]}  {n}\n' for n in sorted(assets))
    require(tag == 'rolling-' + hashlib.sha256(sums.encode()).hexdigest()[:16], 'Wrong content tag')
    entries = {}
    for name, (count, digest) in assets.items():
        require(hashlib.sha256(files[name]).hexdigest() == digest, name + ' hash differs')
        rows = json.loads(files[name])
        require(isinstance(rows, list) and len(rows) == count, name + ' count differs')
        for row in rows:
            key = row['key']
            require(isinstance(key, str) and key.strip() and key not in entries, 'Duplicate or empty key')
            entries[key] = (name, row)
            if check_lanes:
                source = f'https://raw.githubusercontent.com/{REPO}/'
                if name == 'mods.json':
                    require(re.fullmatch(re.escape(source) + COMMIT_PATTERN + '/sources/' +
                                         re.escape(key) + r'\.js', row['url']) and re.fullmatch(r'[\w.-]+', key),
                            'Invalid maintained MOD source: ' + key)
                else:
                    require(not row['url'].lower().startswith(source.lower()) and key not in MOD_KEYS,
                            'Maintained source outside MOD lane: ' + key)
    return entries


@dataclass
class FrozenBatch:
    previous_tag: str
    previous_assets: dict
    previous_files: dict
    assets: dict
    files: dict
    notes: str

    @classmethod
    def load(cls, tag, commit):
        batch = 'reports/batches/' + tag
        head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
        require(head == os.environ['GITHUB_SHA'], 'Checkout differs from dispatch')
        ancestor(commit, head)
        comparison = api(f'repos/{REPO}/compare/{commit}...main')
        require(comparison['merge_base_commit']['sha'] == commit, 'Approval is outside main history')
        # Compare Git trees, including the manifest. Read only data blobs from the approval.
        def tree(ref):
            return subprocess.check_output(['git', 'rev-parse', '--verify', f'{ref}:{batch}'])
        require(tree(commit) == tree(head), 'Reviewed batch changed in checkout')
        manifest = json.loads(pinned_file(commit, batch, 'manifest.json'))
        previous_tag, previous_commit = manifest['previousTag'], manifest['previousCommit']
        previous_batch = manifest['previousBatch']
        require(re.fullmatch(TAG_PATTERN, previous_tag) and previous_tag != tag and
                re.fullmatch(COMMIT_PATTERN, previous_commit) and
                re.fullmatch(r'reports/batches/[A-Za-z0-9_-][A-Za-z0-9_.-]*', previous_batch), 'Invalid previous snapshot')
        ancestor(previous_commit, commit)
        require(api(f'repos/{REPO}/commits/{previous_tag}')['sha'] == previous_commit, 'Previous tag target differs')
        previous_assets, assets = asset_specs(manifest['previousAssets']), asset_specs(manifest['assets'])
        previous = {name: pinned_file(previous_commit, previous_batch, name) for name in NAMES}
        files = {name: pinned_file(commit, batch, name) for name in NAMES}
        before = frozen_rows(previous, previous_assets, previous_tag)
        after = frozen_rows(files, assets, tag, check_lanes=True)
        verify_mod_gaps(manifest, before, after)
        for key, (name, _) in before.items():
            if name == 'mods.json' and key in after:
                require(after[key][0] == 'mods.json', 'Maintained key outside MOD lane: ' + key)
        changes = manifest['changes']
        require(isinstance(changes, list), 'Expected change list')
        reasons = {}
        for change in changes:
            key, reason = change['key'], change['reason']
            require(key not in reasons and isinstance(reason, str) and reason.strip(), 'Invalid change reason')
            reasons[key] = reason.strip()
        require(set(reasons) == {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)},
                'Approved changes differ from actual key delta')
        run, access = manifest['runUrl'], manifest['accessRunUrl']
        run_pattern = re.escape(f'https://github.com/{REPO}/actions/runs/') + r'[1-9][0-9]*'
        require(all(re.fullmatch(run_pattern, url) for url in (run, access)), 'Invalid run URL')
        checked = manifest['checkedAt']
        datetime.fromisoformat(checked.replace('Z', '+00:00'))
        notes = changelog(previous, files, previous_tag=previous_tag, tag=tag, assets=assets, reasons=reasons)
        notes += mod_gap_note(manifest)
        notes += note_section(manifest)
        notes += (f'\n核验时间：{checked} · [巡检记录]({run}) · [访问记录]({access})\n'
                  f'\n批准快照：[{commit}](https://github.com/{REPO}/tree/{commit}/{batch})\n')
        return cls(previous_tag, previous_assets, previous, assets, files, notes)


# latest/download 走 CDN，刚切换 Latest 时常见 1–2 分钟旧缓存；给足等待但不放宽判定。
PUBLIC_ATTEMPTS = 10


def verify_public_files(files):
    for name, expected in files.items():
        url = f'https://github.com/{REPO}/releases/latest/download/{name}'
        for attempt in range(PUBLIC_ATTEMPTS):
            try:
                if download(url) == expected:
                    break
            except HTTPError as exc:
                if exc.code not in (404, 408, 429, 500, 502, 503, 504) or attempt == PUBLIC_ATTEMPTS - 1:
                    raise
            except (TimeoutError, URLError):
                if attempt == PUBLIC_ATTEMPTS - 1:
                    raise
            require(attempt < PUBLIC_ATTEMPTS - 1, 'Public latest download differs: ' + name)
            time.sleep(min(5 * (attempt + 1), 15))


def verify_release_assets(record, assets):
    require(not record['draft'] and not record['prerelease'] and
            sorted((a['name'], a['digest']) for a in record['assets']) ==
            sorted((n, 'sha256:' + digest) for n, (_, digest) in assets.items()), 'Release attachments differ')


def publish():
    require(os.environ['GITHUB_EVENT_NAME'] == 'workflow_dispatch' and
            os.environ['GITHUB_REF'] == 'refs/heads/main' and os.environ['GITHUB_REPOSITORY'] == REPO,
            'Requires an approved main dispatch')
    tag, commit = os.environ['APPROVED_TAG'], os.environ['APPROVED_COMMIT']
    require(re.fullmatch(TAG_PATTERN, tag) and re.fullmatch(COMMIT_PATTERN, commit), 'Invalid approval inputs')
    require(api('users/' + os.environ['GITHUB_ACTOR'])['type'] == 'User', 'Expected a user dispatch')
    if tag == TAG:
        require(commit == COMMIT, 'Historical approval commit differs')
        batch = None
    else:
        batch = FrozenBatch.load(tag, commit)
    previous = batch.previous_tag if batch else PREVIOUS
    assets = batch.assets if batch else ASSETS
    legacy = {} if batch else LEGACY

    def check_latest():
        if not batch:
            return verify_latest()
        latest = api(prefix + '/latest')
        require(latest['tag_name'] == tag and api(f'repos/{REPO}/commits/{tag}')['sha'] == commit,
                'Latest tag differs')
        verify_release_assets(latest, assets)
        verify_public_files(batch.files)
        return latest

    prefix = f'repos/{REPO}/releases'
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        if batch:
            for name, data in batch.files.items():
                (directory / name).write_bytes(data)
            (directory / 'notes.md').write_text(batch.notes, encoding='utf8')
        else:
            stage(directory)
        prior_latest = api(prefix + '/latest')
        require(prior_latest['tag_name'] in (previous, tag), 'Latest changed since approval')
        releases = list_releases()
        require(any(identity(r) == identity(prior_latest) for r in releases), 'Latest inventory differs')
        if batch:
            verify_public_files(batch.previous_files if prior_latest['tag_name'] == previous else batch.files)
            for record in releases:
                if record['tag_name'] == previous:
                    verify_release_assets(record, batch.previous_assets)
        require(all(r['tag_name'] in (previous, tag) or legacy.get(r['id']) == r['tag_name']
                    for r in releases), 'Unexpected Release outside approved history')
        require(all(r['tag_name'] not in legacy.values() or legacy.get(r['id']) == r['tag_name']
                    for r in releases), 'Historical Release ID differs')
        require(len({r['tag_name'] for r in releases}) == len(releases), 'Duplicate Release tag')
        release = next((r for r in releases if r['tag_name'] == tag), None)
        refs = api(f'repos/{REPO}/git/matching-refs/tags/{tag}')
        if any(ref['ref'] == 'refs/tags/' + tag for ref in refs):
            require(api(f'repos/{REPO}/commits/{tag}')['sha'] == commit, 'Tag already points to a different commit')
        elif release and not release['draft']:
            raise ValueError('Existing public release tag is missing')
        if release is None:
            gh('release', 'create', tag, '--repo', REPO, '--target', commit, '--draft',
               '--title', 'Vensrc 最新订阅', '--notes-file', str(directory / 'notes.md'))
        if release is None or release['draft']:
            if release:
                require(release['target_commitish'] == commit, 'Existing draft target differs')
            gh('release', 'upload', tag, '--repo', REPO, '--clobber', *[str(directory / n) for n in assets])
        remote = directory / 'remote'
        gh('release', 'download', tag, '--repo', REPO, '--dir', str(remote))
        downloaded = {p.name: p.read_bytes() for p in remote.iterdir()}
        if batch:
            require(downloaded == batch.files, 'Candidate attachments differ')
        else:
            verify(downloaded)
        require(identity(api(prefix + '/latest')) == identity(prior_latest), 'Concurrent release change')
        candidates = [r for r in list_releases() if r['tag_name'] == tag]
        require(len(candidates) == 1 and (not release or candidates[0]['id'] == release['id']),
                'Candidate Release identity changed')
        notes = (directory / 'notes.md').read_text(encoding='utf8').strip()
        if prior_latest['tag_name'] != tag or (prior_latest.get('body') or '').strip() != notes:
            gh('release', 'edit', tag, '--repo', REPO, '--draft=false', '--latest', '--notes-file', str(directory / 'notes.md'))
        latest = check_latest()
        require(latest['id'] == candidates[0]['id'], 'Published Release ID differs')
        require(latest['body'].strip() == notes,
                'Published changelog differs')
        archived = retire(REPO, releases, latest, list_releases=list_releases, api=api, gh=gh,
                          verify_latest=check_latest)
        counts = '/'.join(str(count) for count, _ in assets.values())
        print(f'Verified {latest["html_url"]}, commit {commit}, {counts}, {sum(c for c, _ in assets.values())} unique keys.')
        print(f'Deleted superseded rolling releases: {", ".join(archived) or "none"}')


if __name__ == '__main__':
    publish()
