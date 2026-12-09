# MOD 审核材料：`lanraragi` 1.3.2（只改默认实例地址）

状态：**文件与清单条目已落地，尚未进批次**。`sources/lanraragi.js` 在 `6fd3421`，清单条目与
`MOD_KEYS` 在 `34c3fad`（`rolling-be7755cf1587e57e` 那批还没带上它）。本目录是审核材料：
逐行差异、契约级证据、日志文案、字节哈希；发布路径的两个缺口在本次提交里补上（见 §6）。

## 0. 一句话

上游 1.3.1 的默认 `settings.api` 是别人的社区演示实例 `http://lrr.tvc-16.science`；把用户的默认流量
送给第三方演示机既不稳当也不礼貌。本仓版本只把这一个默认值改成 LRR 自己的默认端口
`http://127.0.0.1:3000`，其余逻辑与上游逐字节相同。因为改了字节，按规则归「本仓维护的 MOD」。

## 1. 对照表

| 项 | 上游 | 本仓 MOD |
| --- | --- | --- |
| 仓库 / 地址 | `LX7kM9/venera-configs@f45875e9712a8933abef2673d24ba074a0275d9e` 的 `lanraragi.js` | [`sources/lanraragi.js`](../../../sources/lanraragi.js)，固定于 `laincat/vensrc@6fd34215a65d9c2be3912f9333b60a4e97e9289b` |
| 名称 | `Lanraragi` | `Lanraragi · Vensrc MOD` |
| 版本 | `1.3.1` | `1.3.2` |
| 字节数 / 行尾 | 36913 B / LF | 36987 B / LF |
| 字节 sha256 | `8ba7bc8197d13076244692ef8058b59ddd7ed2ecfa7ca4a7f82959d9cb43d8d2` | `0430c6574690ce69df7bcf859d9612a313cbef2d1dca1127526bcca90962ae26` |
| 相对上游 | — | 3 行改动（2 行元数据 + 1 行行为改动），见 [`changes.diff`](changes.diff) |
| 契约级检查 | — | [`contract-check.mjs`](contract-check.mjs)：`node reports/mod-candidates/20261209/contract-check.mjs` |

## 2. 逐行差异

`changes.diff` 一共三对增删：

1. `name`：`Lanraragi` → `Lanraragi · Vensrc MOD`（MOD 必须能与上游区分）。
2. `version`：`1.3.1` → `1.3.2`，并把行尾注释改成「Vensrc MOD：仅改默认实例地址…」（见 §3）。
3. **`settings.api.default`**：`http://lrr.tvc-16.science` → `http://127.0.0.1:3000`，唯一的行为改动。

反向替换这三行后与应用上游逐字节相同（已核：替换后字节 sha256 回到 `8ba7bc81…`）。
`domains: ['lrr.tvc-16.science', 'localhost', '127.0.0.1']` 原样保留，默认主机 `127.0.0.1`
本来就在自己的域名白名单里，链接识别不受影响。

已知差异（未改，留待拍板）：这一版的 `url` 仍指向上游的 jsDelivr 地址
（`https://cdn.jsdelivr.net/gh/LX7kM9/venera-configs@main/lanraragi.js`），而 `toomics`／`rawdevart`／
`wuxian` 的 MOD 都把 `url` 指向本仓 `sources/`。后果是客户端做「源更新」时会去取上游那份；因为
MOD 版本 1.3.2 高于上游 1.3.1，眼下不会被换成上游，但上游出 1.4.0 后有可能把这一行默认值覆盖回去。
要改就得连同 `id`／`sha256` 一起动，属于新版本 + 新批次，本任务不动。

## 3. 为什么版本是 1.3.2 而不是 1.0.0

`monitor/official-keys.json` 里 `lanraragi` 的官方基线是 **1.1.0**，`excluded_official` 会拒收
「同 key 且版本 ≤ 官方基线」的构建（MOD 也走这条）。1.0.0 会被发布闸门直接排除，冻结时 `mods.json`
会少一个 key 而失败。按 `toomics`／`rawdevart`／`wuxian` 的既有编号（MOD = 上游 +1）取 1.3.2，
它同时是上游 1.3.1 的直接后继。此取值已与大姐确认。

## 4. 契约级证据（不拿演示实例判）

### 4.1 本地静态／加载检查（`contract-check.mjs`，不联网）

在 Node 里以 stub `ComicSource` 加载本文件（`Network` 一旦被调用就抛错），实际跑过：

- `source.load`：类体求值通过，`node --check` 也通过；
- 元数据：`name` = `Lanraragi · Vensrc MOD`、`key` = `lanraragi`、`version` = `1.3.2`、`minAppVersion` = `1.4.0`；
- 设置项声明：`settings` 顶层正好 `api`／`apiKey`，都是 `type: "input"`，`api.default` = `http://127.0.0.1:3000`；
- 基址归一化：未设置时用默认值；`http://192.168.1.9:3000/` → 去掉尾斜杠；`lrr.local:3000` → 补 `http://`；
  用户填的 scheme 与子路径原样保留；
- URL 拼接：`_coverUrl('TANK_1')` → `<base>/api/tankoubons/TANK_1/thumbnail`、`_coverUrl('abc')` → `<base>/api/archives/abc/thumbnail`；
- 请求头：无 `apiKey` 时 `{}`；有 key 时 `Authorization: Bearer <base64(UTF-8)>`；
- 分页：`_getStart(key,1) = 0`、有页大小时按页偏移、`_getPageSize` 取服务端返回值；
- 默认主机 `127.0.0.1` 在本源自己的 `domains` 里；
- 加载与检查全程 **0 次** `Network` 调用（没有碰任何实例）。

