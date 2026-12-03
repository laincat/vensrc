"""Installed VeneraX review on an ephemeral GitHub-hosted Windows desktop."""
import functools
import hashlib
import http.server
import json
import os
from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import threading
import time
import urllib.request

PIN = '896f1ec3cf292c81aea6b99c330fdd93fe60a675'
RAW = 'https://raw.githubusercontent.com/laincat/vensrc/'
SOURCES = {
    'hot_manga': ('热辣漫画', '1.0.1', '1.0.2', '1c490abf4721628bc3eb0533995de47ee03f2887',
                  '519ec86d7ad3215c4f0db55c10fa6724ec6c99a100870907131cd54f7923be16',
                  '26d00d38f6fe285e3faab89cb1913c5de2c94603458a28725a19a2c98623c322',
                  'index', 'huoyingrenzhetedian', 29663848),
    'wnacg': ('紳士漫畫', '1.4.2', '1.4.3', '8c827da3230406c2f6b70aacb0e93a628efbf699',
              '86df16976e3db28bedb3aed5ef14b8e79b9116dd8e2f7389207d48ed998c8212',
              'a3690d739a73893c506269da8260b91614fec5485565ffe875daaf74241c2b21',
              'extended', '397513', 823512256),
}
INSTALLER = 'https://github.com/Kyosee/VeneraX/releases/download/v2.3.6/VeneraX-2.3.6-windows-installer.exe'
EVIDENCE = Path('ui-evidence')
MARK = 'venerax-review-synthetic-only'


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf8')


def download(url, digest):
    with urllib.request.urlopen(url, timeout=90) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Digest mismatch for {url}')
    return data


def seed(profile, catalogs, base):
    scripts = profile / 'comic_source'
    scripts.mkdir(parents=True)
    entries = {name: [] for name in ('index', 'extended', 'MOD')}
    manifest = Path(__file__).resolve().parents[2] / 'subscriptions' / 'mods.json'
    manifest_bytes = manifest.read_bytes()
    entries['MOD'] = json.loads(manifest_bytes)
    mods = {entry['key']: entry for entry in entries['MOD']}
    origins, provenance = {}, {}
    with closing(sqlite3.connect(profile / 'history.db')) as history, closing(sqlite3.connect(profile / 'local_favorite.db')) as shelf, history, shelf:
        history.execute('CREATE TABLE history (id TEXT,title TEXT,subtitle TEXT,cover TEXT,time INT,type INT,ep INT,page INT,readEpisode TEXT,max_page INT,chapter_group INT,hidden INT,PRIMARY KEY(id,type))')
        shelf.execute('CREATE TABLE Shelf (id TEXT,name TEXT,author TEXT,type INT,tags TEXT,cover_path TEXT,time TEXT,display_order INT,translated_tags TEXT,authors TEXT,comic_status TEXT,update_time_meta TEXT,extra_meta TEXT,PRIMARY KEY(id,type))')
        for key, (name, old, new, pin, old_hash, new_hash, channel, book, kind) in SOURCES.items():
            history.execute('INSERT INTO history VALUES(?,?,?,?,?,?,?,?,?,?,?,?)', (book,key,'','',1700000000,kind,1,7,'1',20,0,0))
            shelf.execute('INSERT INTO Shelf VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)', (book,key,'',kind,'','','2024-01-01',0,'','[]','','','{}'))
            mod = mods[key]
            if (mod['url'] != f'{RAW}{PIN}/sources/{key}.js' or mod['version'] != new or
                    not isinstance(mod.get('description'), str) or not mod['description'].strip()):
                raise ValueError(f'Unexpected MOD catalog entry for {key}')
            download(mod['url'], new_hash)
            url = f'{RAW}{pin}/sources/{key}.js'
            (scripts / f'{key}.js').write_bytes(download(url, old_hash))
            entries[channel].append(dict(name=name, key=key, version=old, fileName=key+'.js', url=url))
            marker = {'reviewMarker': MARK}
            if key == 'wnacg':
                marker['account'] = 'ok'  # Local UI login flag only. No account or cookies.
            dump(scripts / f'{key}.data', marker)
            origins[key] = channel
            provenance[key] = dict(originId=channel, updateLibraryId=channel, libraryIds=[channel])
    libraries = []
    for i, (name, rows) in enumerate(entries.items()):
        if name == 'MOD':
            (catalogs / 'MOD.json').write_bytes(manifest_bytes)
        else:
            dump(catalogs / f'{name}.json', rows)
        libraries.append(dict(id=name, name=f'Review {name}', enabled=True, priority=i, url=f'{base}/{name}.json'))
    dump(profile / 'appdata.json', dict(settings=dict(comicSourceLibraries=libraries, comicSourceOrigins=origins,
         comicSourceProvenance=provenance, comicSourceLibrariesMigrated=True, checkUpdateOnStart=False, minimizeToTray=False), searchHistory=[]))
    dump(profile / 'implicitData.json', dict(favoriteFolder=dict(name='Shelf',isNetwork=False)))
    dump(EVIDENCE / 'readonly-loopback-catalogs.json', entries)
    return mods


