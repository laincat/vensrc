# 禁漫与绅士漫画：保留 key 与候选取舍

本轮只以 VeneraX 验收。`jm` 和 `jmx` 以同一作品 `1485211`、同一章 `ep_1485211` 再测：`jm` 搜索、详情及章节返回 500；`jmx` 详情取到相同章节及 214 个图片入口，已有请求下载了 100880 字节，但并行匿名请求遇到 401，未完成变换与解码。保留 `jm` 和 `jmx` 的独立 key、地区线路与账号存储。没有经证实可替代或删除的旧 key。`wnacg` 只保留本仓同 key 实现，当前 VeneraX 固定详情遇到挑战；`hentaiclub` 继续作为独立站点处理。下方双端数字来自冻结历史，不参与本轮判定。[本轮实测](VENERAX_ACCEPTANCE.md) · [旧 key 影响与回退](CROSS_KEY_MIGRATION.md)

| 原 key | 订阅与数据迁移处置 |
| --- | --- |
| `jm` | 同 key 刷新或显式选回旧库；保留原账号分区、收藏和 `ep_` 记录。若更换实现后失败，恢复旧库关联和此前保存的 SHA，校验同一作品、章节与页码。 |
| `jmx` | 继续从原 key 获取更新；不得用 `jm` 的同书结果改写来源类型或复制登录。回退使用 JMX 原固定文件与该 key 的历史记录。 |
| `wnacg` | 从旧扩展显式改绑 MOD；会员会话不自动搬迁。需要回退时从旧扩展快照改绑原 key，以 `397513` 检查页码；会员功能在用户本人登录后另验。 |
| `hentaiclub` | 保留独立 key 与文章 URL。没有作品、章节或账号映射证明可迁入 `jm` 或 `wnacg`。 |

## 既有实测与许可取证

**Decision, 2026-12-03 UTC.** Keep `jm` 1.9.4 and `jmx` 2.1.0 separately addressable. Their fixed builds share a JM chapter-ID convention and pass the sampled reading path on both client profiles. A merge would need to preserve existing `key` and chapter references, and the review found neither a demonstrated reading improvement nor a verified grant for copying JMX. Keep the approved independent `wnacg` 1.4.2. Exclude `hentaiclub` from both families. No candidate was built.

## What the fixed samples establish

Labels below replace the actual site identifiers. J-A and J-B are **different albums**. X and Next mean the VeneraX and Venera-Next CLI profiles. The counts come from the archived December 3 dual-profile run. A chapter image count measures directory entries, while the byte count represents one downloaded image per profile. [Client results](../data/client-results.json) · [Filtered stages and immutable pins](JM_WNACG_MERGE_EVIDENCE.json)

| Source and sample | Detail and chapter identity | Search page 1 | Chapter and sampled image on X / Next |
|---|---|---:|---|
| `jm` 1.9.4, J-A | Numeric album A, chapter `ep_A`, strips prefix before chapter request | 80 / 80 | 214 / 214 entries, 100880 bytes each, transform and decode passed |
| `jm` 1.9.2, J-A | Same pair | 80 / 80 | 214 / 214, 95024 / 100880 bytes, both decoded |
| `jm` 1.9.3, J-A | Same pair | 80 / 80 | X chapter HTTP 500, Next 214 entries and 100880 bytes decoded |
| `jmx` 2.1.0, J-B | Numeric album B, chapter `ep_B`, same prefix removal | 80 / 80 | 31 / 31 entries, 125116 bytes each, transform and decode passed |
| Independent `wnacg` 1.4.2, W-A | Numeric gallery aid, fixed input omits chapter. Gallery lookup uses chapter ID when supplied and otherwise uses album ID | 24 / 24 | 131 / 131 entries, 339994 bytes each, both decoded |
| `hentaiclub` 1.0.0, H-A | Full article URL, reads images from article HTML | Challenge on both | Reading path through search unverified |

Both JM fixed scripts construct `ep_` keys from returned chapter IDs and synthesize a single chapter from the album ID when needed. The two fixed samples exercise matching numeric suffixes. They leave multi-chapter cross-source identity, page order, search-result overlap, and preservation of existing library records unverified. One historical byte-length difference on J-A and the transient chapter failure argue against assuming stable image bytes. Equal byte lengths across profiles cannot establish content or URL equality. Neither JM success path exercised image failure recovery. W-A also produced 131 entries and a successful sample decode in the separate MOD client regression. [MOD client regression](MODS_CLIENT_REGRESSION.md)

## Two search pages and public access

Anonymous GETs of search page 1 on `18comic.vip`, `www.wnacg.com`, and `www.hentaiclub.net` each returned 403. Only the JM response contained a recognized challenge marker. Requests stopped at the denials. This run has no fresh result rows, detail IDs, image hashes or second-page results from those hosts.

For all 14 pinned JM-family scripts (official, three BB builds, JMX and nine pending), a fresh offline probe evaluated the URL-building portion of the actual search callback through the line before its first request. With the same spaced keyword and sort option, all 14 encoded the keyword identically, omitted the page parameter on page 1, and added `page=2` on page 2. This covers local routing only. The archived JM client records have one search stage each, so distinct page-2 results and page overlap remain unknown. [Per-pin offline outputs](JM_WNACG_MERGE_EVIDENCE.json)

