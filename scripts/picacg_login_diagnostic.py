"""Optional three-field receipt for the exact reviewed Picacg password login."""
import json
from pathlib import Path

DIGEST = 'a404719b7f3f338911dd0a8a77a73fc50c6aa22048cf6458413f7b5a5a9d152b'
SOURCE_URL = 'https://raw.githubusercontent.com/venera-app/venera-configs/a04e05591f7832f7166d6660546613c114d6738a/picacg.js'
CATEGORIES = ('unknown', 'no_response', 'unverified_response', 'http_denied',
              'unexpected_status', 'non_json', 'missing_token')


def instrument(observer):
    """Leave the existing fetch, response reconstruction and error policy untouched."""
    anchors = {
        '        const body = Buffer.concat(chunks);': '''        const body = Buffer.concat(chunks);
        try { observePicacgLogin(emit, stage, method, url, response, body); } catch {}''',
        '      } catch (error) {\n        const category = controller.signal.aborted': '''      } catch (error) {
        try { observePicacgLogin(emit, stage, method, url, null, null); } catch {}
        const category = controller.signal.aborted''',
    }
    for old, new in anchors.items():
        if observer.count(old) != 1:
            raise ValueError('Picacg login observation anchor changed')
        observer = observer.replace(old, new)
    return observer + '\n' + Path(__file__).with_name('picacg_login_observation.js.inc').read_text(encoding='utf8')


def eligible(item, site, profile):
    return (item['key'] == site['key'] == 'picacg' and item['id'] == item['sha256'] == site.get('buildId') == DIGEST
            and item['url'] == SOURCE_URL and item['version'] == '1.0.6' and item['sample'] == {'keyword': '火影'}
            and site.get('loginReviewed') is True and site.get('authMode', 'password') == 'password'
            and profile == 'venerax')


def login_stage(record):
    source = record['source']
    if (record['id'] != DIGEST or record['runtimeProfile'] != 'venerax' or record['inputs'] != {'keyword': '火影'}
            or source['key'] != 'picacg' or source.get('sourceSha256') != DIGEST or source.get('version') != '1.0.6'):
        return None
    stages = [s for s in source['stages'] if s['path'] == 'account.login']
    return stages[0] if len(stages) == 1 and stages[0]['status'] in ('passed', 'failed') else None


def clean(value):
    status = value.get('httpStatus')
    token = value.get('tokenPresent')
    category = value.get('errorCategory', 'unknown')
    if category not in CATEGORIES and not (category is None and status == 200 and token is True):
        category = 'unknown'
    return {'httpStatus': status if type(status) is int and 100 <= status <= 599 else None,
            'tokenPresent': token if type(token) is bool else None,
            'errorCategory': category}


def from_trace(record, trace_path):
    login = login_stage(record)
    if not login or not login.get('id') or not trace_path.is_file():
        return None
    active = False
    observations = []
    try:
        with trace_path.open(encoding='utf-8') as stream:
            for line in stream:
                event = json.loads(line)
                if event.get('event') == 'trace.truncated':
                    break
                if event.get('kind') == 'stage.start':
                    active = event.get('id') == login['id'] and event.get('path') == 'account.login'
                elif active and event.get('kind') == 'trace' and event.get('event') == 'login.diagnostic' and event.get('stage') == 'account.login':
                    # The CLI redactor masks keys containing 'token'. The private observation only has a boolean 'present'.
                    observations.append(clean({'httpStatus': event.get('httpStatus'), 'tokenPresent': event.get('present'),
                                               'errorCategory': event.get('category', 'unknown')}))
                elif active and event.get('kind') == 'stage.result':
                    result = event.get('result', {})
                    if result.get('id') == login['id'] and result.get('path') == 'account.login' and result.get('status') == login['status']:
                        if len(observations) == 1:
                            return observations[0]
                    break
    except (OSError, ValueError, AttributeError):
        return None
    return {'httpStatus': None, 'tokenPresent': None, 'errorCategory': 'unknown'}
