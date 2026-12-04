# private_myhl 1.0.3

The MOD restores the legacy full-post ID when search, discovery or link import encounters the site's redirected hostname. VeneraX keys history by source and comic ID. Both upstream pins found the requested post using a term from its title, then opened it under a different ID from the saved entry. The MOD returned the exact saved ID and recovered page 7 on selection. Full URLs already saved under either host remain readable. Existing history rows under different IDs stay distinct. The MOD does not migrate the client's database.

## Part 1 · Public listing, contract and licensing

Both upstream public feeds at the checked head list 1.0.2. The released extended pin is 1.0.1. The pending pin and checked head have identical script bytes. Recursive Git trees for the three commits contained no license, copying or notice file. GitHub reported no repository license. The MOD was written independently against observed public HTML and VeneraX source interfaces. Upstream scripts were used as test inputs. The three immutable commits and raw-byte hashes are in [01-public-and-pins.json](01-public-and-pins.json).

The declared site redirects anonymous visitors from `tk.myhl03.sbs` to `tk3.myhl005.sbs`. Its ordinary search form submits `GET /` with a text field `s` and empty hidden field `cat`. The old catalog keyword yielded HTTP 200 and zero dated result links. The title term from the saved entry yielded 12 unique post links, including the target on the redirected host. Only public listing, post and visible gallery links were used.

The earlier 1.0.1 patrol run timed out at the transport after 10,007 ms. The 1.0.2 run received HTTP 200 and failed the patrol list contract. The pinned validator requires a nonempty representative sample by default. The paired native runs accepted the prior query's empty list for every build. The cause of the historical network delay remains unknown. [Pinned patrol list validator](https://github.com/Gandum2077/venera-patrol-cli/blob/dd6ded39844e56902d3880b1fc1c201a6d1d1fda/src/validate.js#L46)

## Part 2 · Native reader, history and rollback

The native Flutter integration test used VeneraX 2.3.6 at `a4e20b9f14061fd333e89ca31c6458571e7a7e00`, Flutter 3.44.3 and the verified Windows release DLL. It installed the old pin into a fresh profile, then applied the pending pin, MOD and old pin in sequence through `updateSourceFile` using a loopback source-file server. It checked installed bytes and retained source-library origin, update library and history after each change. The test explicitly selected the library for each update. Automatic subscription routing and desktop UI interactions are outside this run. [Native log](02-native.json) · [Integration test](pair_test.dart)

| Build | Title results | Exact saved ID | Selected history page | Selected episode | Forced saved episode |
| --- | ---: | --- | --- | ---: | ---: |
| Extended 1.0.1 | 12 | No | No entry | 31 images | 31 images |
| Pending 1.0.2 | 12 | No | No entry | 31 images | 31 images |
| Vensrc MOD 1.0.3 | 12 | Yes | 7 | 31 images | 31 images |
| Rolled back to extended 1.0.1 | 12 | No | No entry | 31 images | 31 images |

Every selected route opened detail, selected the returned chapter and decoded both the thumbnail and a 149,284-byte, 1440 × 2560 body image. The forced-saved-ID checks called the episode loader separately. For every build, explore returned 20 cards, the category menu exposed 10 entries, and pages 1 and 2 of a sampled category returned 12 cards each with different leading IDs. The MOD retains the domain setting, title, cover, description, tags and image callbacks. Its link handler accepts both observed hostnames and normalizes percent-escape case when importing links. JVID opens its current public category menu destination. Other category pages and custom domains were not exhaustively exercised.

To replay, create `.run` beside this note, prepare the pinned VeneraX checkout, Flutter SDK and release DLLs there as described in the repository's [native fixture instructions](../../mods-client-fixtures/REPLAY.md). Place the hash-verified upstream scripts in `.run/old.js` and `.run/new.js`, copy `sources/private_myhl.js` to `.run/mod.js`, and copy `pair_test.dart` into the client checkout as `test/private_myhl_test.dart`. Set `MYHL_RUN` to the absolute `.run` path and `MYHL_ROLES` to `old,new,mod,rollback`. Run `flutter test --no-pub -r expanded test/private_myhl_test.dart` with the release DLLs on PATH. The retained test selects the original catalog row by its reviewed digest so it can be rerun after a second build with the same key was added. The original test digest in the native log used the then-unique key lookup. Retain the aggregate `MYHL` lines only. Discard the disposable profile, image cache, raw scripts and scratch build after testing.
