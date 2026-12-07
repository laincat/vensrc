# 一次性真实写入探针结果

用白名单账号对「收藏增删」「签到」「写评论」各做一次真实写入的尝试与还原。探针代码是
`scripts/account_write_probe.py`，工作流是 `.github/workflows/account-write-probe.yml`，两者都默认关闭：
手动触发时输入站点为 `none` 不运行，脚本另外要求 `VENSRS_ONESHOT_WRITE=1`、站点输入与
`VENSRS_WRITE_SITE` 一致、站点在 `account_write_probe.PLANS` 白名单内且已复核登录、并且运行在
`main` 的手动触发上。巡检与发布链路不引用它，发布闸门不变。

证据只保留时间、接口名、状态、分类、耗时和前后数量；不含 Cookie、Token、账号标识或接口原文。
每次运行的脱敏证据都在对应 Actions 运行的 `vensrc-write-evidence` artifact 里（保留 30 天）。

## 逐站接口核对

按 `monitor/accounts.json` 里已复核登录（`loginReviewed=true`）且有 `buildId` 的六个站，逐个读源码确认接口是否存在、
以及写入后能不能还原。没有审阅构建的另外五个站（`qimanwu`、`age_anime`、`dm5`、`18ak`、`hot_manga`）无法执行。

| 站 key | 收藏增 | 收藏删 | 收藏状态查询 | 签到 | 评论 | 结论 |
| --- | --- | --- | --- | --- | --- | --- |
| `copy_manga_multi_accounts` | 有 | 有（`is_collect=0`） | 有（`loadFolders` 逐账号回报） | 无 | 有 | 唯一可无损实测，已完成 |
| `baozi` | 有 | 有（`del_bookmark`） | 无 | 无 | 无 | 实测写入回 200 但计数 1→1→1 未变，无法判定生效，跳过 |
| `ManHuaGui` | 有 | **无**（`isAdding=false` 直接抛「暂不支持取消收藏」） | 无 | 无 | 有 | 只能加不能删，不可还原，跳过 |
| `picacg` | 有 | 同左（切换式，`isAdding` 被忽略） | 无 | 无 | 有 | 双向同一接口且无状态查询、样本无固定作品 ID，跳过 |
| `wnacg` | 有 | 有（需站点下发的收藏编号） | 有 | 无 | 无 | 仅浏览器 Cookie 登录，Actions 不注入会话，跳过 |
| `jm` | 有 | 有 | 有 | 有（`settings.dailyCheckIn.callback`） | 有 | 三项接口齐全；登录能过但签到读不到登录态（见下），跳过 |

## 收藏增删（已实测通过）

- 运行：https://github.com/laincat/vensrc/actions/runs/47858547524
- 站点与构建：拷贝漫画主号 `copy_manga_multi_accounts` 1.4.1
  `1d8d8f855fed67ab34b6b349001731795abeae8c41ef008a2557fc8aadaf4859`
- 作品：`huoyingrenzhetedian`（目录固定样本）
- 判定方式：`favorites.loadFolders` 逐个账号回报该作品是否已收藏，是精确的 0/1，不受收藏列表分页影响。
- 结果：收藏状态 0 → 1 → 0；`favorites.addOrDelFavorite` 加收藏与取消收藏两次都通过，
  最后 `read-restored` 确认回到 0，即回到写入前的原状。
- 触发阶段：`read-before` → `write-add` → `read-after-write` → `write-restore` → `read-restored`。

禁漫天堂的收藏按条目数核对（加一条必须正好多一，删掉必须回到原值），但实测在第一步就读不到数量，
没有发生写入，因此不构成 jm 的收藏结论。

## 签到（未执行）

- 站点与构建：禁漫天堂 `jm` 1.9.2
  `e50a45d1c3b33198ab3a154335c31f4e689652106135dcc367334a3325b8be3d`
- 白名单六个站点里只有禁漫天堂实现了手动签到（`settings.dailyCheckIn.callback`）。
- 按「先探一次登录，再决定用不用镜像」的顺序执行，每步只一次：
  - 默认域登录探测：`account.login` **通过**（418ms）。此前几轮的 `http_error` 因此是间歇性的，
    不是密码错误。
  - 默认域签到：`settings.dailyCheckIn.callback` 立即失败（`auth_required`，1ms，没有发出任何请求），
    **没有产生签到记录**。
  - 因为第一段登录已通过，按约定没有使用镜像域，也没有再试第二次。
- 结论与含义：登录接口通过、签到阶段却立即报 `auth_required`（1ms，没有发出请求），
  **疑似**探针会话交接问题（源内部的 `uid` 读不到会直接抛登录失效），不是域名也不是密码。
  这个判断目前只有间接证据，保留「疑似」口径；再验只能真机人工点一次。
- 记录：签到固定为「只有 jm 实现，本次未执行，无证据」。要验证只能在真实客户端里由人工点一次，
  那属于真机轮次，不走容器。
- 附注：镜像线路的编号是 3 = `www.cdngwc.net`；2 = `www.cdngwc.cc` 同样是 500。探针里登记的就是 3。
- 登录探测（只发两次 `POST /login`，不签到不收藏不评论）：默认域 `www.cdnhjk.net` 返回 **500**（服务端错误），
  镜像 `www.cdngwc.net` 返回 **200 但响应里没有 uid**。同一凭据早先用假密码探镜像得到的是 401，
  说明这次密码没有被拒，但响应体拿不到 uid，源按 `json.uid` 判定登录，因此仍不能算登录成功——
  这是「疑似会话交接」判断的间接证据之一。

## 写评论（不执行）

白名单六个已审阅源（`ManHuaGui`、`jm`、`baozi`、`picacg`、`copy_manga_multi_accounts`、`wnacg`）
都只有 `comic.sendComment`，没有任何删除评论的能力；`sendComment` 也只返回 `ok`，不返回评论 ID。
发出去就无法撤回，因此按「宁可不做并说明」的约束固定记为阻塞，一条评论都没有发。
`comic.sendComment` 已从探针的允许写路径里移出，代码层面无法构造评论用例。
能力矩阵中的写评论归类为「接口存在、无删除能力、未实测」。

## 复跑方法

在 `main` 手动触发 `account-write-probe.yml`，站点输入 `copy_manga_multi_accounts`（收藏）或 `jm`，
确认输入 `CONFIRM`。收藏项的完整流程是「判定原状态 → 切到相反状态 → 核对 → 切回原状态 → 再核对」，
状态没有按预期翻转就立即停止，不再叠加写入。签到不可撤销，证据里如实记为未还原。
