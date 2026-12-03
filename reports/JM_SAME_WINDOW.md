# BB 1.9.4 与 JMX 2.1.0：同一时窗、同册同章匿名实测

2026-12-03 13:40 UTC，两份固定上游源码在同一 VeneraX 2.3.6 桥接环境中使用作品码 `1485211`，均从实际详情目录选到 `ep_1485211`，得到 214 个图片入口。BB 的第 1、107、214 页均实际下载、执行源的图片变换并解码成 800 × 1169 像素；JMX 第 1 页的 HTTP 200 响应已在途，同期后台账号检查在本地被阻止，未执行该图变换或请求第 107、214 页。JMX 在正常章节调用中从 HTTP 500 恢复到了目录，但 BB 本轮无对应错误，无法由此证明可移植的正文阅读收益。继续使用 BB 原版及同提交的作者日志，1.9.5 维持独立审阅，不进入 `mods.json`。本专题验证作品码入口，未执行新的关键词搜索或全量发行巡检。

| BB 正文位置 | 变换后图像字节 SHA-256 | 解码后的 RGBA 像素 SHA-256 |
| --- | --- | --- |
| 1 | `7bf0917dd2936f9ee1bcff9d048a1c7f27acd331716200ba2e0ca2a106982ddf` | `5f1f304be8e71f25b018f3c76a9426067b63c023da939197ed4ec14fcc80beba` |
| 107 | `f31a34c74910a8bc017b030fe43ca00529f20fcb653fe7dfbe3ddaedd0e86893` | `3b27b99f654d4d8ab1e233ff1114c9ba78b7c9703e4e0bd64049a8250c354445` |
| 214 | `df5f8794255a808d138aed732ed234e911b2f2c2359e507373ed38119c6cac3f` | `2dbec6c04db7dfef7d61b29ec73d80764dd345f291fcaf025d09c790231aa7d7` |

**Both sources reached `1485211` and returned `ep_1485211` in detail. BB completed the three chapter-body samples; JMX stopped during the first.** Both chapter lists contained 214 entries, but their exact ordered URL hashes differ. There is no three-position post-transform comparison and no enhanced-candidate run.

## Entry and timing

The two CLI processes launched from one barrier on 2026-12-03 at 13:39:59.655 UTC, 0.104 ms apart, with separate fresh profiles and automatic check-in disabled. The work code was selected at 13:40:00.149 UTC (BB) and 13:40:00.148 UTC (JMX). Both used the pinned CLI `dd6ded39844e56902d3880b1fc1c201a6d1d1fda`, the repository bridge, the VeneraX 2.3.6 bootstrap, and upstream `venera-runtime`/sharp. [Machine-readable evidence](JM_SAME_WINDOW.json) includes full pins, clock times, sanitized transport responses, stage outcomes and hashes.

The [pinned search page](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/lib/pages/search_page.dart#L89-L99) offers a source suggestion when `idMatch` accepts the typed text; [tapping it](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/lib/pages/search_page.dart#L438-L440) opens detail with that text. The bridge test used this **work-code entry** as its only lookup, not keyword `火影` or a `search.load` result. It tested the source matcher and callbacks, not the Flutter UI. Neither CLI job supplied `inputs.comicId` or `inputs.epId`; the episode had to be a key in the validated detail returned for the selected work. The pinned `ComicDetails` constructor does not echo a book ID.

| Direct observation | BB (`jm`) | JMX (`jmx`) |
|---|---|---|
| Work-code selection → detail | `1485211` → HTTP 200 | `1485211` → HTTP 200 |
| Selected chapter → API response | `ep_1485211` → 200 on `www.cdnhjk.net` | `ep_1485211` → 500 on `www.cdnhjk.net`, then 200 on `www.cdngwc.cc` inside the same source call |
| Actual ordered image list | 214; `f542f68872155be835c8d13a2e486bd254202c42335c7fa2f99a67776b58bd43` | 214; `68fedaba86108c98c6f8b03f64c67d5f8564517776272b50a0f59821bdbda1d6` |

List SHA-256 covers the UTF-8 JSON array of exact returned URL strings in order. The first URLs used different hosts. Unequal digests do not show whether the full lists have different page ordering. The JMX host switch is real recovery after a server error, not a harness retry or a response to an access denial. BB did not encounter the same error; this does not measure a comparative reliability gain.

## Chapter-body samples

Positions are **1-based**: first 1, lower middle `ceil(214/2)` = 107, last 214. The CLI used each source’s `comic.onImageLoad` with the selected book, episode and returned page URL. All four HTTP 200 image responses were `image/webp` from the chapter-photo path for `1485211`, not covers, thumbnail previews or HTML error bodies. “Chapter-body” describes the request and successful image decode, not visual verification of page content. No image bytes are included. Full encoded-byte and decoded RGBA SHA-256 values are in the JSON.

| Source · position | Host | HTTP | Raw bytes / decoded pixels | After plugin transform: bytes / decoded pixels |
|---|---|---:|---|---|
| BB · 1 | `cdn-msp.jmapiproxy1.cc` | 200 | 95,024 / 800×1169 | 1,272,474 / 800×1169 |
| BB · 107 | `cdn-msp.jmapiproxy1.cc` | 200 | 76,578 / 800×1169 | 1,080,729 / 800×1169 |
| BB · 214 | `cdn-msp.jmapiproxy1.cc` | 200 | 73,154 / 800×1169 | 1,152,874 / 800×1169 |
| JMX · 1 | `cdn-msp.jmapinodeudzn.net` | 200 | 100,880 / 800×1169 | Not run: access stop during download |
| JMX · 107, 214 | — | — | Not requested | Not run |

The first pages' raw byte **and** decoded RGBA hashes differ despite equal dimensions and the same chapter-photo pathname. BB's decoded pixel hash changed after the plugin transform at every sampled position. No comparable JMX transformed pixels were obtained.

JMX's background login-state check attempted its restricted favorites endpoint during `image.download`. The guard blocked it **before transmission** at 13:40:06.904 UTC. The first image request already had HTTP 200 headers at 13:40:06.703; its in-flight body and raw measurement finished after the stop. The stage was marked `skipped/access_stop`, not a successful transformed page. No later request, post-transform, next position or second run followed. Background settings traffic and its HTTP 500 responses are not chapter images. No credentials, account call to the network, challenge handling, forced chapter or image retry was used.

## Scope and decision

No demonstrated JMX advantage on the complete sampled reading path; no basis here to trigger an enhanced-candidate test or change eligibility. [Prior synthetic fixtures](JM_PUBLIC_FIXTURES.json) and [earlier comparison](JM_PUBLIC_COMPARISON.md) remain separate evidence, not extra observations in this window. No publication or subscription change.

Test tool: [paired launcher](mods-client-fixtures/jm_same_window.py) and [work-code scheduler](mods-client-fixtures/jm_work_code.js.inc), using the existing `prepare_run.py` and a disposable pinned CLI. Do not rerun to fill the stopped JMX cells.
