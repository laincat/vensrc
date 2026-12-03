"""Stage this patrol's release assets and record an independently checkable review."""

import os
from pathlib import Path
import subprocess
import sys
from urllib.error import URLError

import cloud_audit as audit
import release_index as release


def main(evidence):
    staged = evidence / 'staged'
    tag = release.stage(release.ROOT, staged, os.environ['GITHUB_REPOSITORY'], check_latest=True)
    (staged / 'release-notes.md').rename(evidence / 'release-notes.md')
    checksums = release.snapshot_checksums(staged)
    (evidence / 'SHA256SUMS').write_text(checksums, encoding='ascii', newline='\n')
    (evidence / 'content-tag.txt').write_text(tag + '\n', encoding='ascii')
    paths = [f'subscriptions/{name}' for name in release.ASSETS]
    for baseline in ('review', 'main'):
        commit = (evidence / f'{baseline}.sha').read_text().strip()
        with (evidence / f'{baseline}-to-staged.diff').open('wb') as patch:
            subprocess.run(['git', 'diff', '--no-color', '--no-ext-diff', commit, '--', *paths],
                           cwd=release.ROOT, stdout=patch, check=True)

    locks = {row['key']: row for row in audit.load(release.ROOT / 'data/sources.lock.json')}
    rows = []
    failures = []
    for name in release.ASSETS:
        for entry in audit.load(staged / name):
            url = entry['url']
            expected = locks[entry['key']]['sha256']
            row = {'asset': name, 'key': entry['key'], 'url': url, 'expectedSha256': expected}
            try:
                if not audit.pinned(url):
                    raise ValueError('source URL is not commit-pinned')
                row['actualSha256'] = audit.sha(audit.request(url))
                if row['actualSha256'] != expected:
                    raise ValueError('source hash mismatch')
            except (OSError, URLError, ValueError) as error:
                row['error'] = str(error)
                failures.append(entry['key'])
            rows.append(row)
            audit.save(evidence / 'source-readback.json', rows)
    if failures:
        raise ValueError('Source readback failed for ' + ', '.join(failures))
    print(f'{tag}\n{checksums}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
