# Five-source VeneraX pin comparison

**Recommend updating `ffppt`, `private_drmh3`, and `xiutaku` to the reviewed immutable candidate pins. Hold `hachiraw` and keep the production `private_myhl` pin.** All ten builds opened the fixed detail and chapter and decoded one downloaded image. Search distinguished the three complete pairs from the other two.

## Anonymous live results · 2026-12-03 UTC

Each row compares the production pin with the previously reviewed candidate. Search ran on page 1. Detail and chapter used the catalog’s explicit IDs, so a search failure still allowed an independent measurement of reading. The runner verified the actual detail and chapter call arguments in all ten runs. Chapter image counts and sampled download sizes matched within each pair. All detail responses exposed title, cover, description, tags, and chapters. The evidence retains field names and counts only.

| Source and versions | Search, old → new | Fixed chapter images | First image downloaded and decoded, bytes per pin | Total seconds, old → new | Recommendation |
| --- | --- | ---: | ---: | ---: | --- |
| `ffppt` 1.0.3 → 1.0.8 | 8 → 8 results | 51 | 217,484 | 8.08 → 5.89 | **Update.** The candidate’s extra detail response and image response hook both succeeded. The sample covers the reading path. Cover-host expansion remains a separate scope consideration from the prior review. |
| `hachiraw` 1.0.0 → 1.1.1 | Contract violation → contract violation after HTTP 200 responses | 20 | 161,474 | 8.36 → 3.21 | **Hold.** The candidate preserves fixed-episode reading but still fails anonymous search. Its category pagination change was outside this sample. |
| `private_drmh3` 1.0.0 → 1.0.2 | 2 → 2 results | 40 | 102,518 | 3.57 → 1.89 | **Update.** The candidate completed the full measured path. The recommendation accepts the previously reviewed removal of the recommendations category. |
| `private_myhl` 1.0.1 → 1.0.2 | Timeout at 10.06 s → contract violation after HTTP 200 | 31 | 149,284 | 16.26 → 4.62 | **Keep.** Both pins support fixed-episode reading. The reviewed change affects the display name and version, and neither run demonstrated functioning search. |
| `xiutaku` 1.1.0 → 1.2.0 | 20 → 20 results | 76 | 226,424 | 5.11 → 2.72 | **Update.** The candidate completed search through decode. This fresh-profile run did not exercise cache persistence across restarts. |

Each duration is one live observation. The old pin ran first within each pair, with up to three sources in flight. Per-stage durations, response statuses, byte counts, metadata fields, and CLI exit codes are in the [sanitized machine evidence](PIN_COMPARE_FIVE.json).

## Immutable inputs and upstream movement

The replay fetched both historical revisions and compared the raw source bytes against the ten SHA-256 values in the earlier review. It separately resolved each default branch, fetched the file at that commit, and checked the public release feed. All five current paths and file digests match the reviewed candidates. All four repositories returned an empty public release list. The table abbreviates commits for readability. Full old, new, and current commits, paths, file sizes, versions, and SHA-256 values are recorded in the [machine evidence](PIN_COMPARE_FIVE.json).

| Source | Old commit | Reviewed candidate | Current HEAD | Source path |
| --- | --- | --- | --- | --- |
| `ffppt` | `3349bdd9cb` | `76539b0fe8` | `76539b0fe8` | `ffppt.js` |
| `hachiraw` | `451400c86b` | `a74dad6fc3` | `a74dad6fc3` | `hachiraw.js` |
| `private_drmh3` | `3de9a7fa1b` | `09612b3dc0` | `ef4ce357ac` | `sources/private/drmh3.js` |
| `private_myhl` | `3de9a7fa1b` | `09612b3dc0` | `ef4ce357ac` | `sources/private/myhl.js` |
| `xiutaku` | `5f4407e0b0` | `2d6385e9d9` | `2d6385e9d9` | `real_person_photo_book/xiutaku.js` |

Taototo’s new HEAD has committer time **2026-12-03 09:13:20 UTC**. The lookup began at 09:25:07 UTC. Both Taototo comparisons ran the reviewed candidate hashes also found at the new HEAD. [Prior source review](SOURCE_UPDATE_REVIEW.md)

## Measurement and replay

The live source callbacks ran in the VeneraX 2.3.6 profile at `a4e20b9f14061fd333e89ca31c6458571e7a7e00` through the patrol CLI at `dd6ded39844e56902d3880b1fc1c201a6d1d1fda`, under Node v26.12.1. This covers the VeneraX bootstrap and reading callbacks through the CLI adapter. Native Flutter window interaction was outside the measurement. The runner verified the adapter and five profile file hashes, copied the module cache, and used a fresh runtime and stage directory for each pin. Each invocation used zero transport retries, one image sample, the anonymous reading guard, and the existing catalog keyword, work ID, and episode ID. The evidence includes a digest of each exact input tuple.

From the review worktree on Windows, run `python -B reports/mods-client-fixtures/pin_compare_five.py PATH_TO_PREPARED_CLI` with the pinned CLI checkout, installed `node_modules`, and verified `client-profiles/venerax` files. Replay replaces the sanitized JSON with the new observations. [Replay script](mods-client-fixtures/pin_compare_five.py) · [CLI and profile setup](mods-client-fixtures/REPLAY.md)