def checkpoint(profile, label, states):
    config = json.loads((profile / 'appdata.json').read_text(encoding='utf8'))['settings']
    results = {}
    for key, state in states.items():
        _, _, _, _, old_hash, new_hash, channel, book, kind = SOURCES[key]
        scripts = profile / 'comic_source'
        digest = hashlib.sha256((scripts / f'{key}.js').read_bytes()).hexdigest()
        path = scripts / f'{key}.data'
        data = json.loads(path.read_text(encoding='utf8')) if path.exists() else {}
        origin = config['comicSourceProvenance'][key]
        with closing(sqlite3.connect((profile / 'history.db').as_uri()+'?mode=ro', uri=True)) as db:
            reading = db.execute('SELECT ep,page FROM history WHERE id=? AND type=?',(book,kind)).fetchall()
        with closing(sqlite3.connect((profile / 'local_favorite.db').as_uri()+'?mode=ro', uri=True)) as db:
            saved = db.execute('SELECT name FROM Shelf WHERE id=? AND type=?',(book,kind)).fetchall()
        expected_lib = 'MOD' if state == 'new' else channel
        marker = data.get('reviewMarker') == MARK
        login = data.get('account') == 'ok'
        passed = (reading == [(1,7)] and saved == [(key,)] and marker == (state == 'seed') and
                  login == (key == 'wnacg' and state == 'seed') and origin['originId'] == expected_lib and
                  origin['updateLibraryId'] == expected_lib and digest == (new_hash if state == 'new' else old_hash))
        results[key] = dict(passed=passed, sha256=digest, origin=origin, book=book, type=kind, history=reading,
                            Shelf=saved, syntheticMarker=marker, syntheticLoginFlag=login)
    dump(EVIDENCE / f'{label}.json', results)
    if not all(row['passed'] for row in results.values()):
        raise AssertionError(label)


