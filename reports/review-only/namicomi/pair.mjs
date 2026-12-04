import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const work = '73hLs8EN', episode = 'EiiT84c6', prefixed = 'ep_' + episode;
const keyword = '愛上我前未婚夫的祖父', titleUrl = 'https://namicomi.com/zh/title/' + work;
const live = process.argv.includes('--live');
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const bridge = pathToFileURL(path.resolve(process.env.VENERA_PATROL_DIR, 'client_bridge.mjs'));
const require = createRequire(bridge);
const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAYAAABytg0kAAAACXBIWXMAAAPoAAAD6AG1e1JrAAAAC0lEQVQImWNgQAcAABIAAW/6Y7cAAAAASUVORK5CYII=', 'base64');

function fixture(method, url, body, denied) {
    const lang = url.searchParams.get('translatedLanguages[]');
    const row = { id: work, attributes: { contentRating: 'safe', title: { 'zh-hant': keyword } } };
    switch (url.pathname) {
        case '/title/search':
            assert.equal(url.searchParams.get('title'), keyword);
            assert.ok(['zh-hant', 'zh-hans'].includes(url.searchParams.get('availableTranslatedLanguages[]')));
            return { data: [row], meta: { total: 1 } };
        case '/title/' + work: return { data: row };
        case '/chapter': {
            assert.equal(url.searchParams.get('titleId'), work);
            assert.ok(['zh-hant', 'zh-hans'].includes(lang));
            const ids = lang === 'zh-hant' ? [episode, 'Locked01'] : ['Simple01'];
            return { data: ids.map(id => ({ id, attributes: { translatedLanguage: lang } })), meta: { total: ids.length } };
        }
        case '/gating/check':
            assert.equal(method, 'POST');
            assert.deepEqual(JSON.parse(body).entities.map(e => e.entityId), [episode, 'Locked01', 'Simple01']);
            return { data: { attributes: { map: { [episode]: !denied, Simple01: !denied, Locked01: false } } } };
        case '/images/chapter/' + episode:
            assert.equal(url.searchParams.get('newQualities'), 'true');
            return { data: { baseUrl: 'https://uploads.namicomi.com', hash: '0123456789abcdef', source: [{ filename: 'first.png' }, { filename: 'second.png' }] } };
        default: throw Error('Unexpected fixture request');
    }
}

async function run(label, file) {
    const started = new Date().toISOString();
    const bytes = await readFile(file);
    if (label === 'base') assert.equal(digest(bytes), '58374211f1bd2fdc04b877d21ff487b104b09954bc23eddc91660af7c0ecfee4');
    const { default: runtime } = await import(pathToFileURL(require.resolve('venera-runtime')));
    const { runtimeImages } = await import(pathToFileURL(require.resolve('venera-runtime/platform')));
    const { installClientProfile } = await import(bridge);
    const globals = runtime.createVeneraRuntime();
    let requests = 0, denied = false;
    globals.Network = { sendRequest: async (method, address, headers, body) => {
        requests++;
        const url = new URL(address);
        assert.equal(url.origin, 'https://api.namicomi.com');
        if (!live) return { status: 200, headers: {}, body: JSON.stringify({ result: 'ok', ...fixture(method, url, body, denied) }) };
        const response = await fetch(url, { method, headers, body, redirect: 'error' });
        assert.equal(response.status, 200, 'Anonymous API request stopped');
        return { status: 200, headers: {}, body: await response.text() };
    } };
    const profile = await installClientProfile(globals, runtime, runtimeImages);
    assert.equal(profile.commit, 'a4e20b9f14061fd333e89ca31c6458571e7a7e00');
    const source = runtime.loadVeneraConfigBySourceCode(bytes.toString(), globals, false);
    globals.__clientSourceLoaded(source);
    assert.equal(source.key, 'namicomi');
    const imported = source.comic.link?.linkToId(titleUrl) ?? null;
    const candidate = label === 'candidate';
    assert.equal(imported, candidate ? work : null);
    if (candidate) {
        for (const url of [`https://www.namicomi.com/title/${work}/`, `https://namicomi.com/zh-hant/title/${work}/some-title?q=1#chapter`]) assert.equal(source.comic.link.linkToId(url), work);
        for (const url of ['https://other.example/zh/title/' + work, 'https://namicomi.com.evil.example/title/' + work, 'https://user@namicomi.com/title/' + work, 'https://namicomi.com:8080/title/' + work, titleUrl.replace('/zh/', '/foo/bar/'), titleUrl.replace('/title/', '/chapter/'), titleUrl + 'x', titleUrl.slice(0, -1), titleUrl + '/slug/extra', titleUrl + '%2Fextra', titleUrl + '\\extra', 'https://namicomi.com/about', 'ftp://namicomi.com/title/' + work]) assert.equal(source.comic.link.linkToId(url), null);
    }
    const results = await source.search.load(keyword, [], 1);
    assert.ok(results.comics.some(c => c.id === work));
    const detail = await source.comic.loadInfo(imported ?? work);
    assert.ok(Object.hasOwn(detail.chapters, prefixed), 'Fixed chapter unavailable to anonymous readers');
    if (!live) assert.deepEqual(Object.keys(detail.chapters), [prefixed, 'ep_Simple01']);
    const pages = (await source.comic.loadEp(work, prefixed)).images;
    assert.ok(pages.length);
    const before = requests;
    for (const id of ['EiiT84', 'ep_EiiT84c', 'EiiT84c60', 'ep_EiiT84c60000', 'ep_ep_' + episode, episode + '/', episode + '\n', null]) await assert.rejects(source.comic.loadEp(work, id));
    if (!candidate) await assert.rejects(source.comic.loadEp(work, episode));
    assert.equal(requests, before);
    if (candidate) assert.deepEqual((await source.comic.loadEp(imported, episode)).images, pages);
    const page = new URL(pages[0]);
    assert.equal(page.origin, 'https://uploads.namicomi.com');
    let sample = png;
    if (live) {
        const response = await fetch(page, { redirect: 'error' });
        assert.equal(response.status, 200, 'Anonymous page request stopped');
        sample = Buffer.from(await response.arrayBuffer());
    } else {
        assert.equal(page.pathname, '/chapter/EiiT84c6/0123456789abcdef/source/first.png');
        denied = true;
        await assert.rejects(source.comic.loadInfo(work), /遊客/);
    }
    const image = await runtimeImages.decode(sample);
    assert.ok(image.width > 0 && image.height > 0);
    const match = { searchIds: digest(JSON.stringify(results.comics.map(c => c.id))), chapterCount: Object.keys(detail.chapters).length, chapters: digest(JSON.stringify(Object.entries(detail.chapters))), pageCount: pages.length, orderedPages: digest(JSON.stringify(pages)), sampleBytes: sample.length, sampleSha256: digest(sample), width: image.width, height: image.height };
    return { label, started, finished: new Date().toISOString(), sourceSha256: digest(bytes), imported, bareAccepted: candidate, match };
}

process.env.VENERA_CLIENT_PROFILE = 'venerax';
const dir = await mkdtemp(path.join(tmpdir(), 'namicomi-pair-'));
try {
    const runs = [];
    for (const [label, file] of [['base', process.argv[2]], ['candidate', new URL('./namicomi.js', import.meta.url)]]) {
        process.env.VENERA_RUNTIME_DATA_DIR = path.join(dir, label);
        runs.push(await run(label, file));
    }
    assert.deepEqual(runs[0].match, runs[1].match);
    console.log(JSON.stringify({ live, work, prefixed, keyword, runs }, null, 2));
} finally {
    await rm(dir, { recursive: true, force: true });
}
