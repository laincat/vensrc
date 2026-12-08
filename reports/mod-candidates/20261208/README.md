# MOD 候选审核包：`toomics` / `rawdevart`（2026-12-08）

状态：**待老板批准**。本目录只是审核材料，`sources/`、`monitor/catalog.json`、`mods.json` 均未改动，
没有入 MOD、没有发版。

- 定性与依据：[`reports/SOURCE_LEDGER.md`](../../SOURCE_LEDGER.md) 同日从「B（需执行页内 JS）」改为「A」。
- 端点探针全过程（每个请求的形状、响应片段、脱敏 curl 复现、限流记录）：
  本机留档 `local-reports/upstream-dom-check/ENDPOINTS.md`（未随仓发布）；复跑命令见本包 §4。

## 0. 一句话

两个源都只需要普通 HTTP：`toomics` 的搜索是「站点下发 ES 查询 + 只读凭据 → 直接打 ES」，
`rawdevart` 的正文是 `/spa/manga/{id}/{num}` JSON。**不需要 DOM、不需要登录、不需要验证码**，
所以这是普通修复，不是私有扩展。

## 1. 候选清单

| 项 | `toomics` | `rawdevart` |
| --- | --- | --- |
| 上游来源 | `handahao666-boop/venera_comic_source` | `yuyuyu529/venera` |
| 上游固定提交 | `a59bdea5b75b00f3770c2b831ef830aac05cc67e` | `9ff8db5cfa2e37ab22b0daa42e7aceb1bfad8049` |
| 上游版本 / 字节 sha256 | `1.0.0` / `3151796678a25b83f3f1e52222f89b2c1d28af85c52f093e9750db013270c5ee` | `1.1.2` / `74abff1089aec0ffdc309075fff4b40d8b5f9918941213c9b3c5c74fed7579e5` |
| 本版候选 | [`toomics.js`](toomics.js) `1.0.1` | [`rawdevart.js`](rawdevart.js) `1.1.3` |
| 候选字节 sha256 | `f89270d27ae0fbc5c00e3c9e9ed1e2c20c0fcf83f08e533c224cb5c3f364bb78` | `a1811e97cd7831b36e2e5f58f358ca278a53b53c507ef933d57204deb1226e98` |
| 字节数 / 行尾 | 12956 B / LF | 12764 B / LF |
| 相对上游 | 103 增 17 删 | 4 增 4 删 |
| 逐行差异 | [`changes.diff`](changes.diff) | 同左 |
| 四段证据 run | `5b673d06-6cf0-48d9-a736-ff0bcfdc4720`（22/22 通过） | `9a4d51b4-1961-4a1e-87e3-0c4f242d27c5`（22/22 通过） |
| 候选文件内的 `url` | `https://raw.githubusercontent.com/laincat/vensrc/main/sources/toomics.js` | `…/main/sources/rawdevart.js` |

> `changes.diff` 里 `a/` 侧就是从上面两个固定提交下载的原始字节（sha256 与 `monitor/catalog.json`
> 里的 `id` 一致，本包已核对）。候选文件为 LF，与仓库 `.gitattributes`（`*.js text eol=lf`）一致。

## 2. `toomics`（1.0.0 → 1.0.1）

### 2.1 为什么必须改

站点 `/tc/webtoon/search_v2` 不再由服务端渲染条目：页面里只有 hidden input，
`assets/web/js/search_v2.js:98-121` 会先 `GET /tc/webtoon/get_search_data_v2?keyword=&page=`，
再用返回的 `sEsQuery/sEsEndpoint/sEsIndex/sEsCredentials` 直接 `POST` 一个 **Elasticsearch**
（`https://osh.toomics.com/toons_tc_prod/_search`）。所以旧的 `POST /ajax_search`（回整页 HTML）必然解析出 0 条。

### 2.2 本版改动

1. `search.load` 改走两段 HTTP：`get_search_data_v2` 取查询与凭据 → `POST osh.toomics.com/{index}` 取 `hits.hits[]`。
   命中字段：`_source.toon_idx`→id、`title`、`image.general_thumbnail`→封面（`thumb-g.toomics.com`）、
   `author.writer/painter`、`genre[]`/`tags[].tag`、`summary`。
2. 分页按站点口径：`from=(page-1)*20`、`size=20`、`track_total_hits=300`，即 1–15 页；`page=16` 起站点直接回
   `{"end_page":true}`，源返回空列表。
