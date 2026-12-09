// 契约级证据：只验证源自身能否加载、设置项声明、基址归一化、URL 拼接、请求头与分页，
// 不访问任何实例（Network 一旦被调用就直接失败）。用法：node reports/mod-candidates/20261209/contract-check.mjs
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'

const path = 'sources/lanraragi.js'
const code = readFileSync(path, 'utf8')
const bytes = readFileSync(path)
const assert = (ok, message) => { if (!ok) { console.error('✗ ' + message); process.exit(1) } }

let networkCalls = 0
class NetworkStub {
  static get() { networkCalls++; throw new Error('契约检查不允许联网') }
}
const Convert = {
  encodeUtf8: (value) => Buffer.from(String(value), 'utf8'),
  encodeBase64: (value) => Buffer.from(value).toString('base64'),
}

class ComicSource {
  constructor() { this.data = new Map(); this.saved = new Map() }
  loadSetting(key) { return this.saved.get(key) }
  saveSetting(key, value) { this.saved.set(key, value) }
  loadData(key) { return this.data.get(key) }
  saveData(key, value) { this.data.set(key, value) }
  deleteData(key) { this.data.delete(key) }
}

const load = new Function('ComicSource', 'Network', 'Convert', `${code}\nreturn Lanraragi`)
const Lanraragi = load(ComicSource, NetworkStub, Convert)
const source = new Lanraragi()

// 1. 能被运行时加载并声明元数据
assert(source.name === 'Lanraragi · Vensrc MOD', 'name')
assert(source.key === 'lanraragi', 'key')
assert(source.version === '1.3.2', 'version')
assert(source.minAppVersion === '1.4.0', 'minAppVersion')

// 2. 设置项声明：api 与 apiKey，默认值指向本地端口而不是社区演示实例
assert(JSON.stringify(Object.keys(source.settings)) === '["api","apiKey"]', 'settings 声明')
assert(source.settings.api.type === 'input' && source.settings.apiKey.type === 'input', 'settings 类型')
assert(source.settings.api.default === 'http://127.0.0.1:3000', 'api 默认值必须是本地默认端口')
assert(!code.includes('lrr.tvc-16.science" }'), 'api 默认值不得仍是社区演示实例')

// 3. 基址归一化与 URL 拼接
assert(source.baseUrl === 'http://127.0.0.1:3000', '未设置时用默认基址')
source.saveSetting('api', 'http://192.168.1.9:3000/')
assert(source.baseUrl === 'http://192.168.1.9:3000', '去掉尾斜杠')
source.saveSetting('api', 'lrr.local:3000')
assert(source._base() === 'http://lrr.local:3000', '缺 scheme 时补 http')
source.saveSetting('api', 'https://lrr.example/sub/')
assert(source._base() === 'https://lrr.example/sub', '保留用户自己的路径与 scheme')
assert(source._coverUrl('TANK_1') === 'https://lrr.example/sub/api/tankoubons/TANK_1/thumbnail', 'Tankoubon 封面拼接')
assert(source._coverUrl('abc') === 'https://lrr.example/sub/api/archives/abc/thumbnail', '档案封面拼接')

// 4. 请求头：无 key 不带 Authorization，有 key 用 Bearer + base64(UTF-8)
source.saveSetting('apiKey', '')
assert(JSON.stringify(source.headers) === '{}', '无 API Key 时不发 Authorization')
source.saveSetting('apiKey', 'secret')
assert(source.headers.Authorization === 'Bearer ' + Buffer.from('secret', 'utf8').toString('base64'), 'Bearer 头')

// 5. 分页约定：start 偏移 + 服务端页大小
source.saveSetting('api', 'http://127.0.0.1:3000')
assert(source._getStart('k', 1) === 0, '第一页 start=0')
source.saveData('page_size_k', 20)
assert(source._getStart('k', 3) === 40, 'start 按页大小偏移')
assert(source._getPageSize('k', 1, 20, 0) === 20, '页大小取服务端返回值')

// 6. 默认主机必须在本源自己的域名白名单里
assert(source.comic.link.domains.includes('127.0.0.1'), 'details.link.domains 必须包含 127.0.0.1')

assert(networkCalls === 0, '加载与契约检查全程不联网')
console.log('契约级检查通过：source.load、api/apiKey 声明、基址归一化、URL 拼接、请求头、分页')
console.log('bytes', bytes.length, 'sha256', createHash('sha256').update(bytes).digest('hex'))
console.log('api 默认值', source.settings.api.default)
