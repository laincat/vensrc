import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import vm from 'node:vm'

const local = name => new URL(name, import.meta.url)
const pins = [
    ['BB', process.argv[2], 'fc26300c3e48c82eabb670c1a425d02a3e63c98b3ca8c6366a1b0dae5f6ca584'],
    ['JMX', process.argv[3], '670aadfa410103c0e3606019fffcf9c79a5c25845938a6f0272667dc91afa357'],
    ['candidate', local('recode-jm.js'), '2d897209696f94443ed8a53d86641ac3a81a97248c1ee90e701802b8deb840c3'],
]
const Record = class { constructor(fields) { Object.assign(this, fields) } }
async function audit(bytes) {
    const source = vm.runInNewContext(`${bytes}\nnew JM()`, {ComicSource: class {}, Comic: Record, ComicDetails: Record})
    Object.defineProperty(source, 'baseUrl', {value: ''})
    source.getCoverUrl = id => `cover:${id}`
    let reply, request
    source.get = async path => {
        request = path
        if (reply instanceof Error) throw reply
        return typeof reply === 'string' ? reply : JSON.stringify(reply)
    }
    const options = source.search.optionList[0].options
    const search = []
    for (const [i, label] of [null, ...options].entries()) {
        const sort = label?.split('-')[0]
        const page = i % 2 + 1
        reply = {total: 81, content: [{id: page === 1 ? 'JM12001' : 12002, name: `Page ${page}`, category: {title: 'A'}, category_sub: {title: 'B'}}]}
        const {comics, maxPage} = await source.search.load('  a + 漫  ', sort ? [sort] : [], page)
        search.push({label, page, request, comics, maxPage})
    }
    const pageBounds = []
    for (const total of [0, 1, 80, 81, 160, 161]) {
        reply = {total, content: []}
        pageBounds.push([total, (await source.search.load('x', [], 1)).maxPage])
    }
    const series = [{id: 33003, sort: '10', name: '  Finale  '}, {id: 33001, sort: '1', name: '  '}, {id: 33002, sort: '2'}, {id: 33002, sort: '3', name: ' Retitled '}]
    const details = []
    for (const rows of [series, [], null]) {
        reply = {series: rows, is_favorite: true, name: 'Series'}
        const data = await source.comic.loadInfo('JM12001')
        details.push({rows, chapters: Object.entries(data.chapters), isFavorite: data.isFavorite ?? null})
    }
    const ids = []
    const link = source.comic.link
    for (const input of ['1485211', 'jM1485211', '车：14 852 11', '本14漫85211', '123', 'hello', 'https://18comic.vip/album/1485211', 'https://18comic.vip/album/1485211?page=2', 'https://www.18comic.vip/album/0012345/#p8', 'https://18comic.vip/photo/123456', 'https://18comic.vip.example/album/123456']) {
        reply = {}
        const detail = await source.comic.loadInfo(input)
        ids.push({input, idMatch: new RegExp(source.comic.idMatch).test(input), detailId: detail.id, request, linkId: link?.linkToId(input) ?? null})
    }
    const episodes = []
    reply = {images: []}
    for (const ep of ['ep_33003', '33002', null]) {
        await source.comic.loadEp('12001', ep)
        episodes.push({ep, request})
    }
    const errors = []
    for (const [stage, response] of [['detail','!'], ['detail',new Error('无效数据')], ['detail', new Error('解密失败：服务器返回了非预期的数据格式')], ['detail',new Error('HTTP 500')], ['search','!'], ['search',{}], ['chapter','!'], ['detail',{series: {}}]]) {
        reply = response
        try {
            if (stage === 'search') await source.search.load('x', [], 1)
            if (stage === 'detail') await source.comic.loadInfo('12001')
            if (stage === 'chapter') await source.comic.loadEp('12001', null)
        } catch (error) {
            errors.push({stage, input: response.message ?? response, name: error.name, message: error.message})
            continue
        }
        assert.fail(`expected ${stage} failure`)
    }
    return {search, pageBounds, details, linkDomains: link?.domains ?? [], ids, episodes, errors}
}
const results = {}
for (const [name, file, sha] of pins) {
    const bytes = readFileSync(file)
    assert.equal(createHash('sha256').update(bytes).digest('hex'), sha)
    results[name] = {sha, bytes: bytes.length, ...await audit(bytes)}
}
const urlCase = rows => rows.ids.find(row => row.input.endsWith('?page=2'))
for (const original of [results.BB, results.JMX]) {
    assert.equal(urlCase(original).detailId, '1814852112')
    assert.deepEqual(original.linkDomains, [])
}
assert.equal(urlCase(results.candidate).detailId, '1485211')
assert.equal(urlCase(results.candidate).linkId, '1485211')
assert.equal(results.candidate.ids.at(-1).linkId, null)
const output = JSON.stringify(results, null, 2) + '\n'
if (process.argv[4] === '--print') process.stdout.write(output)
else {
    assert.deepEqual(JSON.parse(output), JSON.parse(readFileSync(local('../../JM_PUBLIC_FIXTURES.json'))))
    console.log('Three SHA-verified scripts matched all recorded fixture results.')
}
