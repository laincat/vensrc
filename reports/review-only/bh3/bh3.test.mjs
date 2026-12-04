import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const source = readFileSync(new URL('./bh3.js', import.meta.url), 'utf8');
const reader = vm.runInNewContext(`${source}\nnew HtmlCatalogueSource()`, { ComicSource: class {} });
const { link, idMatch } = reader.comic;

test('book and chapter links resolve to the stored comic ID', () => {
    assert.deepEqual(Array.from(link.domains), ['comic.bh3.com']);
    for (const url of ['https://comic.bh3.com/book/1001', 'https://comic.bh3.com/book/1001/1?from=test#page']) {
        const id = link.linkToId(url);
        assert.equal(id, '1001');
        assert.match(id, new RegExp(idMatch));
        assert.equal(reader.chapterPath(id, 'ep_1'), '/book/1001/1');
    }
});

test('unrelated hosts, routes and malformed IDs produce no match', () => {
    for (const url of [null, '/book/1001', 'https://example.org/book/1001',
        'https://comic.bh3.com.example.org/book/1001', 'https://comic.bh3.com/?next=/book/1001',
        'https://comic.bh3.com/book/123456789012345678901', 'https://comic.bh3.com/book/1001/unrelated']) {
        assert.equal(link.linkToId(url), null);
    }
});
