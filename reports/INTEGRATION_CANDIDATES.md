# Main and extended integration candidates

**One new review-only candidate, xkcd strip-link import.** A live anonymous VeneraX run imported the URL for strip `3314`, opened `3314` / `strip`, and decoded the sampled image. Manhuagui already has the comparable feature. Komiic has a plausible link callback, but lacks a selected base, a clear reuse grant for that implementation, and a demonstrated anonymous episode on its catalog sample.

The coverage table below uses the actual 27 main and 65 extended manifest entries at `a7bac5c1629b1f4af514ab8398683e1fd6a1173b`. Each URL resolves to one lock digest and one archived VeneraX build record. The older site inventory supplies same-key and business-domain leads across catalog, pending and historical builds. Its historical channel labels and pending core flags do not establish current membership or a particular decoded chapter. Review concentrated on comparable fixed inputs, file-level license leads, and operations missing from selected builds. [Main](../subscriptions/index.json) · [Extended](../subscriptions/extended.json) · [Lock and sample inputs](../data/sources.lock.json) · [Archived VeneraX stages](../data/client-results.json) · [Build and trial pins](../data/site-build-inventory.jsonl)

## xkcd strip links

| Artifact | SHA-256 |
|---|---|
| [Selected 1.0.2 source](https://github.com/handahao666-boop/venera_comic_source/blob/a59bdea5b75b00f3770c2b831ef830aac05cc67e/xkcd.js) | `dc79b8b0721d51f51e6e764ecc7ad54e6e7b8ce25b0dd888f9709f310de18416` |
| [Compared fork](https://github.com/LX7kM9/venera-configs/blob/dbdbb6c9b3b5f626971610da763eb0775aa609c2/xkcd.js) | `c3d3c183e9ce9c8893791710a4e55cd72c2fc2cca7788b35d592e7274b6a7269` |
| [Review candidate](review-only/xkcd/xkcd.js) | `b87d50d97659082630b25d75724e7a06c2bb0cc9a240aaf84e006a068e49ec06` |
| [Callback tests](review-only/xkcd/xkcd.test.mjs) | `04122951f8bba9ad2b011bc8f618f15b4d04db192c8f7d8f302fdff08e8f42b8` |
| [Synthetic VeneraX reading test](review-only/xkcd/venerax.test.mjs) | `491db4d5f8b70802a0bb804b715bab4536bb8d492ea9c59c22ca3c1e128bd92b` |

The selected source emits `https://xkcd.tw/{id}` from detail. The fork adds numeric ID matching and link import and changes the update URL. Its unanchored matcher can accept the strip URL inside another site's query. The candidate implements a whole-URL check on the selected base and uses its existing 1–10 digit ID contract. Both pinned JS files identify Apache-2.0 and the same Keiyoushi xkcd extension revision. The candidate retains those notices and marks its change. The accompanying license bytes match the pinned upstream LICENSE (`b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1`). The upstream extension also contains a separately licensed font. This candidate distributes only adapter code and the Apache text. [Upstream extension](https://github.com/keiyoushi/extensions-source/tree/db87bdbe77f8209d47cf5665b43ccd3ee7a3395f/src/all/xkcd) · [Upstream license](https://github.com/keiyoushi/extensions-source/blob/db87bdbe77f8209d47cf5665b43ccd3ee7a3395f/LICENSE) · [Included license](review-only/xkcd/LICENSE.txt)

| Evidence | Input and result |
|---|---|
| Archived selected bytes | `3314` / `strip` passed detail, episode and decode. Search `火影` returned a failure. The source has no link callback. |
| Offline tests on candidate | Two Node tests passed for canonical detail-link round trip, optional URL suffix, saved chapter, rejected hosts, schemes, paths and IDs. A third test installed the pinned X bootstrap with fixture-only transport, imported `3314`, opened `strip` and decoded a synthetic 2 × 2 PNG. |
| Live anonymous X on candidate | Run `e2379b7f-4303-4ead-b2e9-90f8368b0de5`, 2026-12-03 08:59:30 UTC. Search `3314` yielded one result. Detail selected `3314` / `strip`, episode returned one image, link import returned `3314`, and ID match passed. Image download returned 32,444 bytes and decode passed. Thumbnail decode also passed. All 16 stages passed. The different keyword precludes attributing a search improvement to this change. |

The live CLI recorded the candidate digest above. It exercised the callback and fixed reading stages separately. The synthetic test feeds the callback result into the reader. Native installed-app URL dispatch remains unverified. Live dependencies were Node 26.14.0, patrol CLI `dd6ded39844e56902d3880b1fc1c201a6d1d1fda`, VeneraX 2.3.6 `a4e20b9f14061fd333e89ca31c6458571e7a7e00`, bootstrap SHA-256 `bd9066a761b8aa0d7fa156c69917138072166c80667f7505d09fd26464bedc3a`, and bridge SHA-256 `839015653dfd5c9073443782758a4e3b72b8426dfbf931efa9d654025d49e3e1`. The fresh CLI config selected only the candidate directory, one page, one sampled image, zero retries and concurrency one. Inputs were comic ID and keyword `3314`, episode `strip`, and comic URL `https://xkcd.tw/3314`. CLI arguments were `check xkcd --no-env --json --config <config> --output <fresh-directory>`. Report SHA-256 `330880dfea1506aaba40066c8ebfc8e42022ef184bf951344873358e0cab9753`, trace SHA-256 `281f4eb307ebd6e9568b4eb4379cfb704c390c109d47f30657468ea46ed84fcd`. To repeat the synthetic tests, set `VENERA_PATROL_DIR` to the prepared CLI directory with its profile files and installed `venera-runtime` 0.1.2, then run `node --test reports/review-only/xkcd/*.test.mjs`. [Prepared CLI and profile dependencies](BUILD_INPUT_UPDATES.md)

## Manhuagui and Komiic

**Manhuagui.** The main `ManHuaGui` build and handahao 1.2.1 both passed search (10), category (42), detail, episode (58 image entries), comments and decode on `火影`, `20224` / `233848`. The main build additionally imports links and returns five named discovery sections with counts 30/12/12/12/12. Its code constructs the multipart object and disposes the document. Older same-key files and lowercase `manhuagui` expose overlapping reading and comment callbacks. Nightcat's pinned README describes an import with update URL and version changes. The lowercase key would introduce a separate client identity. The two Kadish conversions failed search, and the MIT-repository `manhuaguitw` variant also failed search. None demonstrates a missing anonymous operation on that fixed pair. [Main source](https://github.com/LX7kM9/venera-configs/blob/8338b789096bf9132c9f0f6d899dd4f14efe551d/manhuagui.js) · [Comparator](https://github.com/handahao666-boop/venera_comic_source/blob/3349bdd9cb92554826c179e70216eb7f46660d4b/manhuagui.js) · [Nightcat provenance](https://github.com/nightcat3254/venera-sources/blob/293d647adfc1fbd9d70af161bb1dad980dcb6b89/README.md)

The main pin's README explicitly permits secondary modification and re-release and prohibits directly copying original sources. Handahao's comparator pin describes personal learning/research and discourages commercial use. Its unrelated Apache-marked conversions do not establish rights to this file. Neither Manhuagui JS header supplies an independent permissive license. [LX7kM9 terms](https://github.com/LX7kM9/venera-configs/blob/8338b789096bf9132c9f0f6d899dd4f14efe551d/README.md) · [Comparator terms](https://github.com/handahao666-boop/venera_comic_source/blob/3349bdd9cb92554826c179e70216eb7f46660d4b/README.md)

**Komiic.** Neither manifest includes a Komiic key. In catalog, `komiic_multi` passed search `愛`, ranking, detail, comments and thumbnail decode. `9145` / `238269` were discovered during that run. Episode loading stopped at `auth_required`. The Kadish conversion failed search on the same keyword. The 1.8.3 fork implements a numeric `/comic/` link callback absent from `komiic_multi`, but its stored trial also stopped at episode authorization. Several other forks record core passes without a comparable fixed episode and per-stage decode. The MIT-repository `komiic.js` and `komiic2.js` instead use HTML routes and both stopped at a search challenge. Their provision for copying, modifying and distributing with the copyright and permission notice applies to that repository's software. It supplies no permission for the 1.8.3 callback or multi-account reader. [Catalog multi build](https://github.com/snowf14k3/venera-komiic-multi/blob/93e08119715c2dd20090c79578735593d775f4a6/komiic_multi.js) · [1.8.3 implementation](https://github.com/LX7kM9/venera-configs/blob/d12a9f08d3601640addcdc46d213d824f31b09fd/komiic.js) · [MIT donor license](https://github.com/weihanlong267-spec/Venera-Next-sources/blob/0df676f36cd27bb348d92198731189ef342ea6bd/LICENSE)

The multi adapter README defers licensing to venera-configs. Its inspected official upstream pin has authoring instructions and no explicit reuse grant. LX7kM9's **Komiic pin** describes secondary development but lacks the express modification permission found at its **Manhuagui pin**. Ra1nbo-w attributes classification IDs to upstream and explicitly reserves upstream rights. No transfer of account, quota, or image-access behavior was considered. [Multi terms](https://github.com/snowf14k3/venera-komiic-multi/blob/93e08119715c2dd20090c79578735593d775f4a6/README.md) · [Official upstream pin](https://github.com/venera-app/venera-configs/tree/a04e05591f7832f7166d6660546613c114d6738a) · [Komiic fork README](https://github.com/LX7kM9/venera-configs/blob/d12a9f08d3601640addcdc46d213d824f31b09fd/README.md) · [Ra1nbo-w attribution](https://github.com/Ra1nbo-w/mhy-v/blob/53c133b354b968586d69d57b09e630e0e23b848f/README.md)

## Other donor decisions

| Selected group | Functional difference and dependency |
|---|---|
| BH3 | The working review file hashes to `00739362260289967d4dc82d7a906df7aba58e81f5e95f1f1dea2bc548650008`, exactly the earlier VeneraX candidate digest. Its `1001` / `ep_1` run decoded one image from 29 entries after an empty fixed search. Reused that result. [Acceptance](VENERAX_ACCEPTANCE.md) |
| CxC | The selected adapter already imports links and decoded `324/6343` / `c27179`. The older fork's MIT notices explicitly label bundled opentype.js and fflate dependencies. They supply no whole-adapter grant. [Pinned license block](https://github.com/handahao666-boop/venera_comic_source/blob/3349bdd9cb92554826c179e70216eb7f46660d4b/cxc.js#L691) |
| NamiComi, Toomics, Zazhimi | Individually Apache-tagged fork files add URL import. NamiComi also broadens chapter IDs from prefixed eight-character tokens to bare or prefixed 6–12 characters. Archived `73hLs8EN` / `ep_EiiT84c6` already decoded and supplies no failing legacy ID. Toomics supports several route/query forms, but its trial lacks callback evidence on `8272` / `ep_233367_1`. Zazhimi's fork matches `.com` hosts while the selected reader uses `.net` and an Android API. These are separate follow-ups requiring matching public link-to-work fixtures. [Pinned fork tree](https://github.com/LX7kM9/venera-configs/tree/dbdbb6c9b3b5f626971610da763eb0775aa609c2) |
| Mikagogo, Terra Historicus | Apache-tagged forks add image fallbacks and retries respectively. The former can use a sharing or Open Graph image when chapter images are empty. The fixed `8506` / `gallery` already decoded, and a share preview does not establish chapter completeness. Terra `terra-historicus:3114` / `ep_1565` also already decoded. A reproducible missing-image or transient-failure case would establish benefit. [Selected adapters](https://github.com/handahao666-boop/venera_comic_source/tree/a59bdea5b75b00f3770c2b831ef830aac05cc67e) |
| Kuaikan, Wuxian | Apache-tagged `kuaikanmanhua` fork core flags lack a comparable fixed episode and decode. Selected `kuaikan` already searched and decoded `766` / `744903`. The Apache-tagged `comicabc` trial stopped at episode loading while `wuxian` decoded `15124` / `ep_1` and imported links. [Pinned donors](https://github.com/handahao666-boop/venera_comic_source/tree/f74b80b247dab8a264da5b4e53b01020e8c2d812) |
| 4KHD, Kanman, Manwaba, Baozi, WEBTOON | 4KHD search and ranking are complementary but the numeric and slug samples describe different posts and the donors lack a verified reuse grant. Kanman readers both decoded `107289` / `1`. Both Manwaba variants decoded `58100` / `1135662`. The selected Baozi reader already handled its compound episode ID. The WEBTOON comparison spans different titles and locales. [Per-build rights and sample matrix](OTHER_SITE_MERGE_BUILDS.csv) · [Site comparisons](OTHER_SITE_MERGE_REVIEW.md) |
| Copy and JM | Existing focused review supplies reading and permission-stop evidence. Both groups remain outside this candidate. [Copy review](COPY_MERGE_REVIEW.md) · [JM review](JM_WNACG_MERGE_REVIEW.md) |

## Manifest coverage

Each row identifies the selected digest by its unique prefix. The four columns show archived VeneraX search, detail, episode and reading-image decode on those bytes. A dash means the stage was absent. A pass describes the archived sample only. Rows outside the comparisons above have no proposed integration in this review.

### Main (27)

| Key | SHA-256 prefix | Search | Detail | Episode | Decode |
|---|---|---|---|---|---|
| `ManHuaGui` | `e285c5dd21c6` | passed | passed | passed | passed |
| `asura_scans` | `a852624ec250` | passed | passed | passed | passed |
| `baozi_fixed` | `d5be7f79acce` | passed | passed | passed | passed |
| `boylove` | `2c9ef1c1271c` | passed | passed | passed | passed |
| `buondua` | `2cba3e6205a4` | passed | passed | passed | passed |
| `comick` | `510fbc210f12` | failed | passed | passed | passed |
| `copy_manga_multi_accounts` | `1d8d8f855fed` | passed | passed | passed | passed |
| `copy_web_routes` | `7a472063e163` | passed | passed | passed | passed |
| `cosplaytele` | `dd6e35d1a5b6` | passed | passed | passed | passed |
| `dm5` | `7dee44268278` | passed | passed | passed | passed |
| `ehentai` | `ef15f80d8090` | — | passed | passed | passed |
| `fourkhd` | `a0fc9199723d` | passed | passed | passed | passed |
| `fourkhd_cosplay` | `bd1374c61127` | failed | passed | passed | passed |
| `hentaifox` | `1521fc63cea1` | failed | passed | passed | passed |
| `jm` | `fc26300c3e48` | passed | passed | passed | passed |
| `jmx` | `670aadfa4101` | failed | passed | passed | passed |
| `lofter` | `e9e50018c657` | passed | passed | passed | passed |
| `manga18fx` | `2c6a2d86f30a` | passed | passed | passed | passed |
| `mangaraw` | `c4ab175ea3da` | failed | passed | passed | passed |
| `manhuaren` | `568730c90b61` | passed | passed | passed | passed |
| `mycomic` | `930d26974a5c` | passed | passed | passed | passed |
| `nhentai` | `e0c304822109` | passed | passed | passed | passed |
| `shonen_jump_plus` | `22407b426ed6` | failed | passed | passed | passed |
| `sunday_webry` | `e0df66f216f9` | failed | passed | passed | passed |
| `toomics` | `3151796678a2` | failed | passed | passed | passed |
| `webtoons_zh_hant` | `18166b460991` | passed | passed | passed | passed |
| `wuxian` | `1fb35af814c5` | failed | passed | passed | passed |

### Extended (65)

| Key | SHA-256 prefix | Search | Detail | Episode | Decode |
|---|---|---|---|---|---|
| `aman8` | `2b16b80ed5cf` | passed | passed | passed | passed |
| `baihehui` | `ba1520f9cad1` | failed | passed | passed | passed |
| `bh3` | `5c36eae4b3db` | failed | passed | passed | passed |
| `bilinovel` | `e3872c66c375` | failed | passed | passed | passed |
| `ccc` | `c8db4ef9af1d` | passed | passed | passed | passed |
| `ciyuandao` | `af736e8c7ac6` | passed | passed | passed | passed |
| `cxc` | `ea881a3a29c0` | passed | passed | passed | passed |
| `damotu` | `7a9137c49fbd` | passed | passed | passed | passed |
| `dongman_la` | `c3c1e9989d8a` | passed | passed | passed | passed |
| `dongmanmanhua` | `65df758f8643` | passed | passed | passed | passed |
| `ffppt` | `a0253ea74b06` | passed | passed | passed | passed |
| `gamersky` | `9a4c592bb398` | failed | passed | passed | passed |
| `gravuregalaxy` | `a5044dc65e35` | failed | passed | passed | passed |
| `guazi_manhua_v2` | `9191babe81a1` | passed | passed | passed | passed |
| `hachiraw` | `bee58b154cb6` | failed | passed | passed | passed |
| `hcomic` | `208abe75c6c8` | passed | passed | passed | passed |
| `huakacomic` | `8f430535694c` | passed | passed | passed | passed |
| `isamanhua` | `788af64ed6b0` | failed | passed | passed | passed |
| `jiepaituan` | `491ef6a241f3` | failed | passed | passed | passed |
| `jjcos` | `27a34128c375` | passed | passed | passed | passed |
| `jmanga` | `6b1e1245938c` | failed | passed | passed | passed |
| `kanman` | `dafac9381c69` | failed | passed | passed | passed |
| `kuaikan` | `ad550aa4ecaf` | passed | passed | passed | passed |
| `laimanhua_split` | `3b82bcbae932` | failed | passed | passed | passed |
| `lanraragi` | `1f73ebb4f651` | failed | passed | passed | passed |
| `lcmhx` | `095a6b7f7217` | failed | passed | passed | passed |
| `lovehug` | `926672661ff8` | failed | passed | passed | passed |
| `mangabz` | `4beecb5beefc` | passed | passed | passed | passed |
| `mangakuro` | `53b8c89428c5` | failed | passed | passed | passed |
| `manshe` | `e69d6f53b58b` | passed | passed | passed | passed |
| `manwaba` | `5fc159d25409` | passed | passed | passed | passed |
| `manwaba_imagefix` | `7cd57c562c3c` | passed | passed | passed | passed |
| `mengteen` | `1e870bada169` | failed | passed | passed | passed |
| `mh1234_fixed` | `ae25ddf5e039` | passed | passed | passed | passed |
| `mikagogo` | `cb3c96f259cf` | passed | passed | passed | passed |
| `mkzhan` | `2988fe4b9c89` | passed | passed | passed | passed |
| `mojoin_v2` | `ccfde1cd6784` | passed | passed | passed | passed |
| `mxs` | `da2c222eda82` | failed | passed | passed | passed |
| `namicomi` | `58374211f1bd` | failed | passed | passed | passed |
| `nnhm` | `f429d7718abd` | passed | passed | passed | passed |
| `one_kkk` | `2ef9dbceeb23` | passed | passed | passed | passed |
| `pandadiu` | `629fcf83532f` | passed | passed | passed | passed |
| `photo_deck_aitoda` | `85a5bd2ff028` | failed | passed | passed | passed |
| `photo_deck_geinou_nude` | `31a921d2b0f9` | failed | passed | passed | passed |
| `photo_deck_gravia` | `1bc00e2693e4` | failed | passed | passed | passed |
| `photo_deck_gravurelab` | `166cd147cbfc` | passed | passed | passed | passed |
| `photo_deck_idol_area` | `9b1f1b1e8f6e` | failed | passed | passed | passed |
| `private_drmh3` | `16295397129c` | passed | passed | passed | passed |
| `private_myhl` | `9ac3e3a327b5` | failed | passed | passed | passed |
| `private_rungesc` | `299b7326c697` | passed | passed | passed | passed |
| `rawdevart` | `74abff1089ae` | failed | passed | passed | passed |
| `rumanhua_fixed_v15` | `3727590e9d05` | passed | passed | passed | passed |
| `s311_com` | `ec1cc9c7c3fe` | passed | passed | passed | passed |
| `shenqimanhua` | `9c44e7c5e3fb` | passed | passed | passed | passed |
| `tencentcomics` | `50a7268a0de3` | failed | passed | passed | passed |
| `terrahistoricus` | `0d3210279f76` | failed | passed | passed | passed |
| `toonkor` | `6e48ef757a25` | failed | passed | passed | passed |
| `tuku_cc` | `235e01bc5009` | passed | passed | passed | passed |
| `twoimg_people` | `7077e87e4a3a` | failed | passed | passed | passed |
| `xiutaku` | `1b4283f85946` | passed | passed | passed | passed |
| `xkcd` | `dc79b8b0721d` | failed | passed | passed | passed |
| `xmanhua` | `ab5be6abb62f` | passed | passed | passed | passed |
| `zazhimi` | `957666403736` | failed | passed | passed | passed |
| `zerobyw33` | `fec1f36630cc` | passed | passed | passed | passed |
| `zymk` | `78a5f653f495` | failed | passed | passed | passed |
