# 源处置账本

记录每个源的最终处置、依据与触发条件；发布批次的实际范围也记在这里，不只写在提交说明里。

## 当前线上

- Release：`rolling-786c7b65e7c9d8c7`（2026-12-08T15:43:56Z）
- 三附件：index 24 / extended 62 / mods 11
- 冻结提交 `60e7d87e0512280a054ff44a7ee2ecf2933f5438`；巡检 run 48090320714；同轮访问 run 48092604374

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
| lanraragi | 升级观察中 | 继续用 1.2.1；1.3.1 标 `holdBack` | 1.3.1 修掉搜索 400；观察期满后清掉 `holdBack` 即可切换 |
| picacg / baihehui | 需登录 | 说明末尾「需登录」 | 匿名搜索为空；无同轮账号凭据 |

## 机制

- 端点探针记录（两个 A 类源的请求形状、响应片段、脱敏 curl 复现、toomics 站点限流实测）：
  本机留档 `local-reports/upstream-dom-check/ENDPOINTS.md`（未随仓发布）；MOD 审核材料在仓内
  [`reports/mod-candidates/20261208/`](mod-candidates/20261208/README.md)。
- `loginRequired`：说明末尾加「需登录」。
- `searchUnavailable`：说明末尾加「站内无搜索，仅支持分类浏览」；两者可同时生效。
- `holdBack`：照常巡检与出报告，但不参与本轮选择，已发布版本继续生效。
- `verify-sources`：巡检前与发布前逐个 GET 固定地址，要求 200 且字节 sha256 等于锁定值。

## 发布操作要点

- `approved_commit` 必须是完整 40 位提交；短 sha 会直接 `Invalid approval inputs`。
- 公开回读 `latest/download` 走 CDN，切 Latest 后需要 2–3 分钟；回读不一致就对同一批准重新派发，不要改内容。
