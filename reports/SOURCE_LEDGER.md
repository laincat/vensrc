# 源处置账本

记录每个源的最终处置、依据与触发条件；发布批次的实际范围也记在这里，不只写在提交说明里。

## 当前线上

- Release：`rolling-7bbe1bbee1e39959`（2026-12-09T09:28:25Z）
- 三附件：index 22 / extended 65 / mods 13
- 冻结提交 `56d6f223e4e86fa1084caf9f110ecc3479e00be4`；巡检 run 48260979500；同轮访问 run 48262763339
- 订阅契约新增可选字段 `selfHosted`：只在自托管构建上写 `true`，缺失即 `false`。本批 mods 里只有
  `lanraragi` 带这个标记，其余 12 条与 index／extended 全部条目都没多字段
- 回读：三个固定下载地址带随机 query 重新拉取，sha256 与当批 `SHA256SUMS` 逐字节一致
  （index `01807cd2c52ff115…` 7933 B、extended `74fb76975124f6da…` 22383 B、
  mods `a1ab6506ba40fd0a…` 8640 B）；旧 Release `rolling-2bdd7842f79e1430`（474891057）已按流程删除

## 批次范围：rolling-1384fc4b775b899b → rolling-1f265566e03a4b95

- **index 26 → 25**：`wuxian` 从主订阅移入 MOD（1.2.0 → 1.2.1），主订阅没有新增。
- **extended 进**：`kuaikanmanhua` 1.0.0、`laimanhua_split` 1.2.1、`project_gutenberg` 5.0.0。
- **extended 退**：`gravuregalaxy` 2.0.1、`dingmanhua` 1.0.5、`dongmanmanhua` 1.0.6（本轮无合格锁定记录）。
- **extended 说明变更**：`baihehui` 末尾加「需登录」（`picacg` 上一批已带）。
- **mods 8 → 9**：新增 `wuxian` 1.2.1。
- 上述进退都是巡检与规则自动得出的，没有手工改其它 key。

## 批次范围：rolling-1f265566e03a4b95 → rolling-786c7b65e7c9d8c7

- **mods 9 → 11**：新增 `toomics` 1.0.1、`rawdevart` 1.1.3 两个本仓维护构建（见下表）。
- **index 25 → 24**：`toomics` 由主订阅移入 MOD。
- **extended 65 → 62**：`ciyuandao`、`damotu`、`mh1234_fixed`、`baihehui` 本轮因请求超时／前置能力未通过没有锁定记录，
  未收录；`gravuregalaxy`、`photo_deck_aitoda` 本轮恢复收录；`gamersky`、`lcmhx` 仅说明变更。
- 以上进退全部来自巡检与规则，没有手改其它 key；三附件逐地址回读过字节（freeze 的 readback），
  发布后再用带随机 query 的地址复核过 sha256。

## 批次范围：rolling-786c7b65e7c9d8c7 → rolling-be7755cf1587e57e

- **mods 11 → 11**：集合不变，无缺口。
- **index 24 → 24**：`buondua`、`mycomic` 本轮没有合格锁定记录，未收录（`contract_violation`／`anti_bot`／版本门槛）；
  `v2ph`、`yandere` 本轮匿名阅读通过且热度达标，进主订阅。
- **extended 62 → 67**：进 `baihehui`、`ciyuandao`、`damotu`、`dingmanhua`、`dongmanmanhua`、`lizimh`、`mh1234_fixed`；
  退 `gravuregalaxy`、`guazi_manhua_v2`（本轮 `search.load` `auth_required`，见轮次记录）；`lanraragi` 仅说明变更。
- `lizimh` 这条是本次要办的：站点 2026-11-04 全站接口下线后，上游出现改用新域名的变体（1.2.5），
  旧变体仍指向已 `NXDOMAIN` 的域名。旧构建没有手动删除，靠巡检按规则掉出。
- 以上进退全部来自巡检与规则，没有手改其它 key；三附件逐地址回读过字节（freeze 的 readback），
  发布后再用带随机 query 的地址复核过 sha256。

## 批次范围：rolling-be7755cf1587e57e → rolling-a8ecc8d5f122454a

- **mods 11 → 12**：新增 `lanraragi`（`Lanraragi · Vensrc MOD` 1.3.2），无缺口。
- **extended 67 → 67**：`lanraragi` 由扩展移入 MOD；`gravuregalaxy`、`guazi_manhua_v2` 本轮恢复收录，
  `dingmanhua` 本轮仍无锁定（`image.download` 请求超时，属瞬时类）。
