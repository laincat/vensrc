# Subscription decisions at `2ee17a5`

**Keep all 27 main and 65 extended keys at their current pins.** Six selected external keys have a changed or moved upstream implementation worth holding separately. Seven same-key Apache-2.0 forks offer concrete import features for review. The evidence supports zero cross-key mergers. The complete decision table gives one row per selected main or extended key, including the immutable source URL, full digest, monthly ranks, actual search and reading result, IDs, route evidence, related keys, upstream comparison and disposition. [92-row decision table](DECISIONS_2EE17A5_KEYS.csv)

## Membership and byte-level crosscheck

| Production at `5be681c` | Current main | Current extended | Current MOD | Currently absent |
|---|---:|---:|---:|---:|
| Main (23) | 6 | 16 | 1 | 0 |
| Extended (75) | 21 | 48 | 1 | 5 |
| Previously absent | 0 | 1 | 0 | — |
| Total | 27 | 65 | 2 | 5 |

The 94 distinct lock keys equal the union of the three subscriptions. The 92 decision rows exclude `hot_manga` and `wnacg`, both selected as MODs. Of 93 keys shared with production, 91 retain identical subscription entries across all fields after removing channel affiliation. Both MOD entries change `name`, `version`, `url` and `description`. Compared with the 27/69/2 preview at `c6dd461`, 64 extended keys stay and `lcmhx` enters. Five leave extended. `cycomic` and `yemancomic` encountered authorization requirements at detail and episode, `manhua178` at body-image download. `dingmanhua` timed out downloading the image and `guixiu_pic` timed out loading the episode. Compared with `ae6badf`, only the two MOD descriptions change. [Membership diff by key](ROUND_47063583529_KEYS.csv) · [Change and sample record](ROUND_47063583529.md)

| Fixed artifact | SHA-256 |
|---|---|
| `subscriptions/index.json` | `498536ccc85066d959ad50518e66a2ee5b85e20931a2a475c1595dade1b1a0bf` |
| `subscriptions/extended.json` | `8147606734be28a11b5fbc2dd27cf2bd1f2f68a634d82f77faf7aaa6ebf9b823` |
| `data/sources.lock.json` | `3de953b986b6ca83d80e7fdd734284bed661c64e69778c47ce36505552849d9a` |

## What the availability columns establish

The December 3 08:21 UTC patrol has 244 build records. Every selected digest matches the runtime source digest, key and VeneraX profile. Core requires source load, a working search/explore/category entry, detail, episode, body download and decode. All 94 selected builds passed core. **53 of the 92 decision rows carry a failed full report and a successful body read.** The stage columns identify the operation that failed. Search succeeded on 52 keys (including `ehentai` through `search.loadNext`) and failed on 40. An alternate discovery entry qualified each of those 40. [Exact stages and policy](../data/client-results.json) · [Core predicate](../scripts/cloud_audit.py)

| Channel | Full passed | Full partial | Full failed | Core passed |
|---|---:|---:|---:|---:|
| Main | 6 | 5 | 16 | 27 |
| Extended | 18 | 10 | 37 | 65 |
| MOD | 1 | 1 | 0 | 2 |

