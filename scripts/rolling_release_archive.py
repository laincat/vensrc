"""Retire superseded rolling releases in place, with byte backups and a Latest guard."""
import hashlib
import json
from pathlib import Path
import re


ROLLING = re.compile(r'rolling-[0-9a-f]{16}')


def public_rolling(releases):
    return {r['id']: r for r in releases if not r['draft'] and ROLLING.fullmatch(r['tag_name'])}


def asset_identity(release):
    return sorted((a['id'], a['name'], a['size'], a.get('digest')) for a in release['assets'])


def identity(release):
    return (release['id'], release['tag_name'], release['draft'], release['prerelease'],
            release.get('immutable'), release['target_commitish'], release['name'], release.get('body'),
            release.get('updated_at'), asset_identity(release))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def retire(repo, previous, latest, *, list_releases, api, gh, download, verify_latest, backup):
    """Only call after verification of the intended public snapshot. No tag or asset deletion."""
    current_id = latest['id']
    retired = {i: r for i, r in previous.items() if i != current_id}
    if not retired:
        return []
    prefix = f'repos/{repo}/releases'
    expected = {i: identity(r) for i, r in retired.items()}
    expected[current_id] = identity(latest)

    def unchanged():
        actual = {i: identity(r) for i, r in public_rolling(list_releases()).items()}
        require(actual == expected, 'Rolling releases changed during archival')
        require(identity(api(prefix + '/latest')) == expected[current_id], 'Latest changed during archival')

    unchanged()
    # Validate and back up every target before the first edit, to avoid a partially backed-up batch.
    refs = {}
    for key, record in retired.items():
        require(not record.get('immutable'), 'Cannot turn an immutable release into a draft')
        name = record['tag_name']
        subdir = backup / name
        subdir.mkdir(parents=True, exist_ok=True)
        ref = api(f'repos/{repo}/git/ref/tags/{name}')
        refs[key] = ref['object']['sha']
        records = {'release.json': record, 'tag-ref.json': ref}
        for asset in record['assets']:
            filename = asset['name']
            require(Path(filename).name == filename and filename not in records and '\\' not in filename,
                    'Invalid backup filename')
            data = download(f'https://github.com/{repo}/releases/download/{name}/{filename}')
            require(len(data) == asset['size'] and asset.get('digest') == 'sha256:' + hashlib.sha256(data).hexdigest(),
                    'Previous attachment backup differs: ' + name + '/' + filename)
            (subdir / filename).write_bytes(data)
        for filename, data in records.items():
            (subdir / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8')

    verify_latest()
    unchanged()
    changed = []
    try:
        for key, record in retired.items():
            unchanged()
            name = record['tag_name']
            path = f'{prefix}/{key}'
            result = json.loads(gh('api', '--method', 'PATCH', path, '-F', 'draft=true', '-f', 'make_latest=false'))
            require(result['id'] == key and result['draft'], 'GitHub did not confirm the draft transition')
            changed.append(key)
            candidate = api(path)
            require(candidate['draft'] and candidate['tag_name'] == name
                    and candidate['target_commitish'] == record['target_commitish']
                    and candidate['name'] == record['name'] and candidate.get('body') == record.get('body')
                    and asset_identity(candidate) == asset_identity(record), 'Draft did not retain the release and attachments')
            require(api(f'repos/{repo}/git/ref/tags/{name}')['object']['sha'] == refs[key], 'Tag changed during archival')
            del expected[key]
            unchanged()
            verify_latest()
    except Exception:
        for key in reversed(changed):
            original = retired[key]
            candidate = api(f'{prefix}/{key}')
            if (candidate['draft'] and candidate['tag_name'] == original['tag_name']
                    and asset_identity(candidate) == asset_identity(original)
                    and candidate.get('body') == original.get('body') and candidate['name'] == original['name']):
                gh('api', '--method', 'PATCH', f'{prefix}/{key}', '-F', 'draft=false', '-f', 'make_latest=false')
        raise
    return [retired[key]['tag_name'] for key in changed]