- **index 24 → 24**：`buondua`、`mycomic` 本轮恢复收录；`v2ph`、`yandere` 本轮无锁定
  （`search.load` 反爬拦截／请求超时），按规则暂不收；这两个 key 与上一批的进出互为镜像，是抽样差异。
- 以上进退全部来自巡检与规则，没有手改其它 key；三附件逐地址回读过字节（freeze 的 readback），
  发布后再用带随机 query 的地址复核过 sha256。

## 批次范围：rolling-a8ecc8d5f122454a → rolling-2bdd7842f79e1430

- **mods 12 → 13**：`hentaifox` 1.0.0（上游 `hgnbh/sw`）改为本仓维护的 `HentaiFox 系列 · Vensrc MOD` 1.0.1，
  由 index 移入 MOD：只改搜索参数选择（`hentaifox.com` 用 `q`，`imhentai.xxx`／`hentaiera.com` 仍用 `key`），
  其余字节与上游 1.0.0 相同；`toomics` MOD 1.0.1 → 1.0.2：站点把 ES 结果内联进 `searchResult.hits`，
  改为直读并降为每页 1 个请求，旧 ES 路径保留作回退，串行与 `minGapMs=1.5s` 不变。
- **index 24 → 22**：`hentaifox` 移入 MOD；`copy_manga_multi_accounts` 本轮无锁定（`comic.loadEp` 网络错误）。
- **extended 67 → 65**：`hentaifox` 移入 MOD；`damotu`、`dongmanmanhua`、`lcmhx` 本轮无锁定
  （`image.download` 请求超时／`comic.loadEp` 需要登录），`dingmanhua` 恢复收录。
- 以上除两条 MOD 外全部来自巡检与规则，没有手改其它 key；三附件逐地址回读过字节（freeze 的 readback），
  发布后再用带随机 query 的地址复核过 sha256。

## 批次范围：rolling-2bdd7842f79e1430 → rolling-7bbe1bbee1e39959

- **订阅契约新增可选字段 `selfHosted`**，缺失即 `false`。本批不是重新取样：用同一轮巡检
  （run 48260979500、同轮访问 48262763339、config 提交 `680fbaa`）按修好的白名单重冻结一次，
  条目选取、分层与 MOD 集合不变。
- **index 22 → 22、extended 65 → 65**：一条都没动，两个附件字节与上一批完全相同
  （`01807cd2…`、`74fb7697…`）。
- **mods 13 → 13**：只有 `lanraragi` 的条目多了 `selfHosted: true`，其余 12 条一个字段都没多；
  mods 从 `96f5e906…` 变为 `a1ab6506…`。
- 原来的缺口：`monitor/catalog.json` 早就有 3 处 `selfHosted: true`，但巡检候选、冻结与账号增量三处
  字段白名单都没带上它，线上 mods.json 一条 `selfHosted` 都没有——客户端拿不到「这是自托管、别自动装」
  的标记，Nekularity 与 VeneraX 里的自托管处理成了死代码。现三处统一走
  `cloud_audit.subscription_row()`；发布白名单与冻结前的逐条核对都按「只在为真时写 `true`，缺失即 false」
  判定，写 `false` 也算错。
- 测试：`self_hosted_test.py` 的 `test_published_entries_carry_self_hosted_only_when_true`（自托管必带、
  普通条目必不带）与 `test_subscription_contract_fields_are_shared_by_every_producer`（三处白名单同源，
  白名单收进多余字段或写成 `false` 直接拒），冻结侧 `freeze_patrol_test.py` 的
  `test_release_rows_carry_the_self_hosted_marker_only_when_true`。

## 批次轮次记录

### rolling-2bdd7842f79e1430：采用 48260979500（单轮，无换轮）

本批是人工批准的 MOD 版本更新，清单提交 `680fbaa`（`hentaifox` 1.0.1、`toomics` 1.0.2 与新的
`MOD_KEYS` 13），巡检 run 48260979500、同轮访问 run 48262763339。两个 MOD 构建同轮核心链路通过：
`hentaifox` 搜索 20 条／章节 30 张／图片 168462 B 解码通过；`toomics` 搜索 20 条／章节 214 张／图片解码通过。

