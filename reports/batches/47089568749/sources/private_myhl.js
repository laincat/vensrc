// Independent adapter for the public gallery, archive and search form.
class MyhlGallery extends ComicSource {
    name = "魅影画廊 · Vensrc MOD"
    key = "private_myhl"
    version = "1.0.3"
    minAppVersion = "1.2.0"
    url = "https://raw.githubusercontent.com/laincat/vensrc/main/sources/private_myhl.js"

    static savedHost = "tk.myhl03.sbs"
    static currentHost = "tk3.myhl005.sbs"
    static hosts = [MyhlGallery.savedHost, MyhlGallery.currentHost, "myhl03.sbs"]
    settings = { domain: { title: "域名", type: "input", default: MyhlGallery.savedHost } }

    get host() {
        const host = this.loadSetting("domain") || MyhlGallery.savedHost
        if (!/^[a-z0-9.-]+$/i.test(host)) throw "域名无效"
        return host.toLowerCase()
    }

    postId(url) {
        const match = /^https?:\/\/([a-z0-9.-]+)(\/\d{4}\/\d{2}\/[^/?#]+)\/?(?:[?#].*)?$/i.exec(url)
        if (!match) return null
        const host = match[1].toLowerCase()
        const known = MyhlGallery.hosts.includes(host)
        if (!known && host !== this.host) return null
        // WordPress publishes lowercase percent escapes. Clients may uppercase them on import.
        const path = match[2].replace(/%[0-9a-f]{2}/gi, escape => escape.toLowerCase())
        return `https://${known ? MyhlGallery.savedHost : host}${path}/`
    }

    async parse(url, read) {
        const response = await Network.get(url, {})
        if (response.status !== 200) throw `请求失败 (${response.status})`
        const doc = new HtmlDocument(response.body)
        try { return read(doc) } finally { doc.dispose() }
    }

    list(path, page, query = "") {
        const pagePath = page > 1 ? `page/${page}/` : ""
        return this.parse(`https://${this.host}${path}${pagePath}${query}`, doc => {
            const comics = []
            const seen = new Set()
            for (const card of doc.querySelectorAll(".post.grid")) {
                const link = card.querySelector("h3 a")
                const id = this.postId(link?.attributes.href)
                const title = link?.text.trim()
                const cover = card.querySelector("img.thumb")?.attributes.src
                if (!id || !title || !cover || seen.has(id)) continue
                seen.add(id)
                comics.push({ id, title, cover, description: card.querySelector(".excerpt")?.text.trim() })
            }
            let maxPage = page
            for (const link of doc.querySelectorAll(".pagination a")) {
                const number = Number(link.text.trim())
                if (Number.isInteger(number)) maxPage = Math.max(maxPage, number)
            }
            return { comics, maxPage }
        })
    }

    search = { load: (keyword, options, page) => this.list("/", page, `?s=${encodeURIComponent(keyword)}&cat=`) }
    explore = [{ title: "魅影画廊", type: "multiPageComicList", load: page => this.list("/", page) }]
    static sections = [
        ["首页", "/"], ["大尺度", "/category/dachidu/"],
        ["国模套图", "/category/rentitaotu/guomo/"], ["韩模套图", "/category/rentitaotu/hanmo/"],
        ["秀人网", "/category/xiurenwangqixia/"], ["私购流出", "/category/xiurenwangqixia/sigou/"],
        ["中国工作室", "/category/gongzuoshi/zggongzuoshi/"], ["韩国工作室", `/category/gongzuoshi/${encodeURIComponent("韩国工作室")}/`],
        ["台湾工作室", "/category/gongzuoshi/taiwan/"], ["JVID", "/category/gongzuoshi/taiwan/jvid/"],
    ]
    category = { title: "魅影画廊", parts: [{ name: "分类", type: "fixed", itemType: "category",
        categories: MyhlGallery.sections.map(entry => entry[0]), categoryParams: MyhlGallery.sections.map(entry => entry[1]) }] }
    categoryComics = { load: (category, param, options, page) => this.list(param || "/", page) }

    readPost(id, read) {
        if (!this.postId(id)) throw "文章链接无效"
        return this.parse(id, read)
    }
    imageConfig = url => ({ url, headers: { Referer: `https://${this.host}/` } })
    comic = {
        link: { domains: MyhlGallery.hosts, linkToId: url => this.postId(url) },
        loadInfo: id => this.readPost(id, doc => {
            const title = doc.querySelector("h1.article-title")?.text.trim()
            if (!title) throw "未找到文章"
            const cover = doc.querySelector(".article-content .gallery-item img")?.attributes.src || ""
            const tags = doc.querySelectorAll(".article-tags-top a").map(link => link.text.trim()).filter(Boolean)
            return { title, cover, description: doc.querySelector('meta[name="description"]')?.attributes.content || "",
                tags: { 标签: tags }, chapters: { [id]: title } }
        }),
        loadEp: (id, ep) => this.readPost(ep || id, doc => {
            const images = doc.querySelectorAll(".article-content .gallery-item a").map(link => link.attributes.href).filter(Boolean)
            if (!images.length) throw "未找到公开图片"
            return { images }
        }),
        onImageLoad: this.imageConfig,
        onThumbnailLoad: this.imageConfig,
    }
}
