"""Installed VeneraX review on an ephemeral GitHub-hosted Windows desktop."""
import functools
import hashlib
import http.server
import json
import os
import re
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


MYHL_BOOK = 'https://tk.myhl03.sbs/2026/10/%e5%b0%8f%e4%b8%81ding%e3%80%8anikke-%e6%af%92%e8%9b%87%e3%80%8b/'
REPAIR_SAMPLES = {
    'hot_manga': ('热辣漫画 · Vensrc MOD', 'huoyingrenzhetedian', '09a0024c-e0fb-11e8-a1df-00163e0ca5bd', 29663848),
    'hachiraw': ('Hachiraw', '/manga-diner-raw/', '5119/1474625', 396621182),
    'private_myhl': ('魅影画廊（私人）', MYHL_BOOK, MYHL_BOOK, 987896974),
}
REPAIR_BUILDS = {}


def load_repairs():
    directory = Path(__file__).resolve().parent
    repairs = json.loads((directory / 'repair-pins.json').read_text(encoding='utf8'))
    previous = json.loads((directory.parent / 'PIN_COMPARE_FIVE.json').read_text(encoding='utf8'))['pairs']
    if not repairs or set(repairs) - REPAIR_SAMPLES.keys():
        raise ValueError('Expected verified repair keys in repair-pins.json')
    selected = {}
    # Complete the same-origin batch update before checkpointing library switches.
    for key in REPAIR_SAMPLES:
        if key not in repairs:
            continue
        new = repairs[key]
        name, book, episode, kind = REPAIR_SAMPLES[key]
        if key == 'hot_manga':
            old = dict(version='1.0.2', commit=PIN, path='sources/hot_manga.js', sha256=SOURCES[key][5])
            repository = 'laincat/vensrc'
        else:
            old = previous[key]['pins']['old']
            repository = previous[key]['repository']
        old_url = f"https://raw.githubusercontent.com/{repository}/{old['commit']}/{old['path']}"
        if (not re.fullmatch(r'https://raw\.githubusercontent\.com/[\w.-]+/[\w.-]+/[0-9a-f]{40}/[\w./-]+\.js', new['url'])
                or not re.fullmatch('[a-f0-9]{64}', new['sha256']) or new['sha256'] == old['sha256']
                or not all(isinstance(new[k], str) and new[k].strip() for k in ('name','version','fileName'))
                or new['fileName'] != new['url'].split('/')[-1]):
            raise ValueError(f'Invalid pinned repair for {key}')
        old_row = dict(key=key, name=name, version=old['version'], url=old_url, fileName=old['path'].split('/')[-1])
        new_row = {field: new[field] for field in ('name','version','fileName','url')}
        new_row.update(key=key, description=f'Verified repair fixture for {key}')
        REPAIR_BUILDS[key] = (old_row, new_row, episode)
        selected[key] = (name, old['version'], new['version'], old['commit'], old['sha256'], new['sha256'], 'MOD' if key == 'hot_manga' else 'extended', book, kind)
    SOURCES.clear()
    SOURCES.update(selected)


def installed_file(key):
    return REPAIR_BUILDS[key][0]['fileName'] if key in REPAIR_BUILDS else key+'.js'


