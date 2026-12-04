# 跨 key 异名站点核查 / Cross-key site inventory

本轮逐字节去重后共有 881 个固定构建：目录 244 个，当前待审 521 个，仅历史快照出现 116 个。候选试跑账本与当前待审的哈希完全重合。37 条未登记索引记录和 89 条新仓库线索另计。

当前仅按 VeneraX 验收。下述读取结果来自固定快照中的 X 巡检记录；候选账本的历史汇总状态单独标记。三个非焦点组合做了独立复核。爱飒漫画和看漫画使用相同业务接口，两个源在 VeneraX 上均通过了同一漫画和章节的读取。4KHD 两源使用同一业务站，但保存的 ID 格式不同。两组各涉及两个已选 key，潜在净减各 1；代码授权和迁移仍待核实。崩坏3 两源使用相同作品页和章节路径，旧适配器未通过读取。下表其余域名命中仅作候选线索。栗子漫画使用的腾讯域名属于辅助服务，已排除该关联。

Frozen first-parent history through `27ebf3d2dfd818562d686aa3f90d1b05b56d5846`. Catalog metadata says 2026-10-24. Discovery was captured 2026-12-03T03:03:17.449375+00:00 and the candidate ledger 2026-12-03T03:22:00.477040+00:00. Git change snapshots establish membership over time. Per-candidate check dates can precede the ledger date.

The catalog has 244 builds and 239 distinct keys. The three subscriptions select 98 builds. Discovery has 521 pending builds. The 521 candidate records overlap 521 pending hashes. Only 38 were tested this round. Unregistered index mentions (37) and new-repository search clues (89) are retained verbatim in the snapshot manifest, outside the build denominator. Neither set supplies verified build bytes.

Exact-byte union across snapshots: **881 SHA-256 builds**. Verified adapter bytes available for 881. Each URL and snapshot occurrence remains attached to its hash. The row tables count builds, including multiple builds of one key.

| Latest membership | Resolved | Suspect | Unmapped | Total |
|---|---:|---:|---:|---:|
| catalog | 6 | 235 | 3 | 244 |
| historical only | 0 | 78 | 38 | 116 |
| pending | 0 | 394 | 127 | 521 |

Resolved is restricted to the six fixed builds in the three independently reviewed pairs below. Suspect includes static-only domain matches. The domain dictionary comes from the site mapping and the explicit additions in the script. Suspect includes conflicting domains, unclassified endpoint literals and key-only mapping hints. Unmapped means none of these signals were available. Dynamic configuration can hide genuine pairs. A domain match identifies a service for review and leaves mirror ownership, catalog equivalence, session behavior and ID conversion open. Image hosts, referers, arbitrary URL strings and display names do not establish identity.

## Distinct-name cross-key domain leads (24)

Each row requires two distinct keys with different recorded display names. Counts show static domain hits by membership, including suspect builds. Confirmation applies only to the exact reviewed pair hashes. Historical includes only hashes absent from all three latest inputs. Gain is the maximum reduction in selected keys if compatibility were independently established.

