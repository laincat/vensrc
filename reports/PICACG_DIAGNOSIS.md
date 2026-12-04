# 哔咔 1.0.6：生产缺席原因与最小资格候选

**建议保留官方原脚本，仅给这一固定构建增加「需登录」的扩展资格。** 当前匿名收录规则下它应当缺席；账号任务证明通过登录后能完成阅读。若采纳，应向用户明确需要其本人账号；此处不随订阅提供账号、授权或会话。生产三件不在本次改动中。[单条预览](picacg/extended-entry.json) · [生产任务公开回执](picacg/public-receipt.json)

候选只接受同一生产工作流运行及同一次尝试，要求目录、来源、源码 SHA、账号白名单、CLI 与 VeneraX 身份相符。匿名失败必须符合已知未登录特征，独立脱敏账号记录须按顺序通过登录、搜索、详情、章节、正文下载和解码。超过 24 小时、两个完成时间相差超过 3 小时、未来时间、其它匿名错误或证据不完整，都不能获得例外。原始匿名状态在锁中仍记为 `failed`，账号验证依据独立记为 `readingProof`。账号任务限 main，审阅分支不执行该任务。

**同输入离线验收。** 原样回放 47153793768 的历史记录得到生成器的主 24／扩展 69，未新增条目，因为旧产物没有内嵌 `runAttempt`。另在临时副本中为两侧补入由 GitHub 作业清单核对的 attempt 1，模拟新生产者字段后重新生成、暂存，主索引字节相同，扩展仅多一个 `引用源：venera-app/venera-configs；需登录` 的条目（24／70）。这一步是兼容性回归，不是新账号实测或获准发布的快照。现网仍是 28／64／4；将来若另获批准且相对该版仅追加本条，才会是 28／65／4。

**待决定的是订阅口径。** 坚持匿名可读则无需改代码，继续缺席；接受单源登录例外则可审阅本候选，在后续受信 main 同轮产物达到条件后再单独决定发布。依赖站点账号的有效性会使资格随轮次波动，旧结果不得续期。现有授权无需重新提供密码。

**Picacg was selected for patrol. It missed both generated subscription channels at the anonymous reading gate.** The isolated account job passed the reading chain on both profiles. That job supplies diagnostic evidence only. The public rolling release had a separate, frozen approval covering four other keys and was already live before patrol finished.

## Build and catalog identity

At main `48f0d09`, `monitor/catalog.json` has exactly one `picacg` build. It is the official original, priority 10, primary `venerax`, verification `venera-next`, empty settings overrides, tracked by `hea784/venera-configs` and `yelongyue197-svg/venera-sources`. The official fallback rule admits the original to consideration when the reviewed catalog has no community build for its key. The three community trials in `reports/CANDIDATES.md` are outside that catalog. Both 1.0.7 trials failed anonymous search on both profiles. The 1.0.13 trial failed anonymous search on VeneraX and required app 2.0.0 on Next.