def seed(profile, catalogs, base):
    scripts = profile / 'comic_source'
    scripts.mkdir(parents=True)
    entries = {name: [] for name in ('index', 'extended', 'MOD')}
    manifest = Path(__file__).resolve().parents[2] / 'subscriptions' / 'mods.json'
    manifest_bytes = manifest.read_bytes()
    if REPAIR_BUILDS:
        manifest_bytes = json.dumps([build[1] for build in REPAIR_BUILDS.values()], ensure_ascii=False).encode('utf8')
    entries['MOD'] = json.loads(manifest_bytes)
    mods = {entry['key']: entry for entry in entries['MOD']}
    origins, provenance = {}, {}
    with closing(sqlite3.connect(profile / 'history.db')) as history, closing(sqlite3.connect(profile / 'local_favorite.db')) as shelf, history, shelf:
        history.execute('CREATE TABLE history (id TEXT,title TEXT,subtitle TEXT,cover TEXT,time INT,type INT,ep INT,page INT,readEpisode TEXT,max_page INT,chapter_group INT,hidden INT,PRIMARY KEY(id,type))')
        shelf.execute('CREATE TABLE Shelf (id TEXT,name TEXT,author TEXT,type INT,tags TEXT,cover_path TEXT,time TEXT,display_order INT,translated_tags TEXT,authors TEXT,comic_status TEXT,update_time_meta TEXT,extra_meta TEXT,PRIMARY KEY(id,type))')
        if REPAIR_BUILDS:
            history.execute('CREATE TABLE image_favorites (id TEXT,title TEXT NOT NULL,sub_title TEXT,author TEXT,tags TEXT,translated_tags TEXT,time INT,max_page INT,source_key TEXT NOT NULL,image_favorites_ep TEXT NOT NULL,other TEXT NOT NULL,PRIMARY KEY(id,source_key))')
        for key, (name, old, new, pin, old_hash, new_hash, channel, book, kind) in SOURCES.items():
            history.execute('INSERT INTO history VALUES(?,?,?,?,?,?,?,?,?,?,?,?)', (book,key,'','',1700000000,kind,1,7,'1',20,0,0))
            shelf.execute('INSERT INTO Shelf VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)', (book,key,'',kind,'','','2024-01-01',0,'','[]','','','{}'))
            mod = mods[key]
            if (mod['url'] != (REPAIR_BUILDS[key][1]['url'] if REPAIR_BUILDS else f'{RAW}{PIN}/sources/{key}.js') or mod['version'] != new or
                    not isinstance(mod.get('description'), str) or not mod['description'].strip()):
                raise ValueError(f'Unexpected MOD catalog entry for {key}')
            download(mod['url'], new_hash)
            url = f'{RAW}{pin}/sources/{key}.js'
            old_row = dict(name=name, key=key, version=old, fileName=key+'.js', url=url)
            if REPAIR_BUILDS:
                old_row, _, episode = REPAIR_BUILDS[key]
                chapters = [dict(eid=episode, ep=1, epName=key, maxPage=20, imageFavorites=[dict(page=7, imageKey='')])]
                history.execute('INSERT INTO image_favorites VALUES(?,?,?,?,?,?,?,?,?,?,?)',
                                (book,key,'','','','',1700000000,20,key,json.dumps(chapters),'{}'))
            (scripts / installed_file(key)).write_bytes(download(old_row['url'], old_hash))
            if channel != 'MOD':
                entries[channel].append(old_row)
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
        digest = hashlib.sha256((scripts / installed_file(key)).read_bytes()).hexdigest()
        path = scripts / f'{key}.data'
        data = json.loads(path.read_text(encoding='utf8')) if path.exists() else {}
        origin = config['comicSourceProvenance'][key]
        with closing(sqlite3.connect((profile / 'history.db').as_uri()+'?mode=ro', uri=True)) as db:
            reading = db.execute('SELECT ep,page FROM history WHERE id=? AND type=?',(book,kind)).fetchall()
            episode_ids = []
            if REPAIR_BUILDS:
                rows = db.execute('SELECT image_favorites_ep FROM image_favorites WHERE id=? AND source_key=?',(book,key))
                episode_ids = [(chapter['eid'], chapter['ep'], page['page']) for (value,) in rows
                               for chapter in json.loads(value) for page in chapter['imageFavorites']]
        with closing(sqlite3.connect((profile / 'local_favorite.db').as_uri()+'?mode=ro', uri=True)) as db:
            saved = db.execute('SELECT name FROM Shelf WHERE id=? AND type=?',(book,kind)).fetchall()
        expected_lib = 'MOD' if state == 'new' else channel
        marker = data.get('reviewMarker') == MARK
        login = data.get('account') == 'ok'
        passed = (reading == [(1,7)] and saved == [(key,)] and marker == (state == 'seed' or channel == 'MOD') and
                  login == (key == 'wnacg' and state == 'seed') and origin['originId'] == expected_lib and
                  origin['updateLibraryId'] == expected_lib and digest == (new_hash if state == 'new' else old_hash))
        if REPAIR_BUILDS:
            passed = passed and episode_ids == [(REPAIR_BUILDS[key][2],1,7)]
        results[key] = dict(passed=passed, sha256=digest, origin=origin, book=book, type=kind, history=reading,
                            Shelf=saved, syntheticMarker=marker, syntheticLoginFlag=login)
        if REPAIR_BUILDS:
            build = REPAIR_BUILDS[key][int(state == 'new')]
            results[key].update(seededImageFavorite=episode_ids, installedFile=installed_file(key), pinnedCatalogEntry=build)
    dump(EVIDENCE / f'{label}.json', results)
    if not all(row['passed'] for row in results.values()):
        raise AssertionError(label)


