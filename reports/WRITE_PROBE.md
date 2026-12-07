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

## 签到（未验证）

- 站点与构建：禁漫天堂 `jm` 1.9.2
  `e50a45d1c3b33198ab3a154335c31f4e689652106135dcc367334a3325b8be3d`
- 运行：https://github.com/laincat/vensrc/actions/runs/47871615822（只读登录探测）

仍未验证。白名单里只有 jm 实现签到。只读探测：默认域 `POST /login` 回 500；镜像域回 200 但响应体缺 uid，
源按 `json.uid` 判定登录，故凭据未被拒但登录态无法确认；随后签到回调即刻报 `auth_required`。
零写入、零签到记录。要验需真实客户端手动一次。

- 附注：镜像线路编号 3 = `www.cdngwc.net`，2 = `www.cdngwc.cc`（同样回 500）；探针里登记的是 3。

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