3. 新增 `decodeB64()`：`sEsEndpoint`/`sEsIndex` 是 base64，用运行时自带的 `Convert` 解，不依赖 `atob`。
4. 新增 `site()`：**所有站点请求的唯一出口**（`request()` 与搜索的第一段都走它），串行 + 相邻两次之间
   至少静置 `minGapMs = 1500` 毫秒；ES 是另一台主机，不排队。
5. ES 的 `POST` 只对传输层失败重试一次（实测遇到过一次 `fetch failed`，重跑即好），不放大请求量。
6. 删掉已经失效的 `/ajax_search` 分支（`request(path, keyword)` 的 POST 形态）。

### 2.3 站点限流这条是**代码里的硬约束**

2026-12-08 实测：约 20 分钟内对 `global.toomics.com` 打了约 25 次请求后，该主机对本机 IP 直接
TLS 握手失败，约 15 分钟后才自愈（同期 ES 主机与 rawdevart 正常）。因此：

- 串行 + 1.5 秒页间静置写在 `site()` 里，不是文档约定；
- 源里只剩两处 `Network` 调用：`site()` 内部一处、ES 一处（`grep -n "Network\." toomics.js` 可复核）；
- **以后若把 `explore`/榜单也改成走 ES，必须继续经过 `site()`**，不要新增直连。

复核命令：

```bash
grep -n "Network\." toomics.js        # 期望只有 2 处：site() 内的 Network.get、ES 的 Network.post
grep -n "minGapMs" toomics.js         # 期望 1500
```

### 2.4 MOD 日志中文文案（候选，可直接用）

```
v1.0.1 本版：搜索改走站点搜索页当前使用的接口——先取 /tc/webtoon/get_search_data_v2 下发的查询与只读凭据，
再向站点内的 Elasticsearch 端点查询，恢复关键词搜索与 20 条/页翻页（最多 15 页）；该接口不返回渲染好的条目，
旧 /ajax_search 已失效。站点请求串行且每两次至少间隔 1.5 秒，避免触发站点限流。
相对原来源：基于 handahao666-boop/venera_comic_source 的 toomics 1.0.0 独立维护，保留原有发现页、分类、
详情、章节与阅读流程；搜索依赖站点公开内嵌的只读 ES 账号，站点可随时更换，失效时直接报错、不静默返回空列表；
每页 2 个请求、串行、不预取。
```

### 2.5 风险

- 依赖站点公开内嵌的**只读 ES 账号**（每个搜索页都内嵌同一份）。源每次搜索现取、不写死，
  站点轮换时自动跟随；账号被撤时抛「Toomics 搜尋端點已變化/連線失敗」，不会假装没结果。
- 站点限流（见 2.3）。如果哪天有人绕过 `site()` 直连，会立刻重演 TLS 封禁。
- 站点若把 ES 换成同站代理，只需改 `sEsEndpoint` 校验（当前限制必须落在 `*.toomics.com`）。

## 3. `rawdevart`（1.1.2 → 1.1.3）

### 3.1 之前的 B 是误判

阅读页 `https://rawdevart.art/read/ne{id}/chapter-{n}` 对未点 Continue 的访客只渲染
`div.note-hidden` + `div.continue-hidden`，`img` 数量为 0；按钮 `main.js` 里只做两件事：写 cookie
`read=1`（30 天）并重取同一路由。带 `read=1` 后同一页立刻出现 20 个 `img[data-src]`。
但真正取图走的是 `GET /spa/manga/{id}/{num}`，**没有任何门槛**：裸请求（连 UA 都不带）就返回
`chapter_detail.chapter_content`（HTML 片段，`img[data-src]` 齐全）与 `chapter_detail.server`。
当时把「HTML 页 `data-src` 计数 0」当成了「内容要点击才生成」，所以判错。

### 3.2 本版改动

只改 `comic.idMatch`：`https?://[^/]*rawdevart[^/]*/g/ne(\d+)` →
`^(?:https?://[^/]*rawdevart[^/]*/g/ne)?(\d{1,12})/?$`，让裸数字 id、旧 URL、带尾斜杠的 URL 都能识别
（巡检与 `comic.link.linkToId` 传裸 id 时，旧正则直接判失败；正文链路本来就是对的）。
`version` 提到 `1.1.3`，`url` 指向本仓 `sources/rawdevart.js`。

### 3.3 MOD 日志中文文案（候选，可直接用）

