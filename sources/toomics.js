// SPDX-License-Identifier: Apache-2.0
// Based on the Keiyoushi contributors' Mihon extension.
// https://github.com/keiyoushi/extensions-source/tree/db87bdbe77f8209d47cf5665b43ccd3ee7a3395f/src/all/toomics
class ToomicsChineseSource extends ComicSource {
    config = {"name":"Toomics 玩漫（繁中）","baseUrl":"https://global.toomics.com","key":"toomics","version":"1.0.2","updateUrl":"https://raw.githubusercontent.com/laincat/vensrc/main/sources/toomics.js"};
    name = this.config.name;
    key = this.config.key;
    version = this.config.version;
    minAppVersion = "1.6.3";
    url = this.config.updateUrl;
    prefix = "/tc/webtoon";
    desktopAgent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36";

    // 站点限流硬约束（不是建议）：同源所有站点请求串行，且相邻两次之间至少静置 minGapMs。
    // 2026-12-08 实测：约 20 分钟 25 次请求后，global.toomics.com 对本机 IP 直接 TLS 握手失败，约 15 分钟后才恢复。
    // 搜索是「1 次站点 + 1 次 ES」，ES 主机（osh.toomics.com）不受此限，所以只对站点请求排队。
    // 以后若把 explore/榜单也改成走这一套，必须继续经过这里，不要直连 Network。
    static minGapMs = 1500;
    static _tail = Promise.resolve();
    static _lastAt = 0;

    site(url, headers) {
        const run = async () => {
            const wait = ToomicsChineseSource._lastAt + ToomicsChineseSource.minGapMs - Date.now();
            if (wait > 0) await new Promise(resolve => setTimeout(resolve, wait));
            try {
                return await Network.get(url, headers);
            } finally {
                ToomicsChineseSource._lastAt = Date.now();
            }
        };
        const task = ToomicsChineseSource._tail.then(run, run);
        ToomicsChineseSource._tail = task.then(() => undefined, () => undefined);
        return task;
    }

    async request(path) {
        const response = await this.site(this.config.baseUrl + this.prefix + path, {
            "User-Agent": this.desktopAgent, "cache-time": "no",
        });
        if (!response || response.error) throw new Error("Toomics 連線失敗。");
        if (response.status !== 200) throw new Error("Toomics 返回 HTTP " + response.status);
        if (typeof response.body !== "string" || !response.body.trim()) throw new Error("Toomics 返回空頁面。");
        return response.body;
    }

    parse(html, callback) {
        const doc = new HtmlDocument(html);
        try { return callback(doc); }
        finally { doc.dispose(); }
    }

    image(value) {
        return typeof value === "string" && /^https:\/\/[a-z0-9.-]+\.toomics\.com\/[^\s]+$/i.test(value) ? value : "";
    }

    id(value) {
        if (!/^\d{1,12}$/.test(String(value || ""))) throw new Error("作品編號無效。");
        return value;
    }

    cards(doc, selector) {
        const comics = new Map();
        for (const link of doc.querySelectorAll(selector)) {
            const raw = link.attributes.href || "";
            let href = raw;
            try { href = decodeURIComponent(raw); } catch (_) {}
            const destination = href + " " + (link.attributes.onclick || "");
            const id = destination.match(/\/tc\/webtoon\/episode\/toon\/(\d{1,12})\b/)?.[1]
                || href.match(/[?&]toon=(\d{1,12})\b/)?.[1];
            const title = link.querySelector("h4, strong")?.text.trim();
            const pic = link.querySelector("img")?.attributes;
            if (id && title && !comics.has(id)) comics.set(id, new Comic({
                id, title, cover: this.image(pic?.["data-original"] || pic?.src),
            }));
        }
        return [...comics.values()];
    }

    async list(path, page) {
        if (page > 1) return { comics: [], maxPage: 1 };
        const comics = this.parse(await this.request(path), doc => this.cards(doc, "li > div.visual a[href]"));
        if (!comics.length) throw new Error("Toomics 列表沒有返回可識別的作品。");
        return { comics, maxPage: 1 };
    }

    explore = [
        { title: this.name, type: "multiPageComicList", load: page => this.list("/ranking", page) },
        { title: this.name + " · 最近更新", type: "multiPageComicList", load: page => this.list("/ongoing_all", page) },
        { title: this.name + " · 新作", type: "multiPageComicList", load: page => this.list("/new_comics", page) },
    ];

