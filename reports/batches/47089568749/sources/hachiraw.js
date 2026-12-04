// Independently authored from Hachiraw's public HTML and VeneraX's ComicSource API.
class Hachiraw extends ComicSource {
    name = "Hachiraw · Vensrc MOD"
    key = "hachiraw"
    version = "1.1.2"
    minAppVersion = "1.6.0"
    url = "https://raw.githubusercontent.com/laincat/vensrc/main/sources/hachiraw.js"
    origin = "https://hachiraw.win"

    genres = {6:"动作", 7:"成人", 8:"冒险", 9:"喜剧", 10:"剧情", 11:"色气", 12:"奇幻", 13:"性转", 14:"后宫", 15:"历史", 16:"恐怖", 18:"成熟", 19:"机甲", 20:"悬疑", 21:"心理", 22:"恋爱", 23:"校园", 24:"科幻", 25:"青年", 26:"少女", 28:"少年", 29:"耽美", 30:"日常", 31:"运动"}

    comicPath(input) {
        const match = String(input).match(/^(?:(?:https?:\/\/)?hachiraw\.win\/)?\/?(manga-[^\/\\?#\s]+)\/?(?:[?#].*)?$/i)
        return match ? `/${match[1]}/` : null
    }

    image(element) {
        const attrs = element?.attributes || {}
        const url = attrs['data-src'] || attrs.src || ''
        if (url.startsWith('//')) return 'https:' + url
        if (url.startsWith('/')) return this.origin + url
        return /^https?:\/\//i.test(url) ? url : ''
    }

    async parse(path, extract) {
        const response = await Network.get(this.origin + path, {})
        if (response.status !== 200) throw new Error(`Hachiraw HTTP ${response.status}`)
        const doc = new HtmlDocument(response.body)
        try {
            return extract(doc)
        } finally {
            doc.dispose()
        }
    }

    list(path, isSearch = false) {
        return this.parse(path, doc => {
            const heading = doc.querySelector('.page-title')?.text.trim() || ''
            if (!heading || (isSearch && !heading.startsWith('検索キーワード:'))) throw new Error('Unrecognized Hachiraw listing')
            const comics = []
            const seen = new Set()
            for (const card of doc.querySelectorAll('article.manga')) {
                const link = card.querySelector('.entry-title a')
                const id = this.comicPath(link?.attributes.href)
                if (!id || seen.has(id)) continue
                seen.add(id)
                comics.push(new Comic({
                    id, title: link.text.trim(), cover: this.image(card.querySelector('.featured-thumb img')),
                    subtitle: '', tags: [], description: '',
                }))
            }
            // The search page links to the unfiltered archive in its footer.
            let maxPage = 1
            if (!isSearch) {
                for (const link of doc.querySelectorAll('.pagination .page-numbers')) {
                    const page = Number(link.text.trim())
                    if (Number.isInteger(page)) maxPage = Math.max(maxPage, page)
                }
            }
            return {comics, maxPage}
        })
    }

    archive(category, page) {
        if (category && !this.genres[category]) throw new Error('Unknown category')
        const directory = category ? `/category/${category}/` : '/'
        return this.list(page > 1 ? `${directory}page/${page}/` : directory)
    }

    explore = [{title: 'Hachiraw 最新', type: 'multiPageComicList', load: page => this.archive('', page)}]
    category = {
        title: 'Hachiraw 分类',
        parts: [{name: '题材', type: 'fixed', itemType: 'category', categories: ['全部', ...Object.values(this.genres)], categoryParams: ['', ...Object.keys(this.genres)]}],
    }
    categoryComics = {load: (category, param, options, page) => this.archive(param, page)}
    search = {
        optionList: [{label: '范围', options: ['site-站内搜索', 'recent-最新列表标题筛选']}],
        load: async (keyword, options, page = 1) => {
            const query = String(keyword || '').trim()
            if (!query) return {comics: [], maxPage: 1}
            if (options?.[0] === 'recent') {
                const comics = []
                const first = 1 + (page - 1) * 5
                let maxPage = page
                for (let index = first; index < first + 5; index++) {
                    const archive = await this.archive('', index)
                    comics.push(...archive.comics.filter(row => row.title.toLowerCase().includes(query.toLowerCase())))
                    maxPage = Math.ceil(archive.maxPage / 5)
                    if (index >= archive.maxPage) break
                }
                return {comics, maxPage}
            }
            if (page > 1) return {comics: [], maxPage: 1}
            return this.list('/search?query=' + encodeURIComponent(query), true)
        },
    }

    comic = {
        loadInfo: id => {
            const path = this.comicPath(id)
            if (!path) throw new Error('Invalid Hachiraw comic ID')
            return this.parse(path, doc => {
                const title = doc.querySelector('h1.entry-title')?.text.trim()
                const chapters = {}
                for (const link of doc.querySelectorAll('.chaplist a')) {
                    const match = /^\/chapter\/(\d+\/\d+)\/$/.exec(link.attributes.href)
                    if (match) chapters[match[1]] = link.text.trim()
                }
                if (!title) throw new Error('Missing Hachiraw title')
                const tags = {}
                const links = doc.querySelectorAll('.cat-links a')
                if (links.length) {
                    tags['分类'] = links.map(link => link.text.trim())
                    tags['题材'] = links.map(link => this.genres[link.attributes.href.split('/')[2]] || link.text.trim())
                }
                const description = []
                for (const paragraph of doc.querySelectorAll('.entry-content > p')) {
                    const text = paragraph.text.trim()
                    const author = /^Author:\s*(.+)$/is.exec(text)
                    if (author) tags['作者'] = [author[1].trim()]
                    else if (text && !/^(author|category|status|genre|artist|chapter|release|serialization|alternative title)\s*:/i.test(text)) description.push(text)
                }
                return new ComicDetails({
                    title, subtitle: Object.values(chapters)[0] || '', chapters, tags,
                    description: description.join('\n'), cover: this.image(doc.querySelector('.entry-content figure img')),
                    url: this.origin + path,
                })
            })
        },
        loadEp: (comicId, epId) => {
            if (!/^\d+\/\d+$/.test(epId)) throw new Error('Invalid Hachiraw chapter ID')
            return this.parse(`/chapter/${epId}/`, doc => {
                const images = [...new Set(doc.querySelectorAll('figure.wp-block-image img').map(el => this.image(el)).filter(Boolean))]
                if (!images.length) throw new Error('Missing Hachiraw chapter images')
                return {images}
            })
        },
        onImageLoad: () => ({headers: {Referer: this.origin + '/'}}),
        onThumbnailLoad: () => ({headers: {Referer: this.origin + '/'}}),
        idMatch: '^(?:(?:https?://)?hachiraw\\.win/)?/?manga-[^/\\\\?#\\s]+/?(?:[?#].*)?$',
        link: {domains: ['hachiraw.win'], linkToId: url => this.comicPath(url)},
    }
}
