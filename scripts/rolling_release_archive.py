"""Remove superseded Release records by ID. Git references are read-only."""


def identity(record):
    assets = sorted((a['id'], a['name'], a['size'], a['digest']) for a in record['assets'])
    return (record['id'], record['tag_name'], record['draft'], record['prerelease'],
            record['target_commitish'], record.get('immutable'), record.get('updated_at'),
            record.get('body'), assets)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def retire(repo, previous, latest, *, list_releases, api, gh, verify_latest):
    prefix = f'repos/{repo}/releases'
    expected = {r['id']: identity(r) for r in previous}
    current = latest['id']
    require(all(r['tag_name'] != latest['tag_name'] or r['id'] == current for r in previous),
            'Current tag changed Release ID')
    expected[current] = identity(latest)

    def guard():
        require({r['id']: identity(r) for r in list_releases()} == expected,
                'Release inventory changed')
        require(identity(api(prefix + '/latest')) == expected[current], 'Latest changed')

    require(identity(verify_latest()) == expected[current], 'Latest verification differs')
    guard()
    deleted = []
    for record in previous:
        key, tag = record['id'], record['tag_name']
        if key == current:
            continue
        require(tag != latest['tag_name'] and not record.get('immutable'), 'Protected Release')
        ref_path = f'repos/{repo}/git/ref/tags/{tag}'
        ref = api(ref_path)['object']
        path = f'{prefix}/{key}'
        require(identity(api(path)) == expected[key], 'Deletion target changed')
        guard()
        gh('api', '--method', 'DELETE', path)
        del expected[key]
        require(api(ref_path)['object'] == ref, 'Git tag changed')
        guard()
        deleted.append(f'{key} {tag}')
        print('Deleted superseded Release:', key, tag, flush=True)
    require(identity(verify_latest()) == expected[current], 'Final Latest verification differs')
    return deleted
