# 哔咔登录回执脱敏候选

基线为远端 `main` 的 `3d432a17c36727c998361964e503f811a4743bff`。回执 47249300391 仅给出 `auth_required`，不能据此区分登录服务无响应、非 JSON、没有令牌或站方拒绝；本候选只补充今后合格账号巡检的诊断字段。

| 字段 | 含义 |
| --- | --- |
| `httpStatus` | 直接登录响应观测到的 HTTP 状态。无响应或响应不能归属登录服务时为 `null`。 |
| `tokenPresent` | 已解析 JSON 中 `data.token` 为非空字符串时为 `true`，已解析但缺失、有空值或类型不符为 `false`，无法判断时为 `null`。令牌内容永不写入观测事件。 |
| `errorCategory` | `http_denied`、`unexpected_status`、`non_json`、`missing_token`、`no_response`、`unverified_response` 或 `unknown`。HTTP 200 且观测到令牌时为 `null`。401／403 只表示 HTTP 拒绝，不能由此诊断密码错误。 |

仅在现有白名单授予同一 `picacg` 固定 SHA、样本、VeneraX 配置且实际执行 `account.login` 时，挂载只读 observer 副本。在观察 `POST https://picaapi.picacomic.com/auth/sign-in` 的收发处先清理成固定值，不采集请求正文、响应原文或私密字段。改址、重定向、明确代理／挑战响应不会填入登录 HTTP 状态。一个阶段内多条可疑观测按未知处理；`/search`、`account.reLogin` 及其它阶段都不会归到本字段。已有上游 CLI 私有追踪仍留在既有临时隔离范围，最终账号产物由原白名单清理交付，不新增原始内容或改变原有追踪设置。历史产物缺字段时照常兼容。

`account_patrol.py` 负责限定挂载及转交；`picacg_login_observation.js.inc` 观察响应，`picacg_login_diagnostic.py` 核对阶段、固定样本和清理字段。若未来 CLI 的两个插入位置无法唯一确认，可选观测停用，该账号流程继续使用原 observer。该字段不参与授权、收录、网络、重试或发布。官方源码仍为此前授权的 `a404719b7f3f338911dd0a8a77a73fc50c6aa22048cf6458413f7b5a5a9d152b`。

## 离线验证

- `node --test scripts/picacg_login_observation.test.mjs`，4 个用例通过，覆盖有／无令牌的 200、非 JSON、普通 401／403、无响应、代理、挑战、重定向与阶段／URL 不匹配。
- `python -B -m unittest discover -s scripts -p '*_test.py'`，138 个用例通过。新用例覆盖非固定样本、阶段串台、伪秘密字段、旧回执，以及调用真实账号产物的生成、清理和校验接口，替身拦截实际 GitHub、Docker 和 HTTP 调用。
- 用本地保存的 `dd6ded39844e56902d3880b1fc1c201a6d1d1fda` 的 observer 和 redactor 做额外集成检查，系统 fetch 由离线替身代替；既有响应字节保持相同，阅读阶段不产生登录事件，实际脱敏器保留了已脱敏的存在布尔值。

本轮未运行网站请求、真实登录或 Actions，未读取 Secret，不能复原 47249300391 的根因。