**瞬时软限流记录（本地四段证据阶段，不当作改版证据）**：`toomics` 1.0.2 的第一次单源试跑里，
`search.load` 拿到 140 B 的 `text/html`（HTTP 200，4.1 s）并抛「Toomics 搜尋端點已變化。」；
间隔 30 s 重跑同一候选，18/18 阶段通过，搜索返回 20 条、`maxPage=2`。该现象是站点对短时间密集探测的
软限流空响应，既不构成接口改版的证据，也不影响改版结论；它证明的是「串行 + 每次至少 1.5 s 间隔」确实必要
（改版后搜索从每页 2 个请求降到 1 个，频率更低）。原始记录：`local-reports/quality-audit-20261209/pack/reports/e492272d-…`。

### rolling-a8ecc8d5f122454a：采用 48205840937，比较过 48202533833

两轮跑在同一份清单上（`48638db` 与 `5232f51` 的 `monitor/` 字节相同，后者只多了一句说明拼接的修正），
差异只有三处，都在 extended：

| key | 48205840937（采用） | 48202533833（未采用） |
| --- | --- | --- |
| baihehui | 有锁定 | 无锁定：`search.load` `auth_required` + `comic.loadEp` `stage_timeout` |
| lcmhx | 有锁定 | 无锁定：`search.load` `auth_required`，`image.download` `http_error` |
| photo_deck_aitoda | 有锁定 | 无锁定：`search.load` `contract_violation`，另有 `rate_limited` |

判定依据：

- 未采用轮的失败都掺着瞬时类（`stage_timeout`、`http_error`、`rate_limited`），采用轮同构建全部通过，
  按「只为瞬时类换轮」采用锁定更多的一轮；`auth_required` 是这几条记录里混合出现的类别，按实记录，
  下一轮若连续稳定出现再按 C 处理。
- `dingmanhua` 两轮都没有锁定（`image.download` 请求超时），本批不收录，属瞬时类，恢复即自动回归。


### rolling-be7755cf1587e57e：采用 48198127703，比较过 48196344276

两轮跑在同一份清单上（`147535b` 与 `8afd28b` 的 `monitor/` 字节相同，只有脚本与文档不同），
差异如下（类别取自 stage 的 `category`）：

| key | 48198127703（采用） | 48196344276（未采用） |
| --- | --- | --- |
| fourkhd | 有锁定（passed） | 无锁定：`search.load` `stage_timeout`（20 秒后 worker 被终止），后续阶段 `dependency_failed` |
| fourkhd_cosplay | 有锁定：`search.load` `http_error`，核心阶段之后 `image.download` 走 `recovered` | 无锁定：`timeout`／`source_timeout` 贯穿全阶段 |
| buondua | 无锁定：`search.load` `contract_violation`（另有 `anti_bot`） | 无锁定：`search.load` `contract_violation` |
| mycomic | 无锁定：三个构建全是 `anti_bot`／`credentials_missing` | 1.2.0 有锁定（`partial`，同样是 `credentials_missing`） |
| gravuregalaxy | 无锁定：`search.load` `auth_required` | 有锁定（`rate_limited`，失败在非核心阶段） |
| guazi_manhua_v2 | 无锁定：`search.load` `auth_required` | 有锁定（passed） |

判定依据：

- 采用轮的差异主要在 `fourkhd`：未采用轮是纯 `stage_timeout`／`source_timeout`，属瞬时类，而它是主订阅 key。
  按「只为瞬时类换轮」采用锁定更多的那一轮。
- `buondua`、`mycomic` 两轮都是稳定类（`contract_violation`、`anti_bot`、版本门槛），采用轮未收录与换轮无关。
- `gravuregalaxy`、`guazi_manhua_v2` 在采用轮是 `auth_required`（稳定类），未采用轮分别是限流与通过。
  按规则不拿另一轮掩盖，本批按实不收录；下一轮复核，若连续 3 轮仍是 `auth_required` 就按 C 记录（需登录），
  不再等恢复。
- 其余 key 两轮一致。

### rolling-786c7b65e7c9d8c7：采用 48090320714，比较过 48093701942

两轮跑在同一份清单上（`be39be63` 及其后的状态提交），记录 260 个构建，两轮差异如下（类别取自 stage 的 `category`）：