    genres = { "完結": "2", "劇情": "5", "浪漫愛情": "1065", "奇幻冒險": "1066", "動作": "2474", "幽默搞笑": "2473", "青春校園": "8" };
    category = { title: this.name, parts: [{
        name: "繁中類型", type: "fixed", itemType: "category", categories: Object.keys(this.genres), categoryParams: Object.values(this.genres),
    }] };
    categoryComics = { load: (_category, genre, _options, page) => {
        if (!Object.values(this.genres).includes(genre)) throw new Error("分類無效。");
        return this.list("/ranking/genre/" + genre, page);
    } };

    // 页内 ES 代理：/get_search_data_v2 下发 query/endpoint/index/credentials，结果由 ES 直接返回。
    // 两段都是普通 HTTP，服务端不返回渲染好的条目，因此不能再走 /ajax_search。
    decodeB64(value) {
        try { return Convert.decodeUtf8(Convert.decodeBase64(String(value || ""))); } catch (_) { return ""; }
    }

    async esSearch(keyword, page) {
        const base = this.config.baseUrl;
        const headers = {
            "User-Agent": this.desktopAgent,
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": base + this.prefix + "/search_v2",
        };
        const url = `${base}${this.prefix}/get_search_data_v2?keyword=${encodeURIComponent(keyword)}&page=${page}`;
        const res = await this.site(url, headers);
        if (!res || res.error) throw new Error("Toomics 搜尋連線失敗。");
        if (res.status !== 200) throw new Error("Toomics 搜尋返回 HTTP " + res.status);
        let payload;
        try { payload = JSON.parse(res.body); } catch (_) { throw new Error("Toomics 搜尋格式已變化。"); }
        if (!payload || typeof payload !== "object") throw new Error("Toomics 搜尋格式已變化。");
        // 2026-12-09 起站点把 ES 结果直接内联在 searchResult.hits，不再下发 sEs* 与 end_page；
        // 老的“先取下发参数、再打 ES 主机”路径保留，站点回滚时仍可用。
        if (payload.searchResult && typeof payload.searchResult === "object") return this.hitsPage(payload.searchResult);
        if (payload.end_page) return { comics: [], maxPage: page };

        const query = String(payload.sEsQuery || "");
        const endpoint = this.decodeB64(payload.sEsEndpoint).replace(/\/+$/, "");
        const index = this.decodeB64(payload.sEsIndex).replace(/^\/+/, "");
        const credential = String(payload.sEsCredentials || "");
        if (!query || !endpoint || !index || !credential) throw new Error("Toomics 搜尋端點已變化。");
        if (!/^https:\/\/[a-z0-9.-]+\.toomics\.com$/i.test(endpoint)) throw new Error("Toomics 搜尋端點不在站內。");

        const headers2 = {
            "Content-Type": "application/json",
            // 该字段本身就是 Basic 凭据的 base64，页面直接拼 “Basic ” + 原值。
            "Authorization": "Basic " + credential,
            "Accept": "application/json, text/plain, */*",
            "Origin": base,
            "Referer": base + "/",
            "User-Agent": this.desktopAgent,
        };
        // ES 是独立主机，偶发一次传输失败（实测过 fetch failed），只重试一次，不放大请求量。
        let result = null;
        for (let attempt = 0; attempt < 2 && result === null; attempt++) {
            try {
                const candidate = await Network.post(`${endpoint}/${index}`, headers2, query);
                if (candidate && !candidate.error) result = candidate;
            } catch (_) { /* 传输层失败，留到下一轮或抛出 */ }
            if (result === null && attempt === 0) await new Promise(resolve => setTimeout(resolve, 800));
        }
        if (result === null) throw new Error("Toomics 搜尋端點連線失敗。");
        if (result.status !== 200) throw new Error("Toomics 搜尋端點返回 HTTP " + result.status);

        let json;
        try { json = JSON.parse(result.body); } catch (_) { throw new Error("Toomics 搜尋結果不是 JSON"); }
        return this.hitsPage(json);
    }

