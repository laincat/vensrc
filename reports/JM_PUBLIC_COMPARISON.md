# 禁漫天堂 BB 原版、JMX 与独立增强候选

**本轮保留 BB 原版直引政策，增强候选不进入订阅。** 未证实 JMX 对 BB 有可移植且能改善同章阅读的独有能力。对照时发现两版共有的作品链接解析缺陷，已在 Apache-2.0 BB 原版上独立实现修复。仅用于审阅的 `jm` 1.9.5 保留上游署名、许可和 1.9.4 作者原日志，不引用 JMX 代码，不新增网络目的地或转移凭据。[候选源码](review-only/jm-enhanced/recode-jm.js) · [本版／相对 BB 的日志及上游原文](review-only/jm-enhanced/VERSION.md)

## 同环境、同书、同章

四列都使用 VeneraX 2.3.6 的固定 bootstrap、同一 CLI 与本仓适配层，输入 `火影`／`1485211`／`ep_1485211`，关闭自动签到、无账号。原版记录沿用上一轮即时实测，本次没有重跑 BB。各列执行时间不同，不能把站方响应波动归为版本收益。

| 阶段 | BB 原版 1.9.4 | JMX 2.1.0 | 独立候选 1.9.5，基本阅读 | 同一候选，补验发现与链接 |
| --- | --- | --- | --- | --- |
| 搜索 | 超时 | 80 项 | HTTP 500 | 80 项；首个发现入口 HTTP 错误 |
| 详情 | HTTP 500 | 通过，12 条推荐 | 通过，12 条推荐 | HTTP 错误 |
| 固定章 | 214 个图片入口 | 214 个图片入口 | 214 个图片入口 | HTTP 错误 |
| 正文下载、变换与解码 | 95,024 字节，均通过 | 章节阶段出现后台账号端点；本地在发送前拦截，后续图片未请求 | 95,024 字节，均通过 | 章节无图片，未解码 |
| 官方作品链接导入 | 未声明回调 | 未声明回调 | 基本阅读用例未测 | `comic.link.linkToId` 实际返回 `1485211` |

通过的章节为显式固定样本。本轮候选没有一次同时通过入口、详情、章节、图片下载及解码；两个运行的成功阶段不能拼成一次通过。链接修复已在 VeneraX CLI 验证，安装版系统链接唤起、账号与跨 key 历史迁移均未验证。`jmx` 的原 key 和存储边界继续独立。对生产批次的冻结证据重新执行正常 `publish` 和发行暂存，仍为主 25、扩展 62、MOD 4，内容标签 `rolling-d089cb8b3f4fb454`；本轮未发布。[BB 原版记录](JM_AUTHOR_LIVE.json) · [JMX 实测](JMX_PAIRED_LIVE.json) · [候选两次实测](JM_ENHANCED_LIVE.json)

## Fixed-byte comparison and local regression

**The local fixtures reproduce the shared album-link error on both original builds.** Both originals accept `https://18comic.vip/album/1485211?page=2` in their ID matcher, then request album `1814852112`. Both include the digits from the hostname and the page argument. The candidate passes `1485211` to detail lookup and exposes the same value through the client's `comic.link.linkToId` callback. The synthetic callback and the VeneraX CLI link stage establish the corrected ID. Native window dispatch remains untested. [Candidate and version log](review-only/jm-enhanced/VERSION.md) · [Recorded outputs](JM_PUBLIC_FIXTURES.json)

| Artifact | Fixed revision | Bytes | SHA-256 |
|---|---|---:|---|
| BB-CHICKEN/venera-jm `recode-jm.js` | `5996229a5b7387c66082b19ba5dc5d4e0f3e1aef` | 58,443 | `fc26300c3e48c82eabb670c1a425d02a3e63c98b3ca8c6366a1b0dae5f6ca584` |
| Junkrat9527/venera-sources `jmcomic.js` | `9a82f61848daa18d2bcf4ffbc907e4a19e1a8e29` | 56,930 | `670aadfa410103c0e3606019fffcf9c79a5c25845938a6f0272667dc91afa357` |
| Local `jm` 1.9.5 `recode-jm.js` | BB plus album-link handling, local review metadata and change notice | 58,980 | `2d897209696f94443ed8a53d86641ac3a81a97248c1ee90e701802b8deb840c3` |

BB's pinned recursive tree includes `LICENSE` and has no separate NOTICE file. The bundled Apache-2.0 text is 11,357 bytes, SHA-256 `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`. BB credits the v1.4.0 `venera-app/venera-configs/jm.js` authors. The candidate carries the upstream credit and README notices, a change notice in the script, and the original license. The repository grant is documented at the BB pin. Earlier component provenance is discussed in the prior review. JMX's complete pinned tree has no license/NOTICE or root README, its script identifies no reuse grant, and its embedded update URL names `137syh.github.io/venera-syh`. The local change was written on the BB bytes. JMX served only as a behavioral comparator. The shared URL failure was discovered independently in the reference fixtures. JMX exhibits the same failure and supplied no donor feature or code. The candidate is `禁漫天堂 · Vensrc MOD`, key `jm`, version `1.9.5`, with an empty update URL for local review. [License](review-only/jm-enhanced/LICENSE) · [Upstream attribution](review-only/jm-enhanced/VERSION.md) · [Earlier provenance review](JM_WNACG_MERGE_REVIEW.md)

