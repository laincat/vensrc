// Isolated callback comparison for the frozen Extended entry and the review file.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import vm from 'node:vm';

const baseUrl = 'https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/a59bdea5b75b00f3770c2b831ef830aac05cc67e/xkcd.js';
const response = await fetch(baseUrl, { signal: AbortSignal.timeout(30000) });
assert.equal(response.status, 200);
const base = Buffer.from(await response.arrayBuffer());
const candidate = await readFile(new URL('./xkcd.js', import.meta.url));
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
assert.equal(digest(base), 'dc79b8b0721d51f51e6e764ecc7ad54e6e7b8ce25b0dd888f9709f310de18416');
assert.equal(digest(candidate), 'b87d50d97659082630b25d75724e7a06c2bb0cc9a240aaf84e006a068e49ec06');

const saved = { key: 'xkcd', id: '3314', chapter: 'strip' };
for (const [phase, bytes] of [['base', base], ['candidate', candidate], ['restored', base]]) {
    const source = vm.runInNewContext(`${bytes.toString('utf8')}\nnew XkcdChineseSource()`, {
        ComicSource: class {},
        ComicDetails: class { constructor(fields) { Object.assign(this, fields); } },
        Network: { get: async url => {
            assert.equal(url, 'https://xkcd.tw/api/strips.json');
            return { status: 200, body: JSON.stringify({ 3314: { id: 3314, title: 'Fixture', img_url: '/fixture.png' } }) };
        } },
    });
    assert.equal(source.key, saved.key);
    const detail = await source.comic.loadInfo(saved.id);
    assert.deepEqual(Object.keys(detail.chapters), [saved.chapter]);
    const handler = source.comic.link;
    if (phase === 'candidate') {
        assert.ok(handler.domains.includes(new URL(detail.url).hostname));
        assert.equal(handler.linkToId(detail.url), saved.id);
    } else {
        assert.equal(handler, undefined);
    }
    const pages = await source.comic.loadEp(saved.id, saved.chapter);
    assert.deepEqual(Array.from(pages.images), ['https://xkcd.tw/fixture.png']);
    console.log(`${phase} ${digest(bytes)} ${saved.key}/${saved.id}/${saved.chapter} link=${Boolean(handler)}`);
}