`cloud_audit.self_hosted_declaration()` 为真、`cloud_audit.selfhosted_conventions()` 无缺失项
（基址归一化／URL 拼接／请求头／分页四种约定都能在源码里核到）。

### 4.2 上游同轮 runtime 证据（同一份逻辑，只差三行）

上游 1.3.1 在巡检 run [48198127703](https://github.com/laincat/vensrc/actions/runs/48198127703)
（`checkedAt` 2026-12-09T00:49:04Z，CLI `dd6ded39…`）里的实际阶段：

| 阶段 | 状态 | 说明 |
| --- | --- | --- |
| `runtime.load` | passed | VeneraX `a4e20b9f…` |
| `source.load` | passed | 模块被运行时加载 |
| `configuration.apply` | passed | 设置项被应用 |
| `settings` | passed | 声明 `api`、`apiKey` |
| `search.load` | passed | 演示实例当时可达，2 条 |
| `comic.loadInfo` / `comic.loadEp` | passed | 详情、章节 |
| `image.download` / `image.decode` | passed | 17 张、解码通过 |

本 MOD 与它的差别只有 `name`／`version` 两行元数据和一个默认值，逻辑逐字节相同，因此上面这些阶段
对 MOD 同样成立。本轮没有 Docker，**没有**在巡检容器里跑过这份 MOD；进批次后下一次巡检会自然产出
它的 runtime 证据（`source.load`／`settings`／`configuration.apply`）。

### 4.3 自托管口径

- 验收只看契约级，对外状态记 `selfhosted-unverified`；
- 演示实例（含默认改成 127.0.0.1 之后本机没人监听的情形）能读通不改成通过，读不通也不判失败；
- 不触发自动摘除，新增与版本切换都需人工拍板。

## 5. MOD 日志文案（可直接粘贴进 Release 说明）

> **Lanraragi · Vensrc MOD 1.3.2**（key `lanraragi`，本仓维护）
>
> 相对上游 1.3.1 仅改默认实例地址（原为社区演示实例 `http://lrr.tvc-16.science`，改为本地默认端口
> `http://127.0.0.1:3000`）；需自行填写实例地址与 API Key；其余逻辑与上游逐字节相同。
>
> 上游：`LX7kM9/venera-configs@f45875e9712a8933abef2673d24ba074a0275d9e` 的 `lanraragi.js` 1.3.1
> （sha256 `8ba7bc81…`）。本版：`sources/lanraragi.js` 1.3.2（36987 B，
> sha256 `0430c6574690ce69df7bcf859d9612a313cbef2d1dca1127526bcca90962ae26`），固定于
> `laincat/vensrc@6fd3421`。逐行差异见 `reports/mod-candidates/20261209/changes.diff`。
>
> 自托管源：只做契约级验收（能否加载、`api`／`apiKey` 声明、基址归一化、URL 拼接、请求头、分页），
> 不拿演示实例能不能搜到东西当通过或失败证据；对外状态记 `selfhosted-unverified`。

## 6. 已落地 / 本次补齐 / 剩余

已落地（另一个会话，`6fd3421`、`34c3fad`、`d48c6c4`）：

- `sources/lanraragi.js` 1.3.2，固定到 `6fd3421`；
- `monitor/catalog.json` 条目（`selfHosted: true`、`repository: laincat/vensrc`、id/sha256 = 文件哈希），
  同时去掉上游 1.3.1 的 `holdBack`；
- `monitor/source-notes.json` 的 MOD 说明；`MOD_KEYS` 11 → 12；自托管 MOD 的入栏理由；
- `freeze_patrol.choose()` 接受自托管 MOD 的契约级证据；`mod_keys_test` 改成「批次 mods ⊆ MOD_KEYS」
  加「MOD_KEYS 与清单自维护条目一一对应」。

本次补齐（本提交）：

- `cloud_audit.publish()`：自托管源不再一律被改写为 extended，MOD key 仍进 `mods.json`（原来会被
  挤成 extended，导致冻结时少一个 MOD key）；
- `release_index.validate()`：自托管 MOD 走 `mods` 通道时按契约级验收放行，不再断言「只能进扩展」；
- `scripts/self_hosted_test.py` 增加 `test_self_hosted_mod_takes_mods_lane_on_contract_evidence`
  （同时断言 1.0.0 会被官方版本门槛拒收、1.3.2 通过）；
- 文档：`docs/订阅与版本规则.md` MOD 清单 11 → 12 并加 `lanraragi`；`docs/巡检与自动化.md` 去掉
  已不存在的 `holdBack` 举例、MOD 数改成 12。

剩余（发布批）：

1. 冻结新批次，`mods.json` 变 12 个 key（`check_mod_set` 要求严格相等）；
2. Release 说明带 §5 的文案；由栗子那批统一发，本任务不发版、不改客户端。

## 7. 本次没做的事

- 没有把上游 1.3.1 的 `url` 改成指向本仓（见 §2 的已知差异，需要新版本 + 新批次）；
- 没有本地起 Lanraragi 实例（本机无 Docker）；「真的能用」的证据仍按
  [`docs/巡检与自动化.md`](../../../docs/巡检与自动化.md#三类源的验收差异) 的待办处理。
