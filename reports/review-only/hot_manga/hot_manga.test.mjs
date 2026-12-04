import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import vm from 'node:vm';

const candidate = readFileSync(new URL('./hot_manga.js', import.meta.url), 'utf8');
const base = execFileSync('git', ['show', '896f1ec:sources/hot_manga.js'], {
    cwd: fileURLToPath(new URL('.', import.meta.url)), encoding: 'utf8',
});
const uid = '09a0024c-e0fb-11e8-a1df-00163e0ca5bd';
function fixture(answer, code = candidate) {
    const cache = new Map();
    const network = { get: async address => {
        const url = new URL(address);
        assert.equal(url.origin, 'https://api.2024manga.com');
        const results = answer(url.pathname, url.searchParams);
        return { status: 200, body: JSON.stringify({ code: 200, results }) };
    } };
    return vm.runInNewContext(code + '\nnew HotManga()', {
        ComicSource: class {
            loadSetting(key) { if (key === 'imageQuality') return 'h800x'; }
            loadData(key) { return cache.get(key); }
            saveData(key, value) { cache.set(key, value); }
        }, Network: network,
    });
}
const book = { name: '书', path_word: 'book', author: [{ name: '甲', path_word: 'author' }] };
const group = { name: '正篇', path_word: 'main' };
const rows = [3, 1, 4, 2, 5].map(n => ({ uuid: 'id-' + n, name: String(n), ordered: n }));

test('服务端每页最多两章，冻结版漏章，候选保留完整分组与裸 ID', async () => {
    for (const [script, offsets, expected] of [[base, [0], ['id-3','id-1']], [candidate, [0,2,4], ['id-1','id-2','id-3','id-4','id-5']]]) {
        const seen = [];
        const source = fixture((path, query) => {
            if (path.endsWith('/comic2/book')) return { comic: book, groups: { main: group } };
            assert.equal(path, '/api/v3/comic/book/group/main/chapters');
            const offset = Number(query.get('offset'));
            seen.push(offset);
            return { list: rows.slice(offset, offset + 2), total: 5 };
        }, script);
        const detail = await source.comic.loadInfo('book');
        assert.deepEqual(Object.keys(detail.chapters), ['正篇']);
        assert.deepEqual(Object.keys(detail.chapters['正篇']), expected);
        assert.deepEqual(seen, offsets);
    }
});

test('重复页报错，已知总数提前空页报错', async () => {
    for (const [second, expected] of [[rows.slice(0,2), /没有返回新条目/], [[], /提前结束/]]) {
        const calls = [];
        const source = fixture((_, query) => {
            const offset = Number(query.get('offset'));
            calls.push(offset);
            assert.ok(calls.length <= 2);
            return { list: offset ? second : rows.slice(0,2), total: 9 };
        });
        await assert.rejects(source._chapters('book','main'), expected);
        assert.deepEqual(calls, [0,2]);
    }
});

test('无总数时读到空页，缺排序字段保持出现顺序，后页私有标记覆盖早先可见条目', async () => {
    const pages = new Map([[0, rows.slice(0,2)], [2, [{...rows[0], is_private: true}, { uuid: 'id-x' }]], [4, []]]);
    const source = fixture((_, query) => ({ list: pages.get(Number(query.get('offset'))) }));
    assert.deepEqual(Object.keys(await source._chapters('book','main')), ['id-1','id-x']);
});

test('作者缓存、公开过滤、裸与旧前缀输入、清晰度', async () => {
    const source = fixture((path, query) => {
        if (path.endsWith('/comic2/book')) return { comic: book, groups: { hidden: {...group, is_public: false} } };
        if (path.endsWith('/comics')) {
            assert.equal(query.get('author'), 'author');
            assert.equal(query.get('free_type'), '1');
            return { list: [book, {...book, b_hidden: true}, {...book, access_denied: 1}] };
        }
        assert.equal(path, '/api/v3/comic/book/chapter/' + uid);
        return { is_lock: false, chapter: { contents: [{url:'https://example.invalid/h1500x.webp'}] } };
    });
    const info = await source.comic.loadInfo('book');
    assert.deepEqual(Object.keys(info.chapters), []);
    const action = source.comic.onClickTag('作者', info.tags.作者[0]);
    assert.equal(action.action, 'search');
    assert.equal((await source.search.load(action.keyword, [], 1)).comics.length, 1);
    for (const ep of [uid, 'ep_' + uid]) assert.equal((await source.comic.loadEp('book', ep)).images[0], 'https://example.invalid/h800x.webp');
});

test('显式拒绝优先于随响应提供的正文', async () => {
    const chapter = { contents: [{url:'https://example.invalid/page'}] };
    for (const response of [{is_lock:true, chapter}, {access_denied:true, chapter}, {comic:{b_hidden:true}, chapter}, {chapter:{...chapter, can_read:false}}, {chapter:{contents:[{...chapter.contents[0], is_private:1}]}}]) {
        await assert.rejects(fixture(() => response).comic.loadEp('book', uid), /限制访问/);
    }
    await assert.rejects(fixture(() => ({comic:{...book, ban:1}})).comic.loadInfo('book'), /限制访问/);
});
