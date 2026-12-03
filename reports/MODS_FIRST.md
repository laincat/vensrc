# 首次 MOD 订阅切换审阅单（历史送审版）

本页记录 1.0.1／1.4.2 的旧候选。新版本的正式审核需以新冻结 SHA 的当轮实测和暂存结果为准。

本分支保存三个候选附件。[主订阅](../subscriptions/index.json) · [扩展订阅](../subscriptions/extended.json) · [MOD](../subscriptions/mods.json) · [逐 key 迁移、源码和附件 SHA-256](../data/mods-first-review.json) · [热度样本、窗口、覆盖和门槛](../docs/人气分层证据.md) · [VeneraX 实测与迁移](VENERAX_ACCEPTANCE.md) · [98 项完整归属及逐站依据](SUBSCRIPTION_MEMBERSHIP_REVIEW.md)

## 本轮审核入口

| 评议事项 | 证据 |
| --- | --- |
| 精简、工作流、构建依赖更新及 `maxPage` 对照 | [精简前后](SIMPLIFICATION.md) · [构建输入与分页实测](BUILD_INPUT_UPDATES.md) · [98 项锁定源码与上游差异](SOURCE_UPDATE_REVIEW.md) |
| 同站取优、旧 key 迁移和回退 | [全目录与待审线索](SITE_MERGE_INVENTORY.md) · [拷贝](COPY_MERGE_REVIEW.md) · [禁漫、绅士及反例](JM_WNACG_MERGE_REVIEW.md) · [其余站点与独立候选](OTHER_SITE_MERGE_REVIEW.md) · [历史、账号和订阅关联](CROSS_KEY_MIGRATION.md) |

本轮客户端范围仅 VeneraX。候选三附件冻结在首轮送审时的内容。新的 VeneraX 适配层实测可能与首轮不同，尤其要查看 `wnacg` 本轮详情阶段的访问限制；候选名单不能充当可发布证据。前一版两端回归仅作历史溯源。

## 基线和证据

线上对照为 `rolling-6470444848b0529b`，提交 `5be681c46cd266f3596b46545dd4d6f989c89951`。主订阅 23 项，扩展 75 项。`scripts/mods_review.py` 从 Git 读取该提交的两个索引，先核对 GitHub Release 公布的两个 SHA-256，再用同一组 98 个已收录 key 重算归属。重现本页历史数字时请使用提交 `c6dd46190b55ee42fdad414be1a95a786662962a` 的独立 checkout；当前分支通过正常巡检重新决定资格并生成三附件。

本次 98 个 key 全数保留。主订阅原有 23 项，其中 6 项留在主订阅、16 项迁到扩展、1 项迁到 MOD。扩展原有 75 项，其中 53 项留在扩展、21 项迁到主订阅、1 项迁到 MOD。新分布为主 27、扩展 69、MOD 2。只订主或扩展的用户若要继续接收所有原有更新，需要添加对应的新仓库并检查已安装源的关联。

| 原订阅 | MOD | 本地实际版本 | 固定源码提交 | 源码 SHA-256 |
| --- | --- | --- | --- | --- |
| 主 | `hot_manga` | 1.0.1 | `1530824f47d0ba6a2a091eb7240aa7989c4a00e0` | `9100f4e178fb3023ebe8025c6bd4bf411761c505a26a6e0b9b40cc44385f9a73` |
| 扩展 | `wnacg` | 1.4.2 | `8c827da3230406c2f6b70aacb0e93a628efbf699` | `86df16976e3db28bedb3aed5ef14b8e79b9116dd8e2f7389207d48ed998c8212` |

`hot_manga` 旧版哈希为 `519ec86d7ad3215c4f0db55c10fa6724ec6c99a100870907131cd54f7923be16`。本地版本仅修订四行注释，客户端按版本检查时可能不提示更新。`wnacg` 保持相同字节，只迁移索引。两个 key、固定阅读样本、最低应用版本都保留。VeneraX 的显式换库会清理该源登录和源内数据，只有 MOD 提供该 key 时可能需要临时加入旧快照以显示选择入口。VeneraX 生产 Dart 方法的隔离夹具保留了历史第 7 页和本地书架；安装版窗口未点测。

`data/sources.lock.json`、`data/client-results.json` 和 `reports/RESULTS.md` 保存旧基线巡检。候选使用单独的逐 key 对照清单，不会改写旧结果的哈希或时间。正常巡检在新目录下重新绑定源码、VeneraX 记录、账号与访问报告并生成正式三索引锁。发布器会拒绝目录与巡检证据不匹配的组合。

上一版审核曾将基线整轮 244 个构建、488 条双端记录输入当时的生成器，并执行正常发布暂存校验。回放得到 `rolling-536dc30f4a51b834`，三索引 key 分组与候选逐项一致。主、扩展内容完全一致；MOD 中唯一不同的是 `hot_manga` 的固定源码 URL。当前三附件候选内容标签为 `rolling-6b4d783ac97c33b8`。

## 上游源码更新

2026-12-03 核对线上 98 个固定点。90 项与各自上游默认分支相同，7 项原路径字节变化，1 项迁移路径。逐项处置、同版本差异和既有候选运行见[上游更新审阅](SOURCE_UPDATE_REVIEW.md)。

## 审核与切换

1. 审阅三份 JSON、各 key 迁移方向、热度证据和 VeneraX 迁移限制。可用 `git diff 5be681c46cd266f3596b46545dd4d6f989c89951 HEAD -- subscriptions/` 查看完整索引差异。审核分支不会触发 main 的定时发布。
2. 批准实现后才合入 main。待新目录的巡检和访问诊断完成，在 main 对 `release.yml` 选择 `publish=false` 重新暂存。比较这次的三个附件、哈希和内容标签。若实测状态有变化，按新内容复审。
3. 只有审核人确认正式快照后，才在 main 显式选择 `publish=true` 并填写 `first_release_tag`。发布器检查真实 Latest 的附件和内容标签；三份附件在草稿中回读校验后才切换 Latest，接着校验三个固定下载 URL。首版前定时发布无权完成这次切换。
4. 新站点 MOD 与跨源合并单独提案，列出重复站点、用户可见收益、兼容成本及回滚影响。首批只迁移上述两项。

## 回退

- 审核中撤回候选分支即可，用户可继续使用旧订阅。
- 已合入 main 但尚未批准首版时，Latest 仍提供两附件。若需恢复原生成逻辑，在 main 通过新提交撤销该功能改动，重新巡检，保留巡检期间的无关提交。
- 已切换后如发现问题，先暂停自动发布，记录故障标签并保留三个实际附件。若旧 Release 仍在，将已核验的旧标签重新设为 Latest。若已清理，从上述固定基线 Git 提取 `subscriptions/index.json`、`subscriptions/extended.json` 的原始字节，按对照清单中的两条旧 SHA-256 校验，上传新回退草稿并回读，人工切换 Latest 后再核验两个公开 URL。恢复两附件发布器和对应巡检生成逻辑后才恢复调度。
- 客户端回退时先保留书架与历史备份，再把两项来源关联回原仓库。仅切换服务端 Latest 无法替设备修改已保存的仓库关联。
