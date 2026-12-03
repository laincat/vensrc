// Executed after the release bootstrap and one source in an isolated QuickJS context.
async function exercise(candidate) {
    const source = new TerraHistoricusSource();
    const book = 'terra-historicus:3114', ep = 'ep_1565';
    const origin = 'https://comic.hypergryph.com';
    const page = '/api/comic/3114/episode/1565/page?pageNum=1';
    let calls = [], overrides = [], replayPage;
    function check(ok, label) { if (!ok) throw new Error(label); }
    globalThis.sendMessage = async m => {
        check(m.method === 'http' && m.http_method === 'GET', 'unexpected transport');
        check(m.url.startsWith(origin + '/api/'), 'unexpected host');
        const path = m.url.slice(origin.length);
        calls.push(path);
        if (path === page && overrides.length) return overrides.shift();
        if (path === page && replayPage) return replayPage;
        return new Promise(resolve => pending.push({path, resolve}));
    };
    async function fails(fn) {
        try { await fn(); } catch (_) { return; }
        throw new Error('expected rejection');
    }
    check(source.key === 'terrahistoricus', 'source key');
    const found = await source.search.load('序言组曲', [], 1);
    check(found.comics.some(c => c.id === book), 'search');
    const detail = await source.comic.loadInfo(book);
    check(Object.hasOwn(detail.chapters, ep), 'legacy chapter');
    if (candidate) {
        check(source.comic.link.linkToId(detail.url) === book, 'canonical link');
        for (const topic of source.config.topics) {
            const list = await source.categoryComics.load('', topic, [], 1);
            check(list.comics.length > 0, 'empty topic');
            for (const comic of list.comics) {
                const {cid} = source.parseId(comic.id);
                check(source.comic.link.linkToId(`${origin}/${topic}/comic/${cid}?share=1`) === comic.id, 'topic round trip');
            }
        }
        for (const url of [detail.url + '/episode/1565', detail.url.replace('terra-historicus', 'unknown'),
            detail.url.replace('https:', 'http:'), detail.url.replace('//', '//spoof.'),
            detail.url.replace('.com/', '.com@wrong.test/'), detail.url.replace('.com/', '.com.evil.test/'),
            'https://wrong.test/?url=' + detail.url, detail.cover]) {
            check(source.comic.link.linkToId(url) === null, 'wrong work link');
        }
    } else check(!source.comic.link, 'base link');
    const {images} = await source.comic.loadEp(book, ep);
    const load = () => source.comic.onImageLoad(images[0], book, ep);
    const first = await load();
    replayPage = {status: 200, body: JSON.stringify({code: 0, data: {url: first.url}})};
    calls = [];
    overrides = [{status: 503, headers: {}, body: ''}];
    if (candidate) check((await load()).url === first.url, 'transient recovery');
    else await fails(load);
    const transientCalls = calls.length;
    check(transientCalls === (candidate ? 2 : 1) && calls.every(path => path === page), 'same page retry count');
    if (candidate) {
        for (const [status, headers, attempts] of [[502, {}, 2], [504, {}, 2], [503, {'Retry-After':'30'}, 1],
            [503, {'cf-mitigated':'challenge'}, 1], [503, {'WWW-Authenticate':'Basic'}, 1],
            [401, {}, 1], [403, {}, 1], [429, {}, 1], [404, {}, 1]]) {
            calls = []; overrides = Array(3).fill({status, headers});
            await fails(load); check(calls.length === attempts, 'status ' + status);
        }
        calls = []; overrides = [{status: 503, body: '<html>challenge</html>'}];
        await fails(load); check(calls.length === 1, 'HTML challenge');
        for (const url of ['https://hycdn.cn.evil.test/a.jpg', 'https://hycdn.cn@evil.test/a.jpg',
            'http://res01.hycdn.cn/a.jpg', 'https://comic.hypergryph.com/a.jpg']) {
            calls = []; overrides = [{status: 200, body: JSON.stringify({code: 0, data: {url}})}];
            await fails(load); check(calls.length === 1, 'wrong CDN retry');
        }
        for (const bad of [images[0].replace(origin, 'https://wrong.test'), images[0].replace('/1565/', '/6303/')]) {
            calls = []; await fails(() => source.comic.onImageLoad(bad, book, ep));
            check(calls.length === 0, 'wrong page request');
        }
    }
    return {title: detail.title, chapters: Object.keys(detail.chapters), images, first, transientCalls};
}
