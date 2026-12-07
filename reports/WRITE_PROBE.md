# 一次性真实写入探针结果

用白名单账号对「收藏增删」「签到」「写评论」各做一次真实写入的尝试与还原。探针代码是
`scripts/account_write_probe.py`，工作流是 `.github/workflows/account-write-probe.yml`，两者都默认关闭：
手动触发时输入站点为 `none` 不运行，脚本另外要求 `VENSRS_ONESHOT_WRITE=1`、站点输入与
`VENSRS_WRITE_SITE` 一致、站点在 `account_write_probe.PLANS` 白名单内且已复核登录、并且运行在
`main` 的手动触发上。巡检与发布链路不引用它，发布闸门不变。

证据只保留时间、接口名、状态、分类、耗时和前后数量；不含 Cookie、Token、账号标识或接口原文。
每次运行的脱敏证据都在对应 Actions 运行的 `vensrc-write-evidence` artifact 里（保留 30 天）。

## 收藏增删（已实测通过）

- 运行：https://github.com/laincat/vensrc/actions/runs/47858547524
- 站点与构建：拷贝漫画主号 `copy_manga_multi_accounts` 1.4.1
  `1d8d8f855fed67ab34b6b349001731795abeae8c41ef008a2557fc8aadaf4859`
- 作品：`huoyingrenzhetedian`（目录固定样本）
- 判定方式：`favorites.loadFolders` 逐个账号回报该作品是否已收藏，是精确的 0/1，不受收藏列表分页影响。
- 结果：收藏状态 0 → 1 → 0；`favorites.addOrDelFavorite` 加收藏与取消收藏两次都通过，
  最后 `read-restored` 确认回到 0，即回到写入前的原状。
- 触发阶段：`read-before` → `write-add` → `read-after-write` → `write-restore` → `read-restored`。

## 签到（未执行）

- 运行：https://github.com/laincat/vensrc/actions/runs/47860327769
- 站点与构建：禁漫天堂 `jm` 1.9.2
  `e50a45d1c3b33198ab3a154335c31f4e689652106135dcc367334a3325b8be3d`
- 白名单六个站点里只有禁漫天堂实现了手动签到（`settings.dailyCheckIn.callback`）。
- 结果：`account.login` 失败（`http_error`），签到阶段随即 `auth_required`；**没有发生任何签到写入**。
  同一批较早的运行里登录能通过、但 `favorites.loadFolders` 返回 401，说明本站会话在巡检容器里
  不可用于账号接口。
- 处理：不再重试，避免反复登录触发风控或封号。签到保持未验证。

## 写评论（不执行）

白名单六个已审阅源（`ManHuaGui`、`jm`、`baozi`、`picacg`、`copy_manga_multi_accounts`、`wnacg`）
都只有 `comic.sendComment`，没有任何删除评论的能力；`sendComment` 也只返回 `ok`，不返回评论 ID。
发出去就无法撤回，因此按「宁可不做并说明」的约束固定记为阻塞，一条评论都没有发。
能力矩阵中的写评论仍是未验证。

## 复跑方法

在 `main` 手动触发 `account-write-probe.yml`，站点输入 `copy_manga_multi_accounts`（收藏）或 `jm`（签到），
确认输入 `CONFIRM`。收藏项的完整流程是「判定原状态 → 切到相反状态 → 核对 → 切回原状态 → 再核对」，
状态没有按预期翻转就立即停止，不再叠加写入。签到不可撤销，证据里如实记为未还原。
