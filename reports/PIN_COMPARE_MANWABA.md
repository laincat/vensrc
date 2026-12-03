# 漫蛙吧 paired pin review

**Recommend 1.0.9 for an explicit same-key extended-channel update.** Both fixed builds decoded all 74 pages of `火影忍者原画集` (`58100`), chapter `全一卷` (`1135662`), in the same order. The candidate removes five legacy API redirects on this reading path and moves the cover request off an IP endpoint. The control still reads the chapter successfully. [Per-request hosts and statuses, ordered manifests, page hashes and dimensions](PIN_COMPARE_MANWABA.json)

## Source identity

The moved row in `data/source-update-review.json` resolves from `YongkeDet/venera-configs` to `YongkeDet/V-configs`, default branch `main`. The default head on 2026-12-03 was `8d024ea276e7cbbb13748ced23c073edc999ef50` (2026-12-02 05:47:29 UTC). The old root filename returned 404 at that head. Both fixed files declare `manwaba_imagefix`. The separate `manwaba` catalog key belongs to another source.

| Build | Immutable ref | File | Bytes | SHA-256 |
|---|---|---|---:|---|
| 1.0.7, 漫蛙吧（图片修复版） | `1205b22129ba226413084a0a292a9daa532a15c7` | `manwaba_fixed.js` | 25,183 | `7cd57c562c3cc36fc69e07ff77f71ce09448a131fca766741264dda4d6b678d2` |
| 1.0.9, 漫蛙 | `8d024ea276e7cbbb13748ced23c073edc999ef50` | `sources/manwaba_fixed.js` | 40,886 | `a68504cd686a4cba2eec8a8cedd5c1107a2ff4be11d40b604b6a070fe69d71fd` |

The candidate file last changed at `2e92ff4f680cce0696c35aebbac4f19f3eafe343` on 2026-12-02 04:28:16 UTC. `index.json` last changed at `6284b3b94698486da0e264bc6a01071990c2335b` at 05:38:07 UTC that day. The feed row names the moved path, matching version and key. The JSON includes both feed entries and feed hashes. [Pinned candidate feed](https://github.com/YongkeDet/V-configs/blob/8d024ea276e7cbbb13748ced23c073edc999ef50/index.json)

## Anonymous reading result

The two runs started at 09:23:23 UTC on 2026-12-03 in separate temporary runtime directories. Both executed the source callbacks using the checked VeneraX 2.3.6 bootstrap and parser bridge under Node v26.12.1. The candidate used explicitly initialized declared API and image defaults. Both used `loadInfo`, `loadEp`, `onImageLoad`, the source's response callback and the local runtime image decoder. The check retained host/status observations, digests and dimensions. Image bytes stayed in memory. Native Flutter screen rendering was outside this run.

| Observation | 1.0.7 | 1.0.9 |
|---|---|---|
| Details and episode | 5 × `mwuu.cc` 301 → `manwauu.cc` 200 | `manwabc.cc` 200, with concurrent official route discovery |
| Chapter manifest | 74 entries | Identical host and path digest at every position |
| Body requests | 74 × `tu.mhttu.cc` 200, zero redirects | Same host, statuses and redirect count |
| Transformed image files | 74 local decodes, 8,773,592 bytes total | Identical transport hash, file hash and dimensions at every position |
| Duplicate files within chapter | 0 | 0 |
| Cover, separate thumbnail callback | `52.128.238.250:5367` 200 | `tu.mhttu.cc` 200 |

The public chapter metadata lists one chapter, `picCount=74`, `isVip=false` and `coin=0`. The cover is a 270 × 348 preview, 16,567 bytes on both builds, SHA-256 `d7aaf0804b49346744d12e40d76deed163bb75082e718af3a1c9b79b74d4a956`. It matches zero body-file hashes. The 74-page result counts only chapter requests. The paired result establishes exact file equality and excludes repetition of that known preview. It does not identify visually similar recompressions or validate every depicted page against an independent edition.

| Reader page | Dimensions | File bytes | Post-callback SHA-256 on both builds |
|---:|---|---:|---|
| 1 | 800 × 1128 | 66,092 | `9d1ad8ba87eaa2d69b5739d5a97410517d44aabb51770bde0eff2f068f4e6805` |
| 37 | 800 × 573 | 117,880 | `d141d1936f9298b3a5fa97299641beef801ae748a37fa1a444f96cc96918f909` |
| 38 | 800 × 573 | 125,372 | `edf0def3e6b58f965534302971f75a25a9428e72ac5aa6843736932f5a9342a0` |
| 74 | 800 × 1139 | 39,704 | `ce0934a4d9e3934c590e10ada5d206f5fcd53f4f21b59dca16967c93c1857118` |

## Anonymous keyword search

On 2026-12-03, both fixed scripts returned **火影忍者原画集 (`58100`) first on page 1** through the public VeneraX `search.load("火影", [], page)` entry. Each run used a fresh anonymous state directory and the same bridge and default routes as the reading test. No book ID was supplied to search.

| Search observation | 1.0.7 | 1.0.9 |
|---|---|---|
| Reported `maxPage` on pages 1–4 | 4 throughout | 4 throughout |
| Returned items on pages 1–4 | 50, 50, 50, 45 | 50, 50, 50, 45 |
| Unique IDs across all pages | 195 | 195, identical order on every page |
| Target occurrences | Once, overall rank 1 | Once, overall rank 1 |
| Search HTTP route on each page | `manwaxu.cc` 301 → `manwauu.cc` 200 | `manwabc.cc` 200 directly |

Each run stopped at the last advertised page. The 194 other results were counted and compared by ID in returned order. Their detail pages, chapter availability and reading access were outside this search check. The 50-item requests succeeded throughout, leaving the smaller-page fallback unexercised. This comparison covers the fixed keyword and default search options. Both runs requested only search and source route-discovery metadata. [Per-page ID digests, ranks and request traces](PIN_COMPARE_MANWABA.json)

## Coverage and rollback

1.0.9 initializes route discovery from `mwmw.cc` and `manwami.cc`. Background discovery overlaps foreground calls, so stage labels in the trace indicate the active reader operation at request creation. Its settings expose an API selector, an image host selector and manual refresh. The source can rewrite image hosts, send `image_source`, and fetch additional chapter-list pages when the server caps the first response. This single-chapter fixture exercised the default route and cover rewrite. Alternate image hosts, failure-driven route switching, manual refresh, capped multi-chapter pagination, other chapters and restricted works remain unverified.

If default routing, chapter order or decoding regresses after a separately approved update, restore the extended entry to the exact 1.0.7 ref, original root path and SHA-256 in the table. The old moving URL now returns 404 at the reviewed head. The immutable control URL supplied the verified rollback bytes. [Immutable rollback source](https://raw.githubusercontent.com/YongkeDet/venera-configs/1205b22129ba226413084a0a292a9daa532a15c7/manwaba_fixed.js)