The independent WNACG adapter sends `p=1` and `p=2`. The earlier independent 1.4.1 online mobile run passed both search pages in both profiles, and desktop and mobile HTML replays each yielded 24 first-page results. Its supplementary series W-B yielded 14 chapter IDs across two **chapter-list** pages. The fixed 1.4.2 run records only the first search page. Hentaiclub 1.0.1 changed its own HTML search route to `?q=…` with `&page=2`, but its archived trial still stopped at a challenge on both profiles. [WNACG mobile evidence](WNACG_MOBILE.md) · [Candidate trials](../data/candidate-results.json)

## Capabilities and potential gains

- **JM and JMX.** Both fixed builds implement search, detail, chapter lists, image transformation, thumbnail handling, ranking and comments. JMX declares additional upstream endpoints. On X its explore and category-option requests failed with 404 and category listing skipped. Next passed those stages. JM 1.9.4 passed the corresponding stages in both profiles. Porting more hosts or a retry handler offers a possible availability gain, but there is no matched failure-and-recovery test or same-album improvement to justify the extra dependencies. JM 1.9.3 also had comment failures on Next despite successful reading. [Client comparison](CLIENT_RESULTS.md)
- **WNACG.** Its independently maintained parser supports desktop and mobile cards, real gallery routes, serial pagination and thumbnail lists. Its site, chapter selection and gallery image pipeline differ from the JM API. Other WNACG implementations were outside the approved independent-only review. [Independent source](../sources/wnacg.js) · [Mobile verification](WNACG_MOBILE.md)
- **Hentaiclub false positive.** Both pinned scripts use a separate host, full article URLs and article-page image extraction. Shared vocabulary or similar display names do not establish common albums, chapters or image delivery. Version 1.0.1 entering the auto-inclusion lane was a discovery classification. The two failed search trials provide no evidence of reading compatibility. [Pending inventory](../data/pending-updates.json)

## Other JM variants

All nine pending builds specify the same fixed input pair J-A / `ep_A`. Most legacy readers pass the supplied chapter argument through to the API. That difference can explain a failed test with a saved prefixed ID even when a source-native numeric chapter would work. These trials directly matter for migration, but cannot establish that every native chapter fails.

| Pending repository | Version | Archived X / Next breakpoint |
|---|---|---|
| ChopDream/venera-source-hub | 1.4.2 | Chapter invalid data / same |
| hea784/venera-configs | 1.4.3 | Chapter 500 / chapter invalid data |
| VComic-org/venera-comic-source | 1.4.3 | Chapter invalid data / same |
| lldaydayhappy/venera-sources | 1.4.3 | Chapter invalid data / same |
| Magentadots/venera-configs | 1.4.3 | Search 404 / same |
| maplessovo/venera-configs | 1.4.1 | Chapter invalid data / same |
| nightcat3254/venera-sources | 1.4.1 | Chapter invalid data / same |
| Taototo/venera-comic-sources | 1.4.1 | Detail 500 / chapter invalid data |
| yuxuanmian/venera-configs | 1.4.3 | Chapter invalid data / same |

Maplessovo trims the supplied chapter and handles a missing ID. Yuxuanmian first tries `comic_read` and falls back for specific HTTP statuses. Both retain a supplied `ep_` prefix. These are potential implementation differences, with no observed fixed-sample recovery. Official 1.4.0 passes the episode ID verbatim and has only an offline routing result here. The inventory also lists an unregistered YongkeDet/V-configs JM reference without an immutable source URL or trial, and an unavailable nukbodu index entry. Neither supports a behavioral or license conclusion. `jmanga` is a distinct catalog key. [Update inventory](UPDATES.md) · [Trial outcomes](CANDIDATES.md)

## License and provenance

The evidence file records the full repository commit, source URL, file SHA-256 and license observations for each of 17 pins. The 16 catalog/pending hashes matched fresh downloads. Official 1.4.0 was fetched at the official index commit and hashed directly. Root license lookups used the exact source revision. Pinned tree or archive filename checks supplemented the lookup, including where the GitHub tree API hit its anonymous rate limit. [Exact pins and license evidence](JM_WNACG_MERGE_EVIDENCE.json)

| Code under consideration | Pin and license finding | Effect on decision |
|---|---|---|
| BB-CHICKEN `jm` 1.9.2 / 1.9.3 / 1.9.4 | All three pins contain the same Apache-2.0 `LICENSE`, blob `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`, SHA-256 `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`. The README also describes personal study and research use. | Strongest explicit repository grant. Reuse would require preserving applicable license and attribution notices, identifying changes, and checking provenance of the specific copied portion. Older pins offer no demonstrated gain over 1.9.4. |
| Junkrat9527 `jmx` 2.1.0 | No license file found in its pinned tree or grant identified in its source or root README. Its embedded update URL points to another publisher. | Code similarity and public availability do not establish a grant to copy its changes. |
| Official 1.4.0 and nine pending JM forks | No applicable reuse license identified at the examined revisions. ChopDream explicitly describes mirroring the official source. | Forking, mirror attribution and site-content notices do not establish a grant for the proposed changes. |
| Independent WNACG and both Hentaiclub pins | No applicable reuse license identified in the reviewed material. | WNACG stays independent. Hentaiclub offers no demonstrated shared-site functionality. |

The remaining evidence that could change the decision is a reproducible gain on the same album and chapter, distinct real results on both search pages, repeated image identity or successful recovery on both profiles, and an attributable license grant for the particular donor code. The present comparison supports retaining the fixed implementations separately.