| Business domain | Keys across snapshots | Catalog | Pending | Historical | Selected key gain |
|---|---|---:|---:|---:|---:|
| 4khd.com | 4khd_24_21d7d1, fourkhd, fourkhd_cosplay, photo_deck_4khd | 2 | 2 | 0 | 1 |
| 8comic.com | comicabc, source_64_2e309a, wuxian | 1 | 2 | 1 | 0 |
| ac.qq.com | acqq, qq_comic_official, qq_comic_official_v1, source_26_c5541c, tencent_comics, tencentcomics | 1 | 6 | 0 | 0 |
| baozimh.org | baozi_external, source_02_e3ec7f | 0 | 2 | 0 | 0 |
| buondua.com | buondua, buondua_15_095853 | 1 | 1 | 0 | 0 |
| cn.webmota.com | cw_57_cc4798, personal_baozi | 0 | 2 | 1 | 0 |
| comic.acgn.cc | acgncc, source_38_17bca1 | 1 | 1 | 0 | 0 |
| comic.bh3.com | 3_31_7d315c, bh3 | 2 | 1 | 0 | 0 |
| dogemanga.com | dogemanga, source_45_d76464 | 1 | 1 | 0 | 0 |
| dongmanmanhua.cn | dongman, dongmanmanhua, m_47_c0f177, source_36_d33fb7 | 1 | 4 | 0 | 0 |
| everia.club | everia_14_efa23b, everiaclub | 1 | 1 | 1 | 0 |
| ikmmh.com | ikmmh, ikmmh_v2 | 2 | 10 | 2 | 0 |
| kanman.com | isamanhua, kanman, legacy_kanman, m_52_1d77ca | 3 | 6 | 0 | 1 |
| komiic.cc | Komiic, komiic_cc, komiic_multi | 1 | 4 | 0 | 0 |
| mangacopy.com | source_05_1be182, source_61_acb91b | 1 | 1 | 0 | 0 |
| manhuagui.com | ManHuaGui, manhuagui, source_33_05aedf, source_74_9820b5 | 2 | 7 | 0 | 0 |
| manmanapp.com | m_37_824ad0, manman, source_42_481e60 | 1 | 2 | 0 | 0 |
| manwa.me | manwa, source_56_3ebb0b | 0 | 2 | 4 | 0 |
| mkzhan.com | a_62_528fe9, mkzhan | 1 | 4 | 0 | 0 |
| mwuu.cc | manwaba, manwaba_imagefix | 1 | 2 | 0 | 0 |
| taomanhua.com | legacy_taomanhua, m_63_d6913d | 1 | 1 | 0 | 0 |
| webtoons.com | webtoon, webtoon_71_d28205, webtoon_us_68_3131e7, webtoons_zh_hant | 4 | 1 | 0 | 0 |
| xmanhua.com | x_30_465fc5, x_m_29_6ee1ce, xmanhua, xmanhua_comics | 1 | 5 | 0 | 0 |
| zymk.cn | m_51_4e1530, zymk | 2 | 0 | 0 | 0 |

## Selected non-focus pairs

