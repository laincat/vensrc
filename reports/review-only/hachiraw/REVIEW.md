# Hachiraw 1.1.2

**Verified on Windows, 2026-12-03 UTC.** The anonymous public form returned `DINER - RAW` among nine results for `DINER`. The repaired source opened that result, selected `Chapter 267` from its actual detail, downloaded the first of 20 images and decoded it at 800 × 1138 in pinned VeneraX. The old source found zero DINER targets on its first search page. [Native output and post-exit snapshot](native-results.json) · [Test](hachiraw_test.dart)

## Diagnosis and provenance

The default homepage returned HTTP 200 and advertised `<form role="search" method="get" action="/search">` with a search input named `query`. Ordinary anonymous GETs returned keyword-specific headings and `article.manga` cards. `DINER` included the seventh result `/manga-diner-raw/`. The observed exact homepage title `THE HALF-BLOOD ORC IN THE BLENDED WORLD` returned a single matching result. `異世界` returned three, including `/manga-gyaru-tensei-isekai-seikatsu-majidarui-raw/`. A unique nonsense query returned the search heading and zero results. The sampled search footer linked to `/page/1/`, which belongs to the latest archive. The candidate reports one page for site search. [Homepage](https://hachiraw.win/) · [Public form submission](https://hachiraw.win/search?query=DINER) · [Detail](https://hachiraw.win/manga-diner-raw/)

Both comparison scripts fetch up to five latest-list pages per search page and compare displayed titles locally. The catalog keyword can match the server index even when absent in those display titles. The older HTTP 200 contract failures and successful fixed-ID reads therefore describe different capabilities. The source preserves the local filter as an explicit search option. [Earlier paired trace](../../PIN_COMPARE_FIVE.json) · [Adapter](../../../sources/hachiraw.js)

| Role | Commit of `YUIRIKIiii/venera-sources/hachiraw.js` | Declared version | SHA-256 |
| --- | --- | --- | --- |
| Extended | `451400c86bf970a0a85b9d24c2d98ed7915b588f` | 1.0.0 | `bee58b154cb64f25e738ffb56306cf10c15820388fbf882723bf25644771e4c3` |
| Pending and observed main HEAD | `a74dad6fc320dd6dedea7d94f051e3497ebad800` | 1.1.1 (feed advertises 1.1.0) | `5fa4f3b3734d18239695bf83600b5ae230987bbf6e62fc3af84b611003569534` |
| Independent candidate | `sources/hachiraw.js` in this worktree | 1.1.2 | `85e214ab00bca53698eabbb1ec12c851f4165b7d67545757a7059065f6739448` |

The comparison pins supplied the compatibility inventory and test inputs. Neither pin's recursive Git tree listed a license or copying file, and the GitHub license endpoint returned 404. The new implementation uses the public pages' DOM, published form controls and VeneraX's source interface. It retains the source key `hachiraw` and minimum app declaration `1.6.0`. The tested client version is 2.3.6+249. [Extended pin](https://github.com/YUIRIKIiii/venera-sources/blob/451400c86bf970a0a85b9d24c2d98ed7915b588f/hachiraw.js) · [Pending pin](https://github.com/YUIRIKIiii/venera-sources/blob/a74dad6fc320dd6dedea7d94f051e3497ebad800/hachiraw.js) · [VeneraX JavaScript API](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/assets/init.js)

## Feature and loss review

| Ability | Comparison and verified outcome |
| --- | --- |
| Search and browse | 1.0.0 and 1.1.1 returned zero for `異世界`. 1.0.0 found a current latest title using its local filter, opened its returned ID and decoded its first chapter image. 1.1.2 adds public search as the default and preserves the five-archive-page local title filter as `最新列表标题筛选`. The test recovered the same latest title in that mode. |
| Latest list and category lists | All versions expose paginated latest updates. 1.1.2 retains the pending pin's All entry and 24 category parameters, plus archive pagination. Latest page 2 and Fantasy category page 2 returned comics. Other category IDs were compared statically. |
| Details and pasted IDs | Detail paths, bare slugs, same-site URLs, numeric-pair chapter keys and link handling retain their meanings. The native test opened the stored path and bare slug and converted the public detail URL. It compared all 240 chapter keys in display order, the latest-chapter subtitle, cover and localized genre list, and checked author and description. The original English category labels remain under `分类`; detail tags now exclude duplicate and unrelated menu links. |
| Reading and thumbnails | Chapter page images use the published figure order, including extensionless image URLs. The old and candidate DINER first image both decoded from 161,474 bytes. The candidate cover decoded from 12,823 bytes at 160 × 226. The server published cover and page URLs on `i4.hachiraw.win` and `p16-sg.tiktokcdn.com`. The adapter retains the site referer and uses the client's normal transport. |
| Accounts and stored data | The compared adapters declare no login, account-backed favorites, comments, source settings or remote shelf callbacks. The local VeneraX shelf and history stayed readable through update and rollback. |

## Native verification and replay

The Windows Flutter fixture used the pinned VeneraX source, its real source parser, QuickJS release DLL, network stack, image downloader, Flutter decoder, file updater, history manager and SQLite-backed local favorites. Network content came live from the published links. The fixture served the three immutable script byte sets over loopback for the update tests and cleared the isolated image cache before both candidate downloads. A separate post-exit process opened the two synthetic databases read-only and compared the installed rollback file and candidate snapshot against their SHA-256 values. It found source type `396621182`, comic `/manga-diner-raw/`, episode index 4 (`5119/1474625`), page 7 and `Shelf`. The test ran in the Windows Flutter runner. Installed-window interactions and multi-provider catalog selection were outside this run. [Snapshot](native-results.json)

For replay, prepare the pinned Windows client, release DLLs, Flutter 3.44.3 and isolated `APPDATA`, `LOCALAPPDATA`, `TEMP`, `TMP` and `PUB_CACHE` as in the existing native fixture. Put the two upstream scripts in a scratch directory as `<full commit>.js`, verify their hashes above, set `HACHIRAW_FIXTURE` to that directory and `HACHIRAW_CANDIDATE` to the absolute `sources/hachiraw.js` path. Copy `hachiraw_test.dart` into the pinned client's `test/`, place the extracted Windows release directory on `PATH`, run `flutter pub get --enforce-lockfile`, then `flutter test --no-pub -r expanded test/hachiraw_test.dart`. On this host dependency checkout needed Git `core.longpaths=true` scoped to the fixture process. The live catalog can reorder chapters and recent titles. [Native setup](../../mods-client-fixtures/REPLAY.md)

## Catalog description for parent

v1.1.2 本版：默认使用站内搜索，支持日文关键词；原有的最新列表标题筛选可在搜索范围中选择。

相对原来源：按公开网页独立实现，沿用原书籍和章节 ID，保留最新更新、分类分页、详情链接、封面及章节阅读。原版历史与本地书架已通过升级和回退验证。