| key | 48090320714（采用，97 个锁定） | 48093701942（未采用，96 个锁定） |
| --- | --- | --- |
| baihehui | 无锁定：`search.load` `auth_required`（需登录）+ `comic.loadEp` `timeout` | 完全一致，同一构建同样两类失败 |
| damotu | 无锁定：`search.load` `timeout`、`explore` `source_timeout`（worker 被终止） | 同左，同类超时 |
| ciyuandao | 无锁定：`image.download` `timeout`（两次 10 秒超时） | 有锁定（匿名，status failed，失败在非核心阶段） |
| mh1234_fixed | 无锁定：`categoryComics.load` `contract_violation`（列表为空）+ `comic.loadEp` `timeout` | 有锁定（匿名，status failed） |
| fourkhd | 有锁定（passed） | 无锁定：`explore[1].load`、`comic.loadInfo` `timeout` |
| jm | 有锁定（main，status failed，非核心阶段失败） | 无锁定：三个构建的 `search`/`explore`/`categoryComics` 全是 `http_error`（「服务器临时不可用 (500)」） |
| picacg | 有锁定（extended + 同轮账号阅读证据） | 无锁定：匿名 `search.load` `auth_required`、`explore` `config_error`（Not logged in），且该轮账号证据没有落盘 |

判定依据：

- 不采用 48093701942 的直接原因是它多丢了 `jm`（三个构建全部 5xx，`http_error`）和 `fourkhd`（纯 `timeout`），
  两者都属于瞬时类；`jm` 是主订阅 key，丢掉影响最大。
- `picacg` 按新规则单独点名：未采用轮里它是 `auth_required`/`config_error`，属稳定类。但它是需登录源，
  匿名路径本来就失败，收录靠同轮账号证据——上一批和采用轮都是同一构建加阅读证据，说明这轮是账号证据没落盘，
  不是站点回归。以后遇到同类情形必须像本条这样写明，不能只挑更绿的一轮。
- `baihehui` 两轮表现一致（`auth_required`），属**稳定变化**（站点搜索改为需登录），本次未收录与换轮无关；
  它长期在 extended 里标「需登录」，下一批账号证据到位即可回归，否则按 C 记录。
- `damotu`、`ciyuandao`、`mh1234_fixed`、`fourkhd` 的失败都是超时或空列表，属瞬时类，不另挂任务：
  巡检每轮重测，恢复即自动回归；只有连续 3 轮以上仍不在、且原因为稳定类时才单独上报。

规则本身见 [`docs/巡检与自动化.md`](../docs/巡检与自动化.md) 的「轮次选择与冻结说明」。

### 记录格式：使用 `--allow-missing-mod` 时

冻结命令里显式列出缺口后，在当批的「批次轮次记录」下按这个格式补一笔（缺几个 key 就几行）：

```markdown
### <内容标签>：采用 <runId>，比较过 <另一轮 runId>

- 冻结命令：`python scripts/freeze_patrol.py --root <检出> --output <暂存> --allow-missing-mod <k1,k2>`
- 缺口（与 manifest.modGaps / evidence.modGaps 一致）：

| key | 本轮失败类别（stage category） | 是否瞬时 | 依据 |
| --- | --- | --- | --- |
| toomics | `timeout`（search.load）、`source_timeout`（explore[3].load） | 是 | 同一构建上一批通过，本轮只有超时；站点限流已知 |
| <k2> | `contract_violation`（categoryComics.load） | 否 | 列表返回空且换成 `keywords` 备选词也为空，按稳定失败处理 |

- 判定：缺口全部为瞬时类，按规则放行，主／扩展照常发布；若出现"否"，该 key 按 C 记录并停止放行。
- 复核：Release 说明含「本批 MOD 缺：toomics（timeout，瞬时）」；三地址回读与逐 key 日志照常。
```

要点：缺口行必须与 `--allow-missing-mod` 参数、`manifest.modGaps` 三者完全一致；类别直接抄 stage 的 `category`，
不要自己归类；"是否瞬时"以 `TRANSIENT_CATEGORIES`（`timeout`／`source_timeout`／`http_error`／`connection_reset`／
`rate_limited`）判定，出现稳定类就不该用这个参数放行。

## 逐 key 处置