The pinned official index declares `Picacg`, `picacg`, `picacg.js`, `1.0.6`. The script declares the same name, key and version, `minAppVersion = "1.0.0"`, and a jsDelivr self-update URL ending in `venera-configs@main/picacg.js`. The catalog fetches the immutable commit `a04e05591f7832f7166d6660546613c114d6738a`. Its 30,822 source bytes hash to `a404719b7f3f338911dd0a8a77a73fc50c6aa22048cf6458413f7b5a5a9d152b`, matching the catalog ID, catalog SHA-256 and both jobs’ source records. [Official index](https://raw.githubusercontent.com/venera-app/venera-configs/a04e05591f7832f7166d6660546613c114d6738a/index.json) · [Pinned source](https://raw.githubusercontent.com/venera-app/venera-configs/a04e05591f7832f7166d6660546613c114d6738a/picacg.js)

## 匿名 401 与本轮 `Not logged in` 的区别

2026-12-03 16:23 UTC 的独立匿名样本在同一源码上搜索「火影忍者」，记录一笔搜索请求返回 HTTP 401，后续章节未请求。生产任务 47153793768 使用的是「火影」；其公开匿名回执记录 `auth_required`／`Not logged in`，部分发现入口归为 `config_error` 但消息仍为 `Not logged in`。不把早一次的 HTTP 状态码移植到后一份脱敏回执。源码有登录态检查，含登录要求的返回不能视为站点故障。已核授权的 VeneraX 回执另行判断。

## Production evidence

All times are UTC on 2026-12-03. Run `47153793768` used `a148f02`. Candidate review `144422157429` succeeded 16:42:37–16:42:43, anonymous patrol `144422266347` succeeded 16:42:46–17:00:00, isolated account patrol `144422266567` succeeded 16:42:46–16:44:50, and report/subscription generation `144434582966` succeeded 17:00:03–17:00:17. The generated commit was `bb3cd74`. CLI `dd6ded39844e` ran VeneraX 2.3.6 and Venera-Next 1.18.0 profiles. Picacg’s anonymous probes started at 16:48:01.112 and 16:45:52.980 respectively. Account results were timestamped 16:44:46.360499 and anonymous results 16:59:55.120097. [Production run](https://github.com/laincat/vensrc/actions/runs/47153793768)

| Stage (identical outcomes on both profiles) | Anonymous | Authenticated |
|---|---|---|
| `runtime.load`, `source.load`, `configuration.apply`, `configuration.capabilities`, `category`, `settings` | Passed | Passed |
| `account.login`, `favorites.loadComics` | Skipped, `credentials_missing` | Passed |
| `search.load`, `categoryComics.load`, `categoryComics.ranking.load` | Failed, `auth_required`, `Not logged in` | Passed |
| `explore[0..4].load` | All five failed, `config_error`, `Not logged in` | All five passed |
| `comic.loadInfo`, `comic.loadEp`, `comic.loadComments`, `comic.onClickTag` | Skipped, `missing_input` | Passed, including three tag calls |
| `comic.onImageLoad`, `comic.onThumbnailLoad` | Skipped, `missing_input` | Passed |
| `image.download` | Skipped, `dependency_failed`, episode produced no images | Passed |
| `image.decode`, `thumbnail.download`, `thumbnail.decode` | No stage recorded | Passed |
| `account.reLogin` | Skipped, `missing_input` | Skipped, `missing_input` |
| `account.logout`, `favorites.addOrDelFavorite`, `comic.likeComic`, `comic.sendComment`, `comic.likeComment` | Skipped, `mutation_disabled` | Skipped, `mutation_disabled` |

**Sample provenance.** Both jobs used the sole catalog input `keyword = 火影`, with no configured comic or episode ID. Anonymous search failed and yielded no usable ID. Account search, other list calls, detail and episode passed. The deidentified record preserves stage outcomes and durations but omits return values and call arguments. The chosen ID, title, chapter, page count, which list supplied the ID, image/thumbnail byte counts and decoded dimensions are unavailable. A search-returned ID cannot be attributed from these records. Authenticated image download/decode took 391/62 ms on VeneraX and 279/60 ms on Next. Each authenticated source finished `partial` with 28 passed stages, six skips and zero failures. [Anonymous records](../data/client-results.json) · [Deidentified account records](../data/account-results.json)

**Decision and credential boundary.** `cloud_audit.publish` ranks one catalog record per key and tests `core` on the primary anonymous result. It requires a passed/recovered list entry plus source load, detail, episode, image download and decode. Only core successes reach channel assignment (`passed` to main, other qualifying statuses to extended). Picacg had `corePassed=false` on both profiles. Its key is absent from the generated main (24 rows), extended (69) and lock (93). The reviewed account plan binds `PATROL_AUTH_PICACG` to that exact build. Only the isolated account step supplies site-scoped username/password credentials to its worker. Publication validates the sanitized account report separately. This review used the committed deidentified records, with no secret access or account artifact download. [Eligibility implementation](../scripts/cloud_audit.py) · [Account plan](../monitor/accounts.json) · [Sanitizer](../scripts/account_patrol.py) · [Workflow](../.github/workflows/patrol.yml)

## Public latest

Direct membership checks of all six public JSON assets yielded zero `key == "picacg"` rows. Counts below are in `index.json`, `extended.json`, `mods.json` order.

| Public release | Published UTC | Asset rows | Picacg matches |
|---|---|---|---|
| [Previous `rolling-7fa5ce36435a0eeb`](https://github.com/laincat/vensrc/tree/0a3f5c0d6c9f79a11d4838c2834f145a13ca6d4e/reports/batches/jm-original-1.9.4) | 16:05:12 | 26 / 62 / 4 | 0 / 0 / 0 |
| [Latest `rolling-81e82523a37eff89`](https://github.com/laincat/vensrc/releases/tag/rolling-81e82523a37eff89) | 16:42:54 | 28 / 64 / 4 | 0 / 0 / 0 |

Manual release run `47153816020`, job `144422259631`, succeeded 16:42:45–16:42:59. It validated the exact delta from the previous public assets against approved snapshot `ec5e246`: `hitomi` and `jcomic` in main, `Komiic` and `goda` in extended, identical MOD bytes. Picacg was already absent from the baseline and had no approved addition. The later patrol commit updated repository subscriptions independently. [Release job](https://github.com/laincat/vensrc/actions/runs/47153816020/job/144422259631) · [Delta validation](../scripts/publish_approved.py) · [Approved keys](../scripts/official_four.py)