1. **爱飒漫画 / 看漫画**. Both extended adapters call `m.kanman.com/api/getchapterlist` and `/api/getchapterinfov2`. Archived VeneraX results show that each adapter passed details, chapter and image decode with the same book `107289` and chapter `1`. A public chapter-list GET returned 49 entries for 我是大仙尊 (book name in the publisher’s chapter path). The chapter titled `第1话 仙界至尊，都市重生` has numeric `chapter_id=1628093` and `chapter_newid=1`. This is one selected-key reduction candidate with a demonstrated common sample. [Publisher chapter list](https://m.kanman.com/api/getchapterlist?product_id=1&productname=kmh&platformname=wap&comic_id=107289) · [isamanhua fixed source](https://raw.githubusercontent.com/YHQY-Dev/venera-sources/b84b58ad0935df124b38a12f2d6e369d0715ff32/isamanhua.js) · [kanman fixed source](https://raw.githubusercontent.com/Junkrat9527/venera-sources/9a82f61848daa18d2bcf4ffbc907e4a19e1a8e29/kanman.js)

2. **4KHD / 4KHD Cosplay**. Both set their business base to `www.4khd.com`. Archived VeneraX results show that both adapters passed detail, chapter and image decode. Main stores numeric post `72628` and episode `0`. Extended uses slug `iron-hand-calling-beast-meiko-yagi-the-light-bearer` and episode `gallery`. Their samples cover different inputs. The public post check returned non-JSON, leaving title equality and numeric-to-slug migration unverified. The pair represents one conditional selected-key reduction. [fourkhd fixed source](https://raw.githubusercontent.com/meaninglesslyy/venera-config/5f4407e0b06ebc2d5a5f66b219ade6f07b20a290/real_person_photo_book/4khd.js) · [fourkhd_cosplay fixed source](https://raw.githubusercontent.com/6678670jsy/venera-sources/ec8383dc51c3b13be2dfb9f4576c3edb57629704/4khd_cosplay.js)

For these four fixed sources the inline scan found no license grant. Each repository returned 404 for `LICENSE`, `LICENSE.md` and `COPYING` at its pinned commit. Code reuse permission is unestablished. The observed reading stages leave favorites, login and stored-ID migration untested.

**Suspect selected pair.** The selected 漫蛙吧 adapters share fixture `58100` / `1135662`. One uses `manwali.cc/api`. The other uses `mwuu.cc/api` and `manwaxu.cc/api`. The shared fixture and historical mapping warrant a same-title and chapter comparison across these exact endpoints. The gain table gives no credit for this possible mirror pair. [manwaba fixed source](https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/3349bdd9cb92554826c179e70216eb7f46660d4b/manwaba_fixed_v113.js) · [manwaba_imagefix fixed source](https://raw.githubusercontent.com/YongkeDet/venera-configs/1205b22129ba226413084a0a292a9daa532a15c7/manwaba_fixed.js)

**False-positive control.** 栗子漫画 embeds a mobile Tencent reader alongside its own service API. Its `m.ac.qq.com` literal handles external Tencent data. Lizimh has its own API and remains independent of the Tencent cluster. Its inventory state remains suspect.

## Independently checked control and candidate

The fixed 崩坏3 pair demonstrates service overlap across distinct names. The KadishJoey adapter builds `/book/{bookid}/{chapterid}` and expects URL-like IDs. The handahao adapter defines the same book route, extracts numeric card IDs and accepts `ep_1`. A public GET of book `1001` returned HTTP 200 with title `逃离长空篇—《崩坏3》IP站` (body SHA-256 `32ba7ed0e5cf4458d05b485be8751f0fc3f00eb8cabe6aefa59c99ddb465fb8f`). Chapter `1` returned HTTP 200 with title `序章 琪亚娜·出击—《崩坏3》IP站` (`084822b61ce54cf8698bebe1cffbdaf2ab03c10b8eebbadf3d68c6826c2329d8`). [Book](https://comic.bh3.com/book/1001) · [Chapter](https://comic.bh3.com/book/1001/1)

The archived VeneraX run passed details, chapter and image decode on `bh3` with `1001` / `ep_1`. On `3_31_7d315c` the VeneraX run stopped before details. The `bh3` source declares Apache-2.0. The other source lacks an inline license marker and the GitHub license endpoint returned 404 at its fixed revision. The adapted code and reading history therefore need separate permission and compatibility review. [bh3 source](https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/a59bdea5b75b00f3770c2b831ef830aac05cc67e/bh3.js) · [3_31_7d315c source](https://raw.githubusercontent.com/KadishJoey/venera-json/180044b426aa2772be5633f511e876ddf8b347f0/3_31_7d315c.js)

## Reproduction and evidence

Run `python scripts/site_merge_inventory.py` from this checkout with full Git history. `--refresh` re-extracts line-numbered endpoint fields and inline license markers from SHA-verified fixed source text. Neither mode executes adapters. The offline report reuses the checked-in extraction. Public control pages are point-in-time observations and may change.

Join `data/site-build-inventory.jsonl` to `data/site-adapter-evidence.jsonl` by full SHA. Each location maps an input name to zero-based indices in `data/site-inventory-snapshots.json`. Read the original row at the indicated Git revision and input path for repository, filename, tracker, review reason and sample. VeneraX is the sole client in the current acceptance policy. Client samples and candidate profile fields contain archived VeneraX evidence. The separately labelled `historicalLedgerOutcome` preserves the original aggregate decision for chronology only. A search keyword is only an input. Most profiles omit returned titles and chapter lists. A missing stage or license marker supplies no positive evidence.
