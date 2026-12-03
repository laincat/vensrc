"""Windows: python native_test.py <extracted VeneraX 2.3.6 release directory>. Requires Pillow."""
import ctypes as C
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import urllib.request
from urllib.parse import urlsplit
from PIL import Image

HERE = Path(__file__).resolve().parent
BASE = 'https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/a59bdea5b75b00f3770c2b831ef830aac05cc67e/terrahistoricus.js'
ORIGIN = 'https://comic.hypergryph.com'
PAGE = '/api/comic/3114/episode/1565/page?pageNum=1'
PATHS = {PAGE, '/api/comic/3114/episode/1565', '/api/comic/3114',
         '/api/comic?topicKey=terra-historicus', '/api/comic?topicKey=talos-ii-historicus'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


http = urllib.request.build_opener(Direct)


def get(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    with http.open(request, timeout=25) as response:
        assert response.status == 200 and not response.headers.get('cf-mitigated')
        return response.read()


def run(dll, init, code, candidate):
    ptr, integer, string = C.c_void_p, C.c_int, C.c_char_p

    def bind(name, result, *args):
        fn = getattr(dll, name)
        fn.restype, fn.argtypes = result, args
        return fn

    # QuickJS reports even immediately caught rejections through the native host channel.
    channel = C.CFUNCTYPE(ptr, ptr, C.c_size_t, ptr)(lambda ctx, kind, args: None)
    rt = bind('jsNewRuntime', ptr, ptr, C.c_int64)(channel, 5000)
    ctx = bind('jsNewContext', ptr, ptr)(rt)
    free = bind('jsFreeValue', None, ptr, ptr, integer)
    job = bind('jsExecutePendingJob', integer, ptr)

    def evaluate(text):
        data = text.encode() if isinstance(text, str) else text
        value = bind('jsEval', ptr, ptr, string, C.c_size_t, string, integer)(ctx, data, len(data), b'review.js', 0)
        error = bind('jsIsException', integer, ptr)(value)
        if error:
            free(ctx, value, 1)
            value = bind('jsGetException', ptr, ptr)(ctx)
        raw = bind('jsToCString', ptr, ptr, ptr)(ctx, value)
        result = C.string_at(raw).decode()
        bind('jsFreeCString', None, ptr, ptr)(ctx, raw)
        free(ctx, value, 1)
        if error:
            raise RuntimeError(result)
        return result

    try:
        evaluate(init)
        evaluate(code)
        evaluate((HERE / 'native_cases.js').read_bytes())
        evaluate('var pending=[], done, failure; exercise(' + json.dumps(candidate) + ').then(v=>done=v,e=>failure=String(e))')
        calls = []
        for _ in range(1000):
            status = job(rt)
            assert status >= 0
            path = json.loads(evaluate('JSON.stringify(pending[0]?.path ?? null)'))
            if path:
                assert path in PATHS
                body = get(ORIGIN + path, {'Referer': ORIGIN + '/', 'Accept': 'application/json'}).decode()
                assert json.loads(body)['code'] == 0
                calls.append(path)
                evaluate('pending.shift().resolve(' + json.dumps({'status': 200, 'headers': {}, 'body': body}) + ')')
            elif status == 0:
                break
        assert evaluate('String(failure)') == 'undefined', evaluate('String(failure)')
        result = json.loads(evaluate('JSON.stringify(done)'))
        cfg = result.pop('first')
        url = urlsplit(cfg['url'])
        assert url.scheme == 'https' and url.netloc == 'res01.hycdn.cn'
        assert cfg['headers'] == {'Referer': ORIGIN + '/'}
        image = get(cfg['url'], cfg['headers'])
        with Image.open(io.BytesIO(image)) as decoded:
            decoded.load()
            result.update(firstImage=[url.hostname, len(image), *decoded.size, digest(image)])
        images = result.pop('images')
        assert images == [ORIGIN + PAGE[:-1] + str(n + 1) for n in range(len(images))]
        result.update(pages=len(images), manifest=digest('\n'.join(images).encode()), calls=calls)
        return result
    finally:
        bind('jsFreeContext', None, ptr)(ctx)
        bind('jsFreeRuntime', None, ptr)(rt)


if __name__ == '__main__':
    release = Path(sys.argv[1]).resolve()
    library = release / 'flutter_qjs_plugin.dll'
    init = (release / 'data/flutter_assets/assets/init.js').read_bytes()
    assert digest(library.read_bytes()) == 'f8590ab13072a6139a55d7066233c68a611a8317231d2ebc0042ad07d31b2f41'
    assert digest(init) == '695ae894d90b82a990f427bb4f2be82d0d7cc05f59fa909fc25ea3260c603961'
    base = get(BASE)
    assert digest(base) == '0d3210279f763ccd5869fd833adef4b35227d2ebefabe3a8049e642382d972a7'
    with os.add_dll_directory(str(release)):
        dll = C.CDLL(str(library))
        results = [run(dll, init, code, candidate) for code, candidate in
                   [(base, False), ((HERE / 'terrahistoricus.js').read_bytes(), True)]]
    for field in ['title', 'chapters', 'pages', 'manifest', 'firstImage']:
        assert results[0][field] == results[1][field], field
    print(json.dumps(results, ensure_ascii=False, indent=2))
