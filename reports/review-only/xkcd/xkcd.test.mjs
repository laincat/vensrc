import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import vm from 'node:vm';

const code = await readFile(new URL('./xkcd.js', import.meta.url), 'utf8');
const archive = { 3314: { id: 3314, title: 'Fixture', img_url: '/fixture.png' } };
const source = vm.runInNewContext(`${code}\nnew XkcdChineseSource()`, {
    ComicSource: class {},
    ComicDetails: class { constructor(fields) { Object.assign(this, fields); } },
    Network: { get: async url => {
        assert.equal(url, 'https://xkcd.tw/api/strips.json');
        return { status: 200, body: JSON.stringify(archive) };
    } },
});

test('import detail URL and open its stored strip', async () => {
    const { link, loadInfo, loadEp, idMatch } = source.comic;
    const detail = await loadInfo('3314');
    assert.equal(detail.url, 'https://xkcd.tw/3314');
    for (const url of [detail.url, 'http://www.xkcd.tw/3314/?via=test#strip']) {
        const id = link.linkToId(url);
        assert.equal(id, '3314');
        assert.match(id, new RegExp(idMatch));
        assert.deepEqual(Object.keys(detail.chapters), ['strip']);
        assert.deepEqual(Array.from((await loadEp(id, 'strip')).images), ['https://xkcd.tw/fixture.png']);
    }
});

test('reject unrelated origins and malformed strip paths', () => {
    for (const url of [null, 'ftp://xkcd.tw/3314', 'https://notxkcd.tw/3314',
        'https://xkcd.tw.evil.invalid/3314', 'https://user@xkcd.tw/3314',
        'https://fixture.invalid/?url=https://xkcd.tw/3314', 'https://xkcd.tw/archive/3314',
        'https://xkcd.tw/3314/extra', 'https://xkcd.tw/12345678901', 'https://xkcd.tw/']) {
        assert.equal(source.comic.link.linkToId(url), null);
    }
});
