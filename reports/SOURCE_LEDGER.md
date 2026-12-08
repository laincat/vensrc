# 源处置账本

记录每个源的最终处置、依据与触发条件；发布批次的实际范围也记在这里，不只写在提交说明里。

## 当前线上

- Release：`rolling-1f265566e03a4b95`（2026-12-08T09:47:50Z）
- 三附件：index 25 / extended 65 / mods 9
- 冻结提交 `1742f73b1569996cf2c6b3a802743c59c8ab248e`；巡检 run 48030729580；同轮访问 run 48032485577

## 批次范围：rolling-1384fc4b775b899b → rolling-1f265566e03a4b95

- **index 26 → 25**：`wuxian` 从主订阅移入 MOD（1.2.0 → 1.2.1），主订阅没有新增。
- **extended 进**：`kuaikanmanhua` 1.0.0、`laimanhua_split` 1.2.1、`project_gutenberg` 5.0.0。
- **extended 退**：`gravuregalaxy` 2.0.1、`dingmanhua` 1.0.5、`dongmanmanhua` 1.0.6（本轮无合格锁定记录）。
- **extended 说明变更**：`baihehui` 末尾加「需登录」（`picacg` 上一批已带）。
- **mods 8 → 9**：新增 `wuxian` 1.2.1。
- 上述进退都是巡检与规则自动得出的，没有手工改其它 key。

## 逐 key 处置

| key | 定性 | 处置 | 依据 |
| --- | --- | --- | --- |
| wuxian | 源 bug（选择器） | 已入 MOD 1.2.1，线上生效 | 站点卡片改为 `<a class="cu-card">`，旧选择器全落空；改后搜索 29 条、章节 53 张、图片下载解码全过 |
| mangakuro | 样本 | 样本词改 `one piece`，不发版 | `/search` 增删尾斜杠结果一致；`one piece` 1 条、`火影` 0 条 |
| mxs | 样本 | 样本词改 `love`（火影留备选），不发版 | 容器内抓页：`love` 26 KB、40 个 `.mh-item`；四个中文词都是 5 KB、「共找 0 个相关内容」 |
| toomics | B（需执行页内 JS） | 不提交半成品，证据留档 | `ajax_search` 回整页 HTML；搜索入口 `/tc/webtoon/search_v2` 只内嵌 ES 查询 `sEsQuery`，结果区无服务端渲染条目 |
| gamersky | C（站点无搜索） | 保留订阅，说明加「站内无搜索，仅支持分类浏览」；不摘 | 列表页 200/26 KB/56 个 manhua 链接可用；`/search` 404、`so.gamersky.com` 只回 7 KB JS 外壳 |
| lcmhx | C（搜索地址由页内 JS 生成） | 同上；图片需 Referer 可单修，但不解决门槛 | 表单 `action="/lcsearch/-------/"` + `onSubmit="return qrsearch();"`；五种直连全 404，无 `__NUXT_DATA__` |
| rawdevart | B（章节点击门槛） | 源改动不提交 | `idMatch` 已可收纯数字 id（详情通过），但正文页需点 Continue，`/spa/*` 无章节接口 |
| lanraragi | 升级观察中 | 继续用 1.2.1；1.3.1 标 `holdBack` | 1.3.1 修掉搜索 400；观察期满后清掉 `holdBack` 即可切换 |
| picacg / baihehui | 需登录 | 说明末尾「需登录」 | 匿名搜索为空；无同轮账号凭据 |

## 机制

- `loginRequired`：说明末尾加「需登录」。
- `searchUnavailable`：说明末尾加「站内无搜索，仅支持分类浏览」；两者可同时生效。
- `holdBack`：照常巡检与出报告，但不参与本轮选择，已发布版本继续生效。
- `verify-sources`：巡检前与发布前逐个 GET 固定地址，要求 200 且字节 sha256 等于锁定值。

## 发布操作要点

- `approved_commit` 必须是完整 40 位提交；短 sha 会直接 `Invalid approval inputs`。
- 公开回读 `latest/download` 走 CDN，切 Latest 后需要 2–3 分钟；回读不一致就对同一批准重新派发，不要改内容。