    // 结果体统一整理成漫画列表；老路径（ES 响应）与新路径（内联 searchResult）共用。
    hitsPage(json) {
        const hits = json?.hits?.hits;
        if (!Array.isArray(hits)) throw new Error("Toomics 搜尋結果缺少 hits");

        const comics = new Map();
        for (const hit of hits) {
            const src = hit?._source || {};
            const id = String(src.toon_idx || "");
            const title = String(src.title || "").trim();
            if (!/^\d{1,12}$/.test(id) || !title || comics.has(id)) continue;
            const pic = src.image || {};
            comics.set(id, new Comic({
                id, title,
                cover: this.image(pic.general_thumbnail || pic.general_mobile_episode_cover || pic.adult_thumbnail),
            }));
        }
        const total = Number(json?.hits?.total?.value || 0);
        const maxPage = Math.max(1, Math.min(15, Math.ceil(total / 20)));
        return { comics: [...comics.values()], maxPage };
    }

    search = { load: async (keyword, _options, page) => {
        const query = String(keyword || "").trim();
        if (!query) return this.list("/ranking", page);
        if (page > 15) return { comics: [], maxPage: 15 };
        return this.esSearch(query, Math.max(1, page));
    } };

    episodePath(id, ep) {
        const match = String(ep || "").match(/^ep_(\d{1,12})_(\d{1,12})$/);
        if (!match) throw new Error("章節編號無效。");
        return "/detail/code/" + match[1] + "/ep/" + match[2] + "/toon/" + this.id(id);
    }

    comic = {
        loadInfo: async rawId => {
            const id = this.id(rawId);
            const route = "/episode/toon/" + id;
            return this.parse(await this.request(route), doc => {
                const header = doc.querySelectorAll("#glo_contents section.relative").find(node => node.querySelector("h2"))
                    || doc.querySelector("#glo_contents") || doc.querySelector("body");
                const title = header?.querySelector("h2")?.text.trim();
                if (!title) throw new Error("Toomics 未返回公開作品詳情。");
                const chapters = {};
                const episodes = [];
                for (const row of doc.querySelectorAll("li.normal_ep")) {
                    if (!row.querySelector(".coin-type1")) continue;
                    const link = row.querySelector("a");
                    const path = (link?.attributes.onclick || link?.attributes.href || "").match(/\/tc\/webtoon\/detail\/code\/(\d+)\/ep\/(\d+)\/toon\/(\d+)/);
                    if (!path || path[3] !== id) continue;
                    const name = row.querySelector(".cell-title strong")?.text.trim();
                    episodes.push({ code: path[1], number: path[2], name });
                }
                episodes.sort((a, b) => Number(a.number) - Number(b.number));
                for (const row of episodes) {
                    chapters["ep_" + row.code + "_" + row.number] = "第 " + row.number + " 話" + (row.name ? " · " + row.name : "");
                }
                if (!Object.keys(chapters).length) throw new Error("原站暫未開放免費章節。");
                const cover = this.image(doc.querySelector('meta[property="og:image"]')?.attributes.content);
                const author = [...new Set(header.querySelectorAll('a[href*="searchtype=author"]').map(node => node.text.trim()).filter(Boolean))];
                const genres = header.querySelectorAll("a[data-tag-name]").map(node => node.attributes["data-tag-name"]).filter(Boolean);
                return new ComicDetails({
                    title, cover, chapters, tags: { "作者": author, "類型": genres },
                    description: header.querySelector(".break-noraml")?.text.trim() || "", url: this.config.baseUrl + this.prefix + route,
                });
            });
        },
        loadEp: async (id, ep) => this.parse(await this.request(this.episodePath(id, ep)), doc => {
            if (doc.querySelector(".section_age_verif")) throw new Error("此章需要在原站完成分級確認。");
            const images = doc.querySelectorAll('div[id^="load_image_"] img').map(node => this.image(node.attributes["data-src"]));
            if (!images.length || images.some(url => !url)) throw new Error("原站未開放此章的完整免費正文。");
            return { images };
        }),
        onImageLoad: (url, id, ep) => ({
            url, headers: { Referer: this.config.baseUrl + this.prefix + this.episodePath(id, ep), "User-Agent": this.desktopAgent },
        }),
        onThumbnailLoad: url => ({
            url, headers: { Referer: this.config.baseUrl + "/tc/", "User-Agent": this.desktopAgent },
        }),
    };
}