| key | 定性 | 处置 | 依据 |
| --- | --- | --- | --- |
| wuxian | 源 bug（选择器） | 已入 MOD 1.2.1，线上生效 | 站点卡片改为 `<a class="cu-card">`，旧选择器全落空；改后搜索 29 条、章节 53 张、图片下载解码全过 |
| mangakuro | 样本 | 样本词改 `one piece`，不发版 | `/search` 增删尾斜杠结果一致；`one piece` 1 条、`火影` 0 条 |
| mxs | 样本 | 样本词改 `love`（火影留备选），不发版 | 容器内抓页：`love` 26 KB、40 个 `.mh-item`；四个中文词都是 5 KB、「共找 0 个相关内容」 |
| toomics | A（端点可直连）2026-12-08 改判 | 已入 MOD 1.0.1，随 `rolling-786c7b65e7c9d8c7` 上线 | 搜索是 `GET /tc/webtoon/get_search_data_v2` → `POST https://osh.toomics.com/toons_tc_prod/_search`（查询与只读 Basic 凭据由站点下发）；无登录／验证码／DOM；四段 22/22（本地 `5b673d06`，CI 巡检 48090320714 全阶段通过）。**原 B 属误判**：页面里的 `sEsQuery` 只是侧栏模板，真正查询由接口下发，把「结果区没有服务端渲染条目」当成了必须执行页内 JS |
| gamersky | C（站点无搜索） | 保留订阅，说明加「站内无搜索，仅支持分类浏览」；不摘 | 列表页 200/26 KB/56 个 manhua 链接可用；`/search` 404、`so.gamersky.com` 只回 7 KB JS 外壳 |
| lcmhx | C（搜索地址由页内 JS 生成） | 同上；图片需 Referer 可单修，但不解决门槛 | 表单 `action="/lcsearch/-------/"` + `onSubmit="return qrsearch();"`；五种直连全 404，无 `__NUXT_DATA__` |
| rawdevart | A（端点可直连）2026-12-08 改判 | 已入 MOD 1.1.3（仅修 `comic.idMatch`），随 `rolling-786c7b65e7c9d8c7` 上线 | `/spa/manga/{id}/{章节号}` 裸请求（无 UA／无 cookie）即回 `chapter_detail.chapter_content`（`img[data-src]` 齐全）与 `server` 主机；图片 URL 无签名／时间戳；四段 22/22（本地 `9a4d51b4`，CI 巡检 48090320714 全阶段通过）。**之前判 B 属误判，原因是用 `data-src` 计数 0 当成了需点击**：阅读页的 Continue 只是 `read=1` cookie 门槛，实际取图走章节接口 |
| lizimh | A（新域名变体可用） | 已入 extended 1.2.5，随 `rolling-be7755cf1587e57e` 上线；旧构建不手动删 | 站点 2026-11-04 全站接口域名下线后，旧域名 `ai.xajtl.com`、`ai.qsmm.fun` 仍是 `NXDOMAIN`（DoH `Status:3`），`Walter498/Walter` 2.33.27 本轮 7 个网络阶段全是 `dns_error`；上游 `LX7kM9/venera-configs` 1.2.5 改用 `https://mh.lizimh.net`（网页 `https://www.lizimh.com`）。按源自己的签名规则（`md5(signPrefix+path+t) → lzsign`）实测 health／configv2／home/data／search.full 四个端点 200（15 B／21.7 KB／27.4 KB／9.9 KB，`data.search_full` 19 条）；巡检四段：搜索 → 详情 → 章节 78 张 → 图片下载并解码（本地诊断与 CI 巡检 48198127703 一致） |
| lanraragi | 自托管（用户自填实例地址与 API Key） | 转 MOD：`sources/lanraragi.js` 1.3.2（只改默认实例地址），随 `rolling-a8ecc8d5f122454a` 上线；上游 1.3.1 的 `holdBack` 已关，改为以 MOD 代替 | 2026-12-09 巡检（push `8afd28b` 触发的 48196344276 轮）：两条构建契约级均通过，演示实例当时可达（CLI 1.2.1 `failed`／1.3.1 `partial`），对外均记 `selfhosted-unverified`，只进扩展。演示实例 `lrr.tvc-16.science` 只是示例，其结果不是健康结论：源码声明 `api`／`apiKey`，基址归一化（去尾斜杠、补 scheme）、`${base}/api/...` 拼接、`Authorization: Bearer`（base64 UTF-8）请求头与 `start` 分页约定都在，`source.load`／`configuration.apply`／`settings` 通过；观察期满不再作为切换依据，改为「契约级验证 + 人工拍切口」；**已定：转 MOD 1.3.2，观察期关闭（见下）** |
| picacg / baihehui | 需登录 | 说明末尾「需登录」 | 匿名搜索为空；无同轮账号凭据 |

