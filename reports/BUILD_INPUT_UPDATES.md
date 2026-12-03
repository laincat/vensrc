# CI build inputs and VeneraX pagination

**2026-12-03 UTC. Keep the existing CLI patch.** Historical patrol run `47024427491` and the upstream default branch both resolve to `dd6ded39844e56902d3880b1fc1c201a6d1d1fda` (package version `1.0.0`). Both lockfiles have SHA-256 `7ea394a32e59776dfb39647d0434c106283ae3f275e7329b694f660b771974de`. The installed upstream validator rejects an explicit `maxPage: null` in `search.load`. VeneraX uses that value for open-ended pagination. [Historical patrol](https://github.com/laincat/vensrc/actions/runs/47024427491) · [CLI validator](https://github.com/Gandum2077/venera-patrol-cli/blob/dd6ded39844e56902d3880b1fc1c201a6d1d1fda/src/validate.js) · [Run evidence and fixture](BUILD_INPUT_EVIDENCE.json)

## Installed CLI comparison

One detached checkout and one dependency tree cover both verified resolutions. Installed with `npm ci --ignore-scripts --omit=dev` and `npm rebuild better-sqlite3`. On Windows 11 x64, the CLI and its forked worker used Node `v26.14.0`, matching the historical container's Node version. Both variants used the same worktree client adapter and all five SHA-verified official files from the pinned VeneraX revision. Each invocation loaded the VeneraX bootstrap, parsed the same source and ran `bin/venera-patrol.js check pagination --no-env --json`. The fixture constructs an official `Comic` with a decodable inline PNG. Only the search keyword changes between input cases. The second pass applied the repository patch to `src/validate.js` in place. [Exact fixture, command, adapter hashes, run IDs and stage results](BUILD_INPUT_EVIDENCE.json)

| Returned `maxPage` | Upstream | Patched |
|---|---|---|
| `null` | `contract_violation` | Passed |
| `0`, `2` | Passed | Passed |
| `-1`, `1.5`, `"2"`, `true`, `NaN` | `contract_violation` for each | `contract_violation` for each |

All 16 invocations reached `search.load`. Each rejection exited 1 with `maxPage must be a nonnegative integer`. Every passing run also downloaded and decoded the inline thumbnail and exited 0. The patch adds three comment lines and changes one executable line, the guard from `!== undefined` to `!= null`. The integer and lower-bound checks still run for every supplied non-null value. Its SHA-256 `d475afb7e2da5dd05efed3172d410a6c487daf266561bf8db8c7ad7615e0526c` matches the historical applied patch. The test exercised the installed Node CLI and worker locally. Docker and a Linux WSL distribution were unavailable on this host, so the Linux sandbox and Flutter UI are outside this execution result. [Patch](../patches/venera-patrol-cli-maxpage-null.patch) · [Historical image and build metadata](../data/audit-status.json)

## Reachable VeneraX contract

| Official revision | Version in pubspec | `search.load` parser | Open-ended pagination |
|---|---|---|---|
| CI pin `a4e20b9f14061fd333e89ca31c6458571e7a7e00` | `2.3.6+249` | `parser.dart` line 796 passes `res["maxPage"]` as `Res.subData` | `types.dart` line 3 documents null. `comic.dart` lines 2594 and 2758 consume the value and allow another page when null. |
| Latest stable `v3.0.3`, `5fcdb979b9ea64b4b070687eb2955e84a5343924` | `3.0.3+267` | Same assignment at line 798 | Same rule in `types.dart` and `comic_list.dart`. |
| Default branch `7f7a529a290e4dd8bc20ec26b5f9637a119782bd` | `3.0.4-beta.2+269` | Same assignment at line 804 | Same rule in `types.dart` and `comic_list.dart`. |

The pin and the `v2.3.6` tag (`0b06d172699be4ca5d405f4d99379299194603ac`) are distinct commits. Stable `v3.0.3` shares the pin's `assets/init.js` SHA-256, while its parser, engine and pubspec differ. HEAD also changes `assets/init.js`, to `d369bccd53c030f8a496ad54e71872d4cedeb2b3084b577353da30ef044d37f1`. The `v3.0.4-beta.2` tag itself resolves to `50b123a4d8bf39ed8799436d00addf360214a2b4`. Only the pinned client profile was executed. The later revisions were compared in official source. [Pinned contract](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/lib/foundation/comic_source/types.dart#L3) · [Pinned consumer](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/lib/components/comic.dart#L2758) · [Stable parser](https://github.com/Kyosee/VeneraX/blob/5fcdb979b9ea64b4b070687eb2955e84a5343924/lib/foundation/comic_source/parser.dart#L798) · [HEAD consumer](https://github.com/Kyosee/VeneraX/blob/7f7a529a290e4dd8bc20ec26b5f9637a119782bd/lib/components/comic_list.dart#L670)

The official source catalog's `_template_.js` annotates the example `search.load` result with `maxPage: number`. Its own Baozi and Komiic sources return null. VeneraX's `doc/js_api.md` also describes `Comic.maxPage`, a property of an individual card. The list result follows the Dart parser and list consumer above. The catalog supplies `index.json` to patrol's official-key comparison. The CLI executes its own `comicList()` validator. Neither the template nor the Markdown is imported into that validation path. [Template](https://github.com/venera-app/venera-configs/blob/a04e05591f7832f7166d6660546613c114d6738a/_template_.js#L353) · [Baozi](https://github.com/venera-app/venera-configs/blob/a04e05591f7832f7166d6660546613c114d6738a/baozi.js#L275) · [Komiic](https://github.com/venera-app/venera-configs/blob/a04e05591f7832f7166d6660546613c114d6738a/komiic.js#L105) · [VeneraX JS API](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/doc/js_api.md#L303)

## 升级取舍

- **CLI 与补丁**：默认分支与现用提交相同，继续按原锁构建，并保留 `maxPage` 补丁。上游以后原生支持可空分页时再按同一组样本复测。
- **VeneraX**：稳定版 `v3.0.3` 是可单独送审的契约升级候选。它与当前固定点共用 bootstrap 字节，但 Dart 解析器、引擎和版本声明已有变化。本轮执行的是锁定的 `2.3.6`，新版只做了源码契约比对，尚无整轮巡检与迁移回归。保留当前 pin；默认分支 beta 不直接替换稳定版。
- **npm 与浏览器**：SQLite、图像解码和 Playwright 都在 CLI 的锁内。跨 major 更新可能影响原生 ABI 与构建；应由上游升级锁后以实际安装、解码和浏览器测试验收。仓库不单独覆盖锁内版本。
- **Actions 与镜像**：三个 Actions 固定点已对应最新发布。`node:26-trixie` 每次构建 `--pull`，本次查询获得的清单摘要无法证明历史 runner 使用同一基础镜像。实际构建与隔离器验证结果以本分支 CI 为准。

## Inputs selected by the workflows

| Input | Resolution and update finding |
|---|---|
| Patrol CLI | CI validation, patrol and account jobs clone the CLI default branch and verify its SHA against `ls-remote HEAD`. Git lists zero tags, GitHub lists zero releases, and the npm registry returns 404 for `venera-patrol-cli/latest`. The updater therefore resolves a Git commit. |
| Production npm packages | The CLI lock selects `venera-runtime` 0.1.2, also registry latest. Its published `gitHead` is `ab72b1bea58e32b7aaaab07b6c5561df811f85ac`. The runtime repository HEAD is `fa92c7d5738d0f095026403489289e05afafd80d`. The lock installs the registry tarball with its integrity hash. Other locked inputs include `acorn` 8.18.0, `better-sqlite3` 12.11.1 and `sharp` 0.35.5. Registry latest values were 8.19.0, 13.2.0 and 0.35.6 respectively. |
| Patrol Docker image | `docker build --pull` resolves `node:26-trixie`. Docker Hub returned index digest `sha256:6d0ae40489ede3f88e546051a5cfb39e4f84390909f8966590da1956b37ad65c` and Linux amd64 manifest `sha256:2137d5ad4899f80410f5bcff7a9c4085eecf4e42648361e45f3be875cf3669de`. The upstream Dockerfile selects `buildpack-deps:trixie` and Node 26.14.0. Patrol compiles its C worker, installs the production lock, rebuilds SQLite and runs the bridge test. The audit records the resulting image ID, Node version and patch hash. The historical base digest cannot be recovered from that audit record alone. |
| Access browser | `access.yml` independently resolves CLI HEAD, runs `npm ci --ignore-scripts` including dev dependencies, then installs Chromium and system dependencies via the locked Playwright CLI. Playwright and `@playwright/test` are locked to 1.63.0, with registry latest 1.65.2. The access step executes `access_browser.mjs` on the hosted runner. |
| Actions and runners | All workflow jobs select `ubuntu-26.04`. Checkout `3d3c42e5aac5ba805825da76410c181273ba90b1` equals latest release `v7.0.1`. Upload-artifact `cf430e030ddbb5b0abf93d22962f4752f3646cd9` equals `v7.0.2`. Download-artifact `9000827ccba6bdab643e8b6fd33ac0654aef8333` equals `v8.0.2`. All three action manifests select `node24`. Shell steps use runner-provided executables. Dependabot monitors the `github-actions` ecosystem. |

[CLI lock](https://github.com/Gandum2077/venera-patrol-cli/blob/dd6ded39844e56902d3880b1fc1c201a6d1d1fda/package-lock.json) · [Runtime registry metadata](https://registry.npmjs.org/venera-runtime/0.1.2) · [Docker tag metadata](https://hub.docker.com/v2/repositories/library/node/tags/26-trixie) · [Patrol Dockerfile](../scripts/patrol.Dockerfile) · [Access workflow](../.github/workflows/access.yml) · [Checkout](https://github.com/actions/checkout/releases/tag/v7.0.1) · [Upload-artifact](https://github.com/actions/upload-artifact/releases/tag/v7.0.2) · [Download-artifact](https://github.com/actions/download-artifact/releases/tag/v8.0.2)
