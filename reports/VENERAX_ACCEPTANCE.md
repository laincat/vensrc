# VeneraX acceptance · 2026-12-03 UTC

**On the current VeneraX bridge, `hot_manga` passed the full fixed reading path. The BH3 review candidate decoded its fixed chapter, although the fixed search was empty.** WNACG stopped at a challenge marker. Neither JM build completed image decode on the same album and chapter. None of the four Copy builds reached image decode in these CLI runs. The retained VeneraX migration fixture passed installation, replacement and post-exit reads for both MOD sources.

## Fresh anonymous CLI reading

The two runs started at 07:31:30 and 07:33:08 UTC. Each source loaded the VeneraX 2.3.6 bootstrap from `Kyosee/VeneraX@a4e20b9f14061fd333e89ca31c6458571e7a7e00`, under `venera-patrol-cli@dd6ded39844e56902d3880b1fc1c201a6d1d1fda` and Node v26.12.1. The live bridge SHA-256 was `839015653dfd5c9073443782758a4e3b72b8426dfbf931efa9d654025d49e3e1`. The earlier reading run used `ec822f73af3def047ae82031ce89deb80930619cf966bfc0b280b2e8c011e5e5`. The live runs applied the then-current nullable-maxPage patch `d475afb7e2da5dd05efed3172d410a6c487daf266561bf8db8c7ad7615e0526c`. The evidence includes immutable source pins, actual arguments, selected chapter, HTTP status, stage outputs and raw-report hashes. [Sanitized evidence](VENERAX_ACCEPTANCE.json)

Every search used `火影`, page 1. The CLI attempted one chapter image when available, with zero transport retries and fresh per-run data. Explicit detail and chapter IDs allowed the CLI to exercise those stages after ordinary search or parsing failures. A transport denial stopped further requests from that source. Source callbacks can issue concurrent requests. Counts below are search results, chapter image entries and bytes in the sampled image, respectively.

| Source | Search | Fixed detail | Fixed chapter | Image download and decode |
|---|---:|---|---|---|
| `hot_manga` 1.0.1 | 27 | Passed | 6 | 352604 bytes, decoded |
| `wnacg` 1.4.2 | 24 | HTTP 200 with CLI `anti_bot` marker | Stopped | Unreached |
| `jm` 1.9.4 | HTTP 500 | HTTP 500 | HTTP 500 | No image returned |
| `jmx` 2.1.0 | 80 | Passed | 214 | 100880 bytes returned by an in-flight request. Background 401 stopped transform and decode |
| `copy_web_routes` 2.3.2 | 16 | No chapters returned | No chapter data, source reported checking reading permission | No image returned |
| `copy_manga` 1.4.8, yuxuanmian | 12 | Passed | Source returned “No images found in chapter” | No image returned |
| `copy_manga_multi_accounts` 1.4.1 | 27 | Null `comic` object | Null `chapter` object | No image returned |
| `source_05_1be182` 0.2.0 | HTTP 210, permission stop | Unreached | Unreached | Unreached |
| `bh3` 1.0.2, local review candidate | Empty list | Passed | 29 | 148724 bytes, decoded |

**Sample provenance.** `hot_manga` and the Copy comparison used catalog book `huoyingrenzhetedian` and chapter UUID `09a0024c-e0fb-11e8-a1df-00163e0ca5bd`. `copy_web_routes` received its native `ep_` prefix. The URL-oriented `source_05_1be182` stopped in search before receiving either configured ID. `wnacg` used catalog gallery `397513` with source-selected chapter selection. The detail stop prevented selection. `jm` and `jmx` both received BB-CHICKEN 1.9.4’s catalog pair `1485211` / `ep_1485211`. JMX returned that exact chapter from detail. Its historic catalog sample `1484511` belongs to a different album. The local BH3 candidate used the upstream catalog sample `1001` / `ep_1` and matched the selected chapter. Native URL dispatch remains unverified. [Catalog](../monitor/catalog.json) · [BH3 candidate](review-only/bh3/bh3.js)

**JMX denial.** The source issued a background anonymous `/favorite` request during the image stage. It returned 401 after the image request was already in flight. The transport latched the denial. The earlier image request then completed with HTTP 200, and the CLI reported `image.download` passed. Transform was skipped and decode never ran. No credentials were supplied or account data obtained. The replay now also rejects common account paths locally before transport. This extra guard postdates the recorded runs. The Copy worker's direct Node observations and earlier CLI observations remain separate evidence. [Copy comparison](COPY_MERGE_REVIEW.md)

## Retained VeneraX migration and reopen

The 2026-12-03 VeneraX Flutter fixture used real client methods to install the old scripts, persist history and `Shelf`, refresh source offers, explicitly choose MOD and update the installed files at unchanged version numbers. In a separate post-exit read, both installed file hashes and MOD origins matched. `history.db` contained `huoyingrenzhetedian` / type `29663848` and `397513` / type `823512256`, both at page 7. `local_favorite.db` retained both entries in `Shelf`. The fixture exercises synthetic data and a loopback catalog. Installed-window relaunch and rendering remain unverified. The native fixture and its source bytes were reused from the retained evidence. [Migration evidence](MODS_CLIENT_REGRESSION.md) · [VeneraX Dart fixture](mods-client-fixtures/venerax_test.dart) · [X-only replay and post-exit check](mods-client-fixtures/REPLAY.md)

The earlier VeneraX CLI run on the previous bridge decoded `hot_manga` and `wnacg` (6 and 131 entries, 352604 and 339994 sampled bytes). That earlier WNACG pass applies to its recorded run. All current rows above are VeneraX. Venera-Next observations belong exclusively to the historical record. [Historical snapshot](https://github.com/laincat/vensrc/blob/27ebf3d2dfd818562d686aa3f90d1b05b56d5846/reports/MODS_CLIENT_REGRESSION.md)