### lanraragi：转 MOD 1.3.2（待随本批发布）

- 原因：默认 `settings.api` 指向别人的社区演示实例 `http://lrr.tvc-16.science`，默认把用户流量送给第三方
  既不稳当也不礼貌；改成 LRR 自己的默认端口 `http://127.0.0.1:3000`。改了字节，按规则归本仓维护的 MOD。
- 上游：`LX7kM9/venera-configs@f45875e9…` 的 `lanraragi.js` 1.3.1，字节 sha256 `8ba7bc81…`。
- 本仓：`sources/lanraragi.js` 1.3.2，36987 B，sha256 `0430c6574690ce69df7bcf859d9612a313cbef2d1dca1127526bcca90962ae26`，
  固定于 `laincat/vensrc@6fd3421`；清单条目与 `MOD_KEYS`（11 → 12）在 `34c3fad`。
  相对上游只有 3 行：`name`／`version`（含行尾注释）两行元数据 + `settings.api.default` 一行行为改动；
  反向替换后与应用上游逐字节相同。`url` 仍指上游 jsDelivr，与其他 MOD 不同，改它需要新版本 + 新批次。
- 版本为什么不是 1.0.0：官方基线里 `lanraragi` 是 1.1.0，`excluded_official` 会拒收版本 ≤ 官方基线的同 key
  构建（MOD 也走这条），1.0.0 会被发布闸门排除；按 MOD=上游+1 的既有编号取 1.3.2。
- 验收：按自托管口径只做契约级（`source.load`、`api`／`apiKey` 声明、基址归一化、URL 拼接、请求头、分页），
  对外状态记 `selfhosted-unverified`，不拿演示实例的通与不通当证据。
- **观察期关闭**：上游 1.3.1 的 `holdBack` 已关掉——以 MOD 1.3.2 代替。清单里仍然保留上游 1.2.1／1.3.1
  两条（不手删，让它们按规则自然不被选中），订阅里同 key 只留本仓维护版 `mods.json` 的那一行。
  发布随本批一起出：`rolling-a8ecc8d5f122454a`，mods 11 → 12。
- 材料：`reports/mod-candidates/20261209/`（`changes.diff`、`contract-check.mjs`、日志文案、交接清单）。

## 机制

- 端点探针记录（两个 A 类源的请求形状、响应片段、脱敏 curl 复现、toomics 站点限流实测）：
  本机留档 `local-reports/upstream-dom-check/ENDPOINTS.md`（未随仓发布）；MOD 审核材料在仓内
  [`reports/mod-candidates/20261208/`](mod-candidates/20261208/README.md)。
- `loginRequired`：说明末尾加「需登录」。
- `selfHosted`：自托管源只做契约级验收（`source.load`、`api`／`apiKey` 设置项声明、`configuration.apply`，
  加上源码里的基址归一化、URL 拼接、请求头与分页约定），对外状态统一记 `selfhosted-unverified`：
  演示实例能读通不改成通过，读不通也不判失败；强制进扩展订阅，不参与自动收录与自动摘除。
  说明末尾自动加「自托管：需自行填写实例地址（与 API Key），默认值仅为示例；不可达不代表源失效」。
  **演示实例本轮核心链路全通也不算验收证据**：它只是社区示例机，证书、限流、实例上的档案都与用户自己的实例无关，
  结果只进报告的「仅参考」列，不参与冻结判定。真要“可用”证据只能自己起实例（compose 一个 Lanraragi、
  两个档案、跑四段），做法与待办写在 [`docs/巡检与自动化.md`](../docs/巡检与自动化.md#三类源的验收差异)。
- `searchUnavailable`：说明末尾加「站内无搜索，仅支持分类浏览」；两者可同时生效。
- `holdBack`：照常巡检与出报告，但不参与本轮选择，已发布版本继续生效。
- `verify-sources`：巡检前与发布前逐个 GET 固定地址，要求 200 且字节 sha256 等于锁定值。

## 发布操作要点

- `approved_commit` 必须是完整 40 位提交；短 sha 会直接 `Invalid approval inputs`。
- 公开回读 `latest/download` 走 CDN，切 Latest 后需要 2–3 分钟；回读不一致就对同一批准重新派发，不要改内容。