def run():
    if (os.name != 'nt' or os.getenv('GITHUB_ACTIONS') != 'true' or os.getenv('REVIEW_RUNNER_ENVIRONMENT') != 'github-hosted'
            or os.getenv('GITHUB_REF') != 'refs/heads/review/mods-first'):
        raise RuntimeError('Requires review/mods-first on GitHub-hosted Windows')
    import psutil
    from pywinauto import Desktop
    EVIDENCE.mkdir()
    work = Path(tempfile.mkdtemp(dir=os.environ['RUNNER_TEMP']))
    installer = work / 'setup.exe'
    installer.write_bytes(download(INSTALLER, '5b262f1c759c21bb2c4f354d9b130e0748529045f0d8b7f594fdffe3cf2567c9'))
    dest = work / 'installed'
    exe = dest / 'venera.exe'
    catalogs = work / 'catalogs'
    catalogs.mkdir()
    server = http.server.ThreadingHTTPServer(('127.0.0.1',0), functools.partial(http.server.SimpleHTTPRequestHandler,directory=catalogs))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    profile = Path(os.environ['APPDATA']) / 'io.github.kyosee' / 'venera'
    if profile.exists():
        raise RuntimeError('Expected a fresh runner profile')
    mods = seed(profile,catalogs,f'http://127.0.0.1:{server.server_port}')
    subprocess.run([installer, '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/CURRENTUSER', f'/DIR={dest}'], check=True)
    states = dict.fromkeys(SOURCES,'seed')
    desktop = Desktop(backend='uia')

    def launch():
        nonlocal proc
        # The Inno installer can launch the app itself. A second invocation
        # forwards to the first instance and exits without owning a window.
        matches = [p for p in psutil.process_iter(['exe']) if p.info['exe'] and Path(p.info['exe']) == exe]
        proc = matches[0] if matches else psutil.Popen([exe], cwd=dest, stdout=open(work/'stdout.log','ab'), stderr=open(work/'stderr.log','ab'))
        deadline = time.monotonic()+50
        while proc.is_running() and time.monotonic()<deadline:
            windows = desktop.windows(process=proc.pid, visible_only=True)
            windows = [w for w in windows if w.window_text() == 'VeneraX']
            if len(windows) == 1:
                window = windows[0]
                window.maximize()
                return window
            time.sleep(.5)
        for name in ('stdout.log','stderr.log'):
            if (work/name).exists():
                (EVIDENCE/name).write_bytes((work/name).read_bytes()[-8000:])
        raise RuntimeError(f'No installed app window for PID {proc.pid}, running={proc.is_running()}, sessions={subprocess.getoutput("query session")}')

    def capture(label):
        window.capture_as_image().save(EVIDENCE / f'{label}.png')
        strings = [e.window_text() for e in window.descendants() if e.is_visible() and e.window_text()]
        dump(EVIDENCE / f'{label}-controls.json', strings)
        return strings

    observations = []

    def observe(label, surface, key, expected):
        strings = capture(label)
        text = '\n'.join(strings)
        description = mods[key]['description']
        observations.append(dict(surface=surface, key=key, screenshot=f'{label}.png',
                                 observedStrings=strings, description=description,
                                 fullDescriptionInControls=description in text,
                                 expectedStrings=expected, passed=all(s in text for s in expected)))
        dump(EVIDENCE / 'description-surfaces.json', observations)
        if not observations[-1]['passed']:
            raise AssertionError(f'Missing rendered text on {label}')

    def find(text, near=None, timeout=15):
        deadline = time.monotonic()+timeout
        while time.monotonic()<deadline:
            options = [e for e in window.descendants() if text.casefold() in e.window_text().casefold().splitlines()
                       and e.is_visible() and e.rectangle().width()>0]
            if near is not None:
                options.sort(key=lambda e: abs(e.rectangle().mid_point().y-near))
            if options:
                return options[0]
            time.sleep(.4)
        raise RuntimeError(f'Visible window control missing: {text}')

    def click(text, **kwargs):
        find(text, **kwargs).click_input()
        time.sleep(.6)

    def switch_icon(row):
        # VeneraX merges the icon buttons into the source row's UIA label.
        # Match the branch icon from the real 2.3.6 window in run 47064242726.
        # Require its two upper squares and lower-right square in this row.
        image = window.capture_as_image().convert('L')
        bounds = row.rectangle()
        frame = window.rectangle()
        glyph = [0x7f07f,0x7f07f,0x73fe3,0x73fe3,0x73763,0x7f77f,0x7f77f,0x700,
                 0x700,0x77f,0x77f,0x763,0x7e3,0x3e3,0x7f,0x7f]
        pixels = image.load()
        band_left = image.width-150
        band_top = max(0,bounds.top-frame.top)
        lines = [int(''.join('1' if pixels[x,y]<175 else '0' for x in range(band_left,image.width)),2)
                 for y in range(band_top,min(image.height,bounds.bottom-frame.top))]
        matches = []
        for y in range(len(lines)-len(glyph)+1):
            for x in range(100):
                shift = 150-x-19
                distance = sum((mask ^ ((line >> shift) & 0x7ffff)).bit_count() for mask,line in zip(glyph,lines[y:]))
                if distance<32:
                    matches.append((distance,band_left+x+9,band_top+y+8))
        if not matches:
            raise RuntimeError(f'Cannot identify switch icon in {row.window_text()}')
        _,x,y = min(matches)
        window.click_input(coords=(x,y))

    def home_views(label):
        # Home and Favorites rail icons from run 47065067257 are at fixed
        # logical positions in the 1024-wide runner viewport. Verify each page.
        if window.capture_as_image().size != (1040,744):
            raise RuntimeError('Unexpected runner viewport for Home and Favorites navigation')
        window.click_input(coords=(44,171))
        find('Shelf')
        for key in SOURCES:
            find(key)
        capture(label+'-Shelf')
        window.click_input(coords=(44,129))
        for _ in range(6):
            try:
                click('History',timeout=1)
                break
            except RuntimeError:
                window.wheel_mouse_input(wheel_dist=5)
        find('Back')
        history_text = '\n'.join(e.window_text() for e in window.descendants())
        capture(label+'-history')
        if any(key not in history_text for key in SOURCES) or history_text.count('Page 7') < 2:
            raise RuntimeError('History did not render both page-7 rows')
        click('Back')

    def sources_page():
        # The home dashboard's Comic Source section can be below the fold.
        for _ in range(8):
            try:
                click('Comic Source',timeout=1)
                find('Check updates',timeout=3)
                return
            except RuntimeError:
                window.wheel_mouse_input(wheel_dist=-4)
        raise RuntimeError('Comic Source management page unavailable')

    proc = None
    window = None
    try:
        window = launch()
        find('History')
        capture('launch')
        home_views('seed')
        sources_page()
        click('Source Libraries')
        find('Review MOD')
        capture('source-libraries')
        click('Review MOD')
        for key in SOURCES:
            mod = mods[key]
            for attempt in range(8):
                try:
                    find(mod['name'], timeout=2)
                    break
                except RuntimeError:
                    if attempt == 7:
                        raise
                    window.wheel_mouse_input(wheel_dist=-2)
            observe(f'catalog-{key}', 'Review MOD catalog', key,
                    [mod['name'], mod['version'], mod['description']])
        click('Back')
        find('Review MOD')
        click('Back')
        click('Check updates')
        for phase in ('new','rollback'):
            for key,(name,old,new,_,_,_,channel,_,_) in SOURCES.items():
                title = name if phase=='new' else name+' · Vensrc MOD'
                row = find(title)
                capture(f'{phase}-{key}-before')
                checkpoint(profile,f'{phase}-{key}-before',states)
                switch_icon(row)
                target = 'MOD' if phase=='new' else channel
                find('Review '+target)
                version = new if phase == 'new' else old
                observe(f'{phase}-{key}-picker', 'Switch library picker', key,
                        ['Update from another library', 'Review '+target, f'127.0.0.1 · v{version}'])
                click('Review '+target)
                find('Switch source library')
                confirmation = '\n'.join(e.window_text() for e in window.descendants())
                if title not in confirmation or 'clears its login and local data' not in confirmation:
                    raise RuntimeError('Unexpected source switch confirmation')
                observe(f'{phase}-{key}-confirm', 'Switch confirmation', key,
                        [title, f'Review {target} (v{version})', 'clears its login and local data'])
                click('Confirm')
                find(name+' · Vensrc MOD' if phase=='new' else name,timeout=45)
                capture(f'{phase}-{key}-after')
                states[key] = phase
                checkpoint(profile,f'{phase}-{key}-after',states)
            window.close()
            proc.wait(timeout=20)
            window = launch()
            find('History')
            home_views(phase+'-reopened')
            sources_page()
            for key,(name,*_) in SOURCES.items():
                find(name+' · Vensrc MOD' if phase=='new' else name)
            capture(phase+'-reopened')
            checkpoint(profile,phase+'-reopened',states)
    except Exception as exc:
        dump(EVIDENCE/'blocker.json',dict(error=str(exc), completedStates=states))
        if window is not None and proc.is_running():
            capture('last-observed')
        raise
    finally:
        if proc is not None and proc.is_running():
            proc.terminate()
        server.shutdown()


if __name__ == '__main__':
    run()
