import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import test from 'node:test';

test('fixed strip reads through the VeneraX bootstrap with fixture-only HTTP', async t => {
    const bridge = pathToFileURL(path.resolve(process.env.VENERA_PATROL_DIR, 'client_bridge.mjs'));
    const require = createRequire(bridge);
    process.env.VENERA_CLIENT_PROFILE = 'venerax';
    const data = await mkdtemp(path.join(tmpdir(), 'xkcd-x-'));
    process.env.VENERA_RUNTIME_DATA_DIR = data;
    t.after(() => rm(data, { recursive: true, force: true }));
    const { default: runtime } = await import(pathToFileURL(require.resolve('venera-runtime')));
    const { runtimeImages } = await import(pathToFileURL(require.resolve('venera-runtime/platform')));
    const { installClientProfile } = await import(bridge);
    const globals = runtime.createVeneraRuntime();
    const imageUrl = 'https://xkcd.tw/fixture.png';
    const row = { id: 3314, title: 'Fixture', img_url: imageUrl };
    globals.Network = {
        sendRequest: async (method, url) => {
            assert.equal(method, 'GET');
            assert.equal(url, 'https://xkcd.tw/api/strips.json');
            return { status: 200, headers: {}, body: JSON.stringify({ 3314: row }) };
        },
        fetchBytes: async (method, url) => {
            assert.equal(method, 'GET');
            assert.equal(url, imageUrl);
            const png = 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAYAAABytg0kAAAACXBIWXMAAAPoAAAD6AG1e1JrAAAAC0lEQVQImWNgQAcAABIAAW/6Y7cAAAAASUVORK5CYII=';
            return { status: 200, headers: {}, body: Buffer.from(png, 'base64') };
        },
    };
    const profile = await installClientProfile(globals, runtime, runtimeImages);
    assert.equal(profile.commit, 'a4e20b9f14061fd333e89ca31c6458571e7a7e00');
    const code = await readFile(new URL('./xkcd.js', import.meta.url), 'utf8');
    const source = runtime.loadVeneraConfigBySourceCode(code, globals, false);
    globals.__clientSourceLoaded(source);
    const id = source.comic.link.linkToId('https://xkcd.tw/3314');
    assert.equal(id, '3314');
    const detail = await source.comic.loadInfo(id);
    assert.deepEqual(Object.keys(detail.chapters), ['strip']);
    const chapter = await source.comic.loadEp(id, 'strip');
    assert.deepEqual(chapter.images, [imageUrl]);
    const response = await globals.Network.fetchBytes('GET', chapter.images[0]);
    const image = await runtimeImages.decode(response.body);
    assert.deepEqual([image.width, image.height], [2, 2]);
});