The CLI used the VeneraX 2.3.6 bootstrap in a limited anonymous sample. Rows record the actual keyword, sample IDs, returned episode-image count and downloaded byte count where supplied. A blank episode ID means the sample record supplied none. `reading_sites` comes from the patrol record. `static_endpoint_literals` comes from the earlier adapter inventory and may include an API or local endpoint. Neither field establishes which CDN edge served an image. Regional availability, complete catalogs, alternate routes, account sessions, paid access and cross-key history migration remain unverified. Existing Windows UI migration evidence covers the two same-key MODs. [Patrol run](https://github.com/laincat/vensrc/actions/runs/47063583529) · [Migration review](CROSS_KEY_MIGRATION.md)

Each monthly cell gives Tranco rank / CrUX bucket / Semrush visits / response status, followed by the archived qualification. September and October use Q2K34 and 7462X. Two consecutive high months qualify the main channel. `—` means unavailable, and a Semrush 404 supplies no estimate. The two ranking series overlap and share a site denominator across sibling keys. These data describe site popularity. Availability comes from the separate December samples. `related_key_leads` combines mapped sites, static host intersections, case variants, normalized name containment and the reviewed Copy family. These are leads across 881 historical/catalog/pending digests, including superseded variants. Sparse names and dynamic routes limit detection. Matching IDs in one sample still leave source-key, shelf, settings, downloads and login migration open. [Monthly inputs](../data/popularity/monthly.csv) · [Site map and coverage](SUBSCRIPTION_MEMBERSHIP_REVIEW.md) · [Inventory scope](SITE_MERGE_INVENTORY.md)

## Upstream currency and the additional `lcmhx` check

The earlier audit examined 98 production digests across 28 repositories, finding 90 byte-identical, seven changed in place and one moved. Of the 91 overlapping ordinary keys, 85 remain byte-identical, five changed in place and one moved. The two other changed production entries are `hot_manga` (now MOD) and `yemancomic` (now absent). The direct `lcmhx` probe brings the ordinary total to 86 byte-identical, five changed and one moved. Each ledger row links the compared immutable upstream file and gives its digest. The upstream time horizon for the original 98 remains the recorded December 3 lookup. [Pin and default-branch comparisons](../data/source-update-review.json)

| Held key | Actual difference and reason to retain current pin |
|---|---|
| `ffppt` | 1.0.3 → 1.0.8 changes cover-byte probing, cache keys and concurrent cover fill. A core pass accompanies a new-host review. |
| `hachiraw` | 1.0.0 → 1.1.1 adds category pagination and a latest list. Feed says 1.1.0. The candidate was rejected. |
| `xiutaku` | 1.1.0 → 1.2.0 adds persistent cover mapping and title lookup. Candidate full report failed and disposition was rejected. |
| `private_drmh3` | 1.0.0 → 1.0.2 removes a category group and reorders progress/sort inputs. Exact updated bytes lack execution evidence. |
| `private_myhl` | 1.0.1 → 1.0.2 changes display name and version only. Candidate rejected, with no reading gain established. |
| `manwaba_imagefix` | 1.0.7 → 1.0.9 moves from `YongkeDet/venera-configs/manwaba_fixed.js` to `YongkeDet/V-configs/sources/manwaba_fixed.js`. The old path at the new HEAD returned 404. The new file adds route discovery, image-host settings and multi-page handling. Its digest lacks a corresponding run. |

**Keep `lcmhx` extended.** On 2026-12-03 UTC the GitHub API resolved `coldnighten/venera-configs` default branch `main` to `01719d2b363e3a9874839b19a100f2105c13c6e3`. The public releases endpoint returned `[]`. The pinned feed (5,136 bytes, SHA-256 `1b5b58c22a0a9b026a4c5dbe6ad07726d5fb75da6c52446922e99a867b1d2e2e`) lists one `lcmhx`, file `lcmh.js`, version 1.0.1. The file declares that key and version. Its 13,850 bytes hash to `095a6b7f72176785c3460d536977a713722ae3dbf3eddbda7e0067e6f3bdcfd7`, matching the lock and executed digest. Both rank months were unknown. Search for 火影 returned 404, explore and category loaded, `36347` / `1` yielded 123 images, and one 270,065-byte body image decoded. Thumbnail download returned 403. The stored reading site is `lcmhx.cc`. The run contains no regional comparison. [Fixed source](https://raw.githubusercontent.com/coldnighten/venera-configs/01719d2b363e3a9874839b19a100f2105c13c6e3/lcmh.js) · [Fixed feed](https://raw.githubusercontent.com/coldnighten/venera-configs/01719d2b363e3a9874839b19a100f2105c13c6e3/index.json) · [Public releases API](https://api.github.com/repos/coldnighten/venera-configs/releases?per_page=1)

## Decisions for high-value families

| Family | Current observation | Decision and migration risk |
|---|---|---|
| Copy | Both selected keys read `huoyingrenzhetedian`, six images. Multi-account used bare UUID `09a0024c-e0fb-11e8-a1df-00163e0ca5bd`, found 27 results and downloaded 352,578 bytes. Web routes used `ep_` plus that UUID, found 16 and downloaded 417,413 bytes. Both decoded. | Keep both main. API CDN region 0/1 means overseas/mainland. Web filter 0/1/2 means Japanese/Korean/Western works. Per-account shelves, web line choice and URL-style converter history have distinct semantics. Earlier 1.4.8 WebP and search gains lack applicable combined redistribution rights or proven recovery of a complete chapter list. |
| JM | Locked `jm` decoded 100,880 bytes from a 214-image chapter on `1485211` / `ep_1485211`, search 80. `jmx` decoded 125,116 bytes from 31 images on `1484511` / `ep_1484511`, search 404. The current reads used different albums. | Keep both main. An earlier same-album retest had incomplete reads. A shared prefix and `cdnhjk.net` do not map account state, API pools or numbered image shunts. BB-CHICKEN has a pinned Apache license; the reviewed JMX changes lack an applicable grant. |
| WNACG | Current MOD 1.4.3 searched 24 results and decoded 339,994 bytes on album `397513`, 131 images. The earlier WNACG challenge belongs to another run/build. | Keep same key in MOD, outside the 92. Same-key UI rebinding preserved sampled page/shelf but cleared source data. Hentaiclub uses separate post URLs; membership/login and region parity remain unverified. |
| Manhuagui | The selected `ManHuaGui` and second catalog digest `a5bf6c633e0c…` both decoded 187,134 bytes on `20224` / `233848`. Selected search returned 10 and chapter returned 58 images. `area` is a work tag. | Keep selected main pin. Five pending `ManHuaGui`/`manhuagui` variants have historical core passes. A case-sensitive key or Taiwan route can change history lookup and catalog coverage. No evidenced complementary gain on these paired IDs. |
| Komiic | Neither catalog key qualified. `komiic_multi` discovered `9145` / `238269` on search 愛, passed detail, then hit episode `auth_required`. `komiic_69_259947` failed search and lacked both IDs. September/October were hold/hold for the `.com` brand; the multi-account run recorded `.cc`. | Hold outside both channels. Eleven pending `Komiic`/`komiic`/`komiic_cc` builds have five historical VeneraX core passes, three with a passing ledger disposition. Those summaries supply no matched episode or transferable session. |

[Copy observations and rights](COPY_MERGE_REVIEW.md) · [JM/WNACG grants and earlier paired tests](JM_WNACG_MERGE_REVIEW.md) · [Catalog and candidate histories](../data/candidate-results.json) · [Current observations](../data/client-results.json)

## Complementary improvements for parent review

A fresh static comparison verified both downloaded SHA-256 digests for all eight pending, file-license-marked variants sharing a selected key in the 881-build inventory. Seven pairs carry `SPDX-License-Identifier: Apache-2.0` in both files and Keiyoushi attribution. Each donor adds a `linkToId` callback absent from the selected file. The seven donor files below resolve under LX7kM9 commit `dbdbb6c9b3b5f626971610da763eb0775aa609c2`; the ledger contains each base pin. The probe prints full donor URLs, digests and unified diffs. Preserve attribution, license and modification notices for a derivative. A candidate's historical core pass covers its sampled reader; it supplies no native dispatch or failure-recovery result for the added feature. [Donor tree](https://github.com/LX7kM9/venera-configs/tree/dbdbb6c9b3b5f626971610da763eb0775aa609c2) · [License text and reviewed BH3 fixture](OTHER_SITE_MERGE_REVIEW.md)

| Key | Verified addition and selected sample | Parent disposition |
|---|---|---|
| `bh3` | Book/chapter share links resolve a parent numeric work. Base read `1001` / `ep_1`; existing offline fixture covers this callback. | Strongest existing review candidate. Hold for native dispatch. |
| `xkcd` | Numeric strip link import; selected sample `3314` / `strip`. | Count once with the parallel xkcd review. Its separately hashed, stricter implementation completed a live X read. |
| `namicomi` | Title link import; episode parser now accepts bare IDs and 6–12 characters. Base read `73hLs8EN` / `ep_EiiT84c6`. | Review import and episode compatibility independently; widened validation needs old-history examples. |
| `mikagogo` | Gallery import plus fallback to share images, Open Graph and linked image files. Base read `8506` / `gallery`. Historical donor full profile passed. | Import is separable. A fallback image needs comparison with the intended page; a social preview may differ. |
| `terrahistoricus` | Topic-qualified work import, bounded image lookup retries and changed time formatting. Base read `terra-historicus:3114` / `ep_1565`. | Preserve topic when importing; retry recovery and timestamp changes have no paired outcome. |
| `toomics` | Numeric toon extraction from Traditional Chinese episode paths or query parameters. Base read `8272` / `ep_233367_1`. | Review public-link dispatch with the existing catalog locale and chapter ID. |
| `zazhimi` | Legacy `.com` magazine URL import. Base reads `.net`, sample `26613` / `full`. | Hold until the same ID is verified across hosts. |
| `cxc` | The marked pending file is older 1.0.3, selected is 1.0.4. The text comparison includes comments, metadata and list labels. The selected file lacks a file-level grant in the inventory. | Hold. A string mentioning MIT in a bundle gives insufficient evidence of adapter-wide rights or a complementary reader gain. |

### Exact additional review pins

These six independent, immutable evidence pins add one measured operation each. The selected build lacks `linkToId`. For each alternative, the isolated reviewed callback returned the selected work ID from its test URL, accepted the ID under `idMatch`, and returned null for `/about`. All six historical execution URLs also downloaded byte-for-byte identically to the listed donors. Mikagogo has a full passed X trial. The other five have full failed trials with X core passed. The trial summaries do not identify which URL was imported or which work was read. The pin table records complete URLs for base, donor, historical execution and run, date, full/core status, test URL, return value, declared domains and raw wrong-host behavior. [Pin and callback evidence](DECISIONS_2EE17A5_LINK_PINS.csv) · [Callback verifier](../scripts/review_links_2ee17a5.py)

| Exact key and display name | Selected SHA-256 | Alternative SHA-256 |
|---|---|---|
| `xkcd` · xkcd 中文 | `dc79b8b0721d51f51e6e764ecc7ad54e6e7b8ce25b0dd888f9709f310de18416` | `c3d3c183e9ce9c8893791710a4e55cd72c2fc2cca7788b35d592e7274b6a7269` |
| `namicomi` · NamiComi 中文 | `58374211f1bd2fdc04b877d21ff487b104b09954bc23eddc91660af7c0ecfee4` | `33d61a5ad8a096741fbc71ab121e71afba71f3b7227cf7dd5450181a02adc329` |
| `mikagogo` · 米卡插画 | `cb3c96f259cf31e7688aa309866e3e7a43489211c84684d3151d444afb6c51ed` | `f7f9d5a98833949f086a342a1e35a69c194ae7cf69afec932e4845c4afaa647d` |
| `terrahistoricus` · 泰拉记事社 | `0d3210279f763ccd5869fd833adef4b35227d2ebefabe3a8049e642382d972a7` | `31c892dc52d96abd51fb374979ad94993baafe10e91896a64f3b53d013e975be` |
| `toomics` · Toomics 玩漫（繁中） | `3151796678a25b83f3f1e52222f89b2c1d28af85c52f093e9750db013270c5ee` | `717c23554644f65a2986b298931779b8cdad21715fd9bd74f7e6f80d36ef2082` |
| `zazhimi` · 杂志迷 | `957666403736b4428038068d2df591b3aeb328689661757662a357bf0164c4ba` | `ec3bcc1ddc55d98e3094055f2a5989532f606477d8adfd28bd881f35a98fab7a` |

The parallel xkcd worker used the same two input digests and produced a third, host-checked implementation, `b87d50d97659082630b25d75724e7a06c2bb0cc9a240aaf84e006a068e49ec06`. Its 16-stage live X pass belongs to those modified bytes. Count xkcd once when combining reviews. Of these six upstream pins, five represent additional keys beyond that worker’s xkcd candidate. Parsing a sample link alone leaves native dispatch, wrong-host enforcement and the other functional changes open. [Parallel implementation and its run](INTEGRATION_CANDIDATES.md)

For cross-key proposals, the two Kanman readers already read `107289` / `1`; both Manwaba readers already read `58100` / `1135662`. The 4KHD readers have distinct search/ranking capabilities but their samples use different posts and numeric versus slug/gallery identifiers. Baozi shares a work slug but stores different episode forms. These pairs lack an evidenced, licensed cross-key improvement with a tested migration. The license screen covers marked files plus the earlier by-site repository/license inspections; unmarked files and dynamic host relationships can contain additional leads. [By-site comparisons and licenses](OTHER_SITE_MERGE_REVIEW.md)

## Reproduction

Run `python scripts/decision_2ee17a5.py --check` from the worktree for the offline blob joins, membership and entry-field diffs, rank qualifications, stage checks and exact CSV comparison. Add `--probe` to repeat the public GitHub byte and release checks and print the eight implementation diffs. The probe checks the recorded `lcmhx` default HEAD and release observation and will flag later upstream drift. This report uses stored client execution results; the probe reads candidate files as text. Run `python scripts/review_links_2ee17a5.py --check` for the separate callback regression. It sends only the six previously inspected, digest-bound pure link callback objects and ID matchers to Node. [Ledger verifier](../scripts/decision_2ee17a5.py) · [Callback verifier](../scripts/review_links_2ee17a5.py)
