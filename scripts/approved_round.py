"""Bind a frozen patrol batch to successful production workflow runs before publication."""
import json
import os
import re
import subprocess

import publish_approved as release


def checked_run(url, workflow):
    prefix = f'https://github.com/{release.REPO}/actions/runs/'
    match = re.fullmatch(re.escape(prefix) + r'([1-9][0-9]*)', url)
    release.require(match, 'Unexpected run URL')
    run = release.api(f'repos/{release.REPO}/actions/runs/{match[1]}')
    release.require(run['html_url'] == url and run['path'] == '.github/workflows/' + workflow
                    and run['head_repository']['full_name'] == release.REPO
                    and run['head_branch'] == 'main' and run['status'] == 'completed'
                    and run['conclusion'] == 'success', 'Expected successful production run: ' + url)
    return run


def verify(commit, tag):
    release.require(re.fullmatch(r'[0-9a-f]{40}', commit) and re.fullmatch(r'rolling-[0-9a-f]{16}', tag),
                    'Invalid approval inputs')
    subprocess.run(['git', 'merge-base', '--is-ancestor', commit, 'HEAD'], check=True)
    if (commit, tag) == ('ec5e246bf6761997b446d4bef537f6f0bc2186f5', 'rolling-81e82523a37eff89'):
        return  # This historical snapshot predates the production patrol batch format.
    path = f'reports/batches/{tag}/manifest.json'
    manifest = json.loads(subprocess.check_output(['git', 'show', f'{commit}:{path}']))
    patrol = checked_run(manifest['runUrl'], 'patrol.yml')
    access = checked_run(manifest['accessRunUrl'], 'access.yml')
    release.require(patrol['event'] in ('push', 'schedule', 'workflow_dispatch')
                    and patrol['display_title'] == 'Vensrc VeneraX 巡检与订阅'
                    and patrol['run_attempt'] == int(manifest['runAttempt']), 'Patrol attempt differs')
    release.require(access['event'] in ('workflow_run', 'workflow_dispatch'), 'Unexpected access event')
    config = manifest['configCommit']
    release.require(re.fullmatch(r'[0-9a-f]{40}', config), 'Invalid patrol configuration commit')
    for older, newer in ((patrol['head_sha'], config), (config, commit)):
        subprocess.run(['git', 'merge-base', '--is-ancestor', older, newer], check=True)


if __name__ == '__main__':
    verify(os.environ['APPROVED_COMMIT'], os.environ['APPROVED_TAG'])