```
v1.1.3 本版：修正作品编号识别，纯数字 id 与 /g/ne<id> 链接都能直接打开；正文沿用站点章节接口返回的图片列表。
相对原来源：基于 yuyuyu529/venera 的 rawdevart 1.1.2 独立维护。站点会在阅读页要求先点 Continue，
该门槛只是页面 cookie（read=1），章节接口 /spa/manga/{id}/{章节号} 不受影响，因此不改抓取方式；
保留最新更新、题材筛选、搜索、作品详情与章节阅读，图片按章节下发的 server 主机拼接。
```

## 4. 四段证据（venera-runtime，`check` 单源）

改动前（`local-reports/upstream-dom-check/verify/evidence/before/`）：

| 源 | 结果 | 失败阶段 |
| --- | --- | --- |
| `toomics` 1.0.0 | 20 通过 / 1 失败 | `search.load` |
| `rawdevart` 1.1.2 | 21 通过 / 1 失败 | `comic.idMatch` |

改动后（本包两个候选文件）：

| 段 | `toomics` 1.0.1 | `rawdevart` 1.1.3 |
| --- | --- | --- |
| 搜索 | `search.load` 20 条；`search.load.page[2]` 10 条 | `search.load` 4 条（query `naruto`） |
| 详情 | `comic.loadInfo` 通过 | `comic.loadInfo` 通过（87 章） |
| 章节 | `comic.loadEp` 214 张 | `comic.loadEp` 20 张 |
| 图片 | `image.download` 85211 B / 155725 B，`image.decode` 均通过；缩略图 33010 B 解码通过 | `image.download` 208090 B / 8824 B，`image.decode` 均通过；缩略图 30626 B 解码通过 |
| 其它 | `explore[0..2]` 151 / 9 / 1 条，`categoryComics.load` 135 条 | `explore[0]` 40 条，`categoryComics.load` 40 条，`comic.link.linkToId` = `858829`，`comic.idMatch` = true |

复跑：

```bash
cd E:/Code/local-reports/cli-ci
node bin/venera-patrol.js check toomics   --config E:/Code/local-reports/upstream-dom-check/verify/probe.config.json --json
node bin/venera-patrol.js check rawdevart --config E:/Code/local-reports/upstream-dom-check/verify/probe.config.json --json
```

样本：`toomics` = keyword `love` / comicId `8272` / epId `ep_233367_1`；`rawdevart` = keyword `naruto` /
comicId `858829` / epId `858829/1`。原始报告在 `local-reports/upstream-dom-check/verify/reports/<runId>/`。

另记录一次**瞬时失败**：`toomics` 有一轮 `search.load` 报 `Network request failed: fetch failed`（ES 主机偶发，
站点侧阶段全过），紧接着重跑 22/22 通过；为此加了「ES 传输失败重试一次」。该轮报告留在
`verify/evidence/transient/`。

## 5. 批准后要做的仓库改动（本包不含）

1. `sources/toomics.js`、`sources/rawdevart.js` ← 本目录两份候选文件（原字节，勿改行尾）。
2. `monitor/catalog.json` 增加两条 MOD 条目（`repository: laincat/vensrc`、`name: "… · Vensrc MOD"`
   （沿用现有 MOD 命名惯例）、`version` 同上、`url` 固定到提交、`id`/`sha256` = 上面两个 sha256、
   `runtimeProfile: venerax`、`officialKey: false`）。`url` 里的提交号要等「提交源文件」那次提交之后回填，
   所以这一步通常是两次提交：先提交 `sources/*`，再用该提交号补 catalog。
3. `monitor/source-notes.json` 增加两条按 sha256 索引的说明（内容取上面两份 MOD 文案）。
4. `scripts/subscription_lanes.py` 的 `MOD_KEYS` 加入 `toomics`、`rawdevart`（当前只有 4 个 key，
   与文档里写的 8 个不一致，入 MOD 时一并核对）。
5. `docs/订阅与版本规则.md` 里 MOD 列举的 key 清单补上两个。
6. 发布前按既有流程实拉每个固定地址，校验 200 且字节 sha256 与 `id` 一致（`verify-sources` / `freeze_patrol`）。

## 6. 回滚

- 未入 MOD 前：删掉本目录即可，线上无变化。
- 已入 MOD 后：从 `MOD_KEYS` 与 catalog 撤掉两条，`mods.json` 下次发布自动不再包含；上游原版
  仍在主/扩展订阅里按原规则参与，不影响已安装用户的书架与账号（两个源都没有账号体系）。