## Results from synthetic inputs

| Surface | Observed result |
|---|---|
| Search query and pages | All seven option values match (`mr`, `mv`, `mv_m`, `mv_w`, `mv_t`, `mp`, `tf`). `tf` is labeled `最多喜欢` in BB and `最多喜歡` in JMX. Both trim and encode `  a + 漫  ` as `a+%2B+%E6%BC%AB`, default to `mr`, omit `page` for page 1 and append `&page=2` for page 2. Totals 0, 1, 80, 81, 160, 161 yield 0, 1, 1, 2, 2, 3 pages. Each returns the rows supplied for that page. Distinct fixture rows are synthetic. Live result overlap is unknown. |
| Search IDs | For a card with ID `JM12001`, BB returns `12001` and JMX returns `JM12001`. Both return `12002` as a string for numeric input and preserve the fixture's category and subcategory tags. |
| ID matcher and links | Both match numeric IDs, mixed-case `jM` codes, Chinese text with scattered digits, and `车：14 852 11`. Even `123` matches. `hello` fails the matcher but passes through if supplied directly to detail. Neither original declares `comic.link`. BB and JMX misparse even a plain album URL as `181485211`. The candidate recognizes HTTP(S) album links on the two listed hosts, including a trailing slash, query, or fragment. Its link callback returns null for a photo path or lookalike host. The older free-text matcher still operates separately. |
| Full chapter list | The fixture passes an entire out-of-order four-row series through `loadInfo`. Both sort numeric strings numerically, trim named titles, generate a title for a blank or missing name, and use `ep_` plus the row ID. Repeated chapter IDs keep their first key position and last sorted title. The final list contains `ep_33001`, `ep_33002`, `ep_33003`, ending with `Finale`. Empty and null series synthesize `ep_12001`. Generated titles use `话` in BB and `話` in JMX. For the same detail object BB also exposes `isFavorite: true` and JMX omits the field. |
| Chapter selection | Calling `loadEp` with `ep_33003`, `33002`, and null requests chapter IDs `33003`, `33002`, and the album ID respectively. Empty image arrays keep this fixture confined to chapter selection. |
| Errors at the callback boundary | For malformed detail JSON, BB reports `获取漫画详情失败，该漫画可能被服务器限制或下架` and JMX exposes a `SyntaxError`. BB maps injected `无效数据` to `不存在的漫画码` and a supplied unexpected-format error to the same detail message. JMX propagates both messages. Both propagate the injected `HTTP 500`, throw `SyntaxError` on malformed search/chapter JSON, and throw `TypeError` for missing search content or a non-array series. These fixtures exercise callback handling of supplied strings and exceptions. |

**Existing live evidence.** The prior BB 1.9.4 run timed out on search and received HTTP 500 on detail. Independently supplying `1485211/ep_1485211` returned 214 entries and one 95,024-byte image sample decoded. That run did not complete the end-to-end reading path. The offline fixture itself makes zero live requests. The separate JMX measurement with the same BB harness reported 80 search results, 12 detail recommendations and 214 chapter entries. The harness stopped on a background account-endpoint request before the image stage. This separate observation establishes JMX's partial live path; it supplies no evidence for the candidate's link fix. [Prior BB result](JM_AUTHOR_LIVE.md)

## Reproduction

Run from the worktree root with Node 26.12.1. The two `curl` commands obtain pinned GitHub artifacts only. Existing byte-identical files can be passed directly to the runner for a fully offline replay. The runner checks all three digests before using each script, instantiates the actual classes without calling `init`, supplies deterministic `get` and cover stubs, and compares all results against the recorded JSON. The V8 version matters for exact built-in exception wording. [Runner and fixture inputs](review-only/jm-enhanced/compare.mjs) · [Full expected results](JM_PUBLIC_FIXTURES.json)

```sh
cd reports/review-only/jm-enhanced
mkdir -p .inputs
curl -fsSL https://raw.githubusercontent.com/BB-CHICKEN/venera-jm/5996229a5b7387c66082b19ba5dc5d4e0f3e1aef/recode-jm.js -o .inputs/bb.js
curl -fsSL https://raw.githubusercontent.com/Junkrat9527/venera-sources/9a82f61848daa18d2bcf4ffbc907e4a19e1a8e29/jmcomic.js -o .inputs/jmx.js
node compare.mjs .inputs/bb.js .inputs/jmx.js
```