def run():
    if (os.name != 'nt' or os.getenv('GITHUB_ACTIONS') != 'true' or os.getenv('REVIEW_RUNNER_ENVIRONMENT') != 'github-hosted'
            or os.getenv('GITHUB_REF') != 'refs/heads/review/mods-first'):
        raise RuntimeError('Requires review/mods-first on GitHub-hosted Windows')
    if os.getenv('REVIEW_SUITE') == 'repairs':
        load_repairs()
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

    def row_action(row, manual_update=False):
        # VeneraX merges the icon buttons into the source row's UIA label.
        # Match the branch icon from the real 2.3.6 window in run 47064242726.
        # Require its two upper squares and lower-right square in this row.
        image = window.capture_as_image().convert('L')
        bounds = row.rectangle()
        frame = window.rectangle()
        glyph = [0x7f07f,0x7f07f,0x73fe3,0x73fe3,0x73763,0x7f77f,0x7f77f,0x700,
                 0x700,0x77f,0x77f,0x763,0x7e3,0x3e3,0x7f,0x7f]
        if manual_update:
            glyph = [0x1fc2,0x3ff6,0x707e,0xc01e,0x1c23e,0x1867e,0x38600,0x38600,
                     0x38706,0x38186,0x180ce,0x1c00c,0xc01c,0xf038,0x7ff0,0x1fc0]
        pixels = image.load()
        band_left = image.width-200
        band_top = max(0,bounds.top-frame.top)
        lines = [int(''.join('1' if pixels[x,y]<175 else '0' for x in range(band_left,image.width)),2)
                 for y in range(band_top,min(image.height,bounds.bottom-frame.top))]
        matches = []
        for y in range(len(lines)-len(glyph)+1):
            for x in range(180):
                shift = 200-x-19
                distance = sum((mask ^ ((line >> shift) & 0x7ffff)).bit_count() for mask,line in zip(glyph,lines[y:]))
                if distance<32:
                    matches.append((distance,band_left+x+9,band_top+y+8))
        if not matches:
            raise RuntimeError(f'Cannot identify source action in {row.window_text()}')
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
        shelf_rows = capture(label+'-Shelf')
        window.click_input(coords=(44,129))
        for _ in range(6):
            try:
                click('History',timeout=1)
                break
            except RuntimeError:
                window.wheel_mouse_input(wheel_dist=5)
        find('Back')
        history_rows = capture(label+'-history')
        for key in SOURCES:
            source_name = mods[key]['name'] if states[key] == 'new' else SOURCES[key][0]
            for rows in (shelf_rows, history_rows):
                if not any(key in row.splitlines() and source_name in row.splitlines() and 'Page 7' in row for row in rows):
                    raise RuntimeError(f'Missing rendered {key} / {source_name} / Page 7 on {label}')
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
        if 'hot_manga' in REPAIR_BUILDS:
            find('Updates')
            hot = mods['hot_manga']
            observe('batch-offer', 'Same MOD library batch update', 'hot_manga', [f"{hot['name']}: {hot['version']}"])
            checkpoint(profile,'batch-before',states)
            click('Update')
        for phase in ('new','rollback'):
            for key,(name,old,new,_,_,_,channel,_,_) in SOURCES.items():
                title = name if phase=='new' else mods[key]['name']
                row = find(title)
                target = 'MOD' if phase=='new' else channel
                if channel == 'MOD':
                    if phase == 'rollback':
                        capture('same-library-rollback-before')
                        checkpoint(profile,'same-library-rollback-before',states)
                        rollback_rows = [REPAIR_BUILDS[key][0] if r['key'] == key else r for r in mods.values()]
                        dump(catalogs/'MOD.json', rollback_rows)
                        dump(EVIDENCE/'rollback-MOD-catalog.json', rollback_rows)
                        click('Check updates')
                        find('No updates')
                        row_action(find(title), manual_update=True)
                    deadline = time.monotonic() + 45
                    version = new if phase == 'new' else old
                    while time.monotonic() < deadline:
                        text = find(title).window_text()
                        if version in text.splitlines() and 'Review MOD' in text:
                            break
                        time.sleep(.4)
                    else:
                        raise RuntimeError(f'Missing installed {key} {version} from Review MOD')
                    states[key] = phase
                    capture(f'same-library-{phase}-{key}-after')
                    checkpoint(profile,f'same-library-{phase}-{key}-after',states)
                    continue
                capture(f'{phase}-{key}-before')
                checkpoint(profile,f'{phase}-{key}-before',states)
                row_action(row)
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
                expected_name = mods[key]['name'] if phase=='new' else name
                deadline = time.monotonic() + 45
                while time.monotonic() < deadline:
                    row_text = find(expected_name, timeout=45).window_text()
                    if version in row_text.splitlines() and f'From Review {target}' in row_text:
                        break
                    time.sleep(.4)
                else:
                    raise RuntimeError(f'Switch did not render {expected_name} {version} from Review {target}')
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
                find(mods[key]['name'] if phase=='new' else name)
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
