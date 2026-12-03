# 历史记录：首批 MOD 四组匿名 CLI 复测

此记录在收敛到 VeneraX 之前生成，用于审阅已冻结的源码及历史适配层。现行验收见 [VeneraX 实测](VENERAX_ACCEPTANCE.md)。

2026-12-03 UTC，两份冻结脚本在 VeneraX 2.3.6 与 Venera-Next 1.18.0 的固定 CLI 适配器上再次完成搜索、固定详情、章节取图及一张正文图片的下载和解码。四组共记录 108 个阶段，80 次通过、28 次跳过、0 次失败、0 次恢复。机器记录按原顺序保留每次调用的 ID、路径、状态、分类和耗时，包括重名的 `comic.onClickTag`。`category: null` 表示 CLI 未给分类。保留的输出指标限于计数和字节数。[完整脱敏记录](MODS_FOUR_STAGE_RECHECK.json)

| CLI 配置 | 源 | 搜索结果数 | 章节图片数 | 正文样本字节数 | 正文解码 | 通过／失败／跳过 | 整源状态 |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| VeneraX | hot_manga | 27 | 6 | 352604 | 通过 | 20／0／0 | passed |
| VeneraX | wnacg | 24 | 131 | 339994 | 通过 | 20／0／14 | partial |
| Venera-Next | hot_manga | 27 | 6 | 352604 | 通过 | 20／0／0 | passed |
| Venera-Next | wnacg | 24 | 131 | 339994 | 通过 | 20／0／14 | partial |

## 与首轮逐项比较

| 配置 | 首轮 UTC 起止（同日） | 本轮 UTC 起止（同日） | 整轮耗时变化 |
| --- | --- | --- | --- |
| VeneraX | 06:58:40.552–06:58:51.351 | 07:17:47.253–07:17:53.069 | 10.799 → 5.816 秒 |
| Venera-Next | 06:58:40.544–06:58:51.344 | 07:17:53.193–07:17:58.723 | 10.800 → 5.530 秒 |

逐组核对首轮留存的六个阶段，适配器标识、阶段状态、CLI 输出摘要、表中三个数值均一致；整源状态、各状态计数及能力计数也一致。耗时只代表各次现场采样。首轮仅留存这六个阶段的明细，其余阶段首次在本轮留下可逐项比对的记录。[首轮阶段摘录](MODS_CLIENT_LIVE.json)

两配置上，`hot_manga` 的四个 explore 入口、分类列表和缩略图下载／解码均通过。`wnacg` 的排行、章节缩略图列表和缩略图下载／解码均通过。每个配置的 14 个跳过项包括 3 个 `credentials_missing`（Cookie 验证、网络收藏夹及列表）、1 个 `interactive_required`（WebView 状态）、1 个 `dependency_failed`（登录成功回调）和 9 个 `mutation_disabled`（退出、3 个收藏写操作、5 个设置回调）。

## 固定输入与证据范围

两配置均用 `火影` 搜索。`hot_manga` 1.0.1 固定漫画 `huoyingrenzhetedian` 和章节 `09a0024c-e0fb-11e8-a1df-00163e0ca5bd`；`wnacg` 1.4.2 固定漫画 `397513`，章节由源返回。两源均使用空设置、一页列表、一张图片样本、零重试。源码 SHA-256 与首轮相同，完整请求预算及摘要见 JSON。按回放夹具使用全新 CLI 副本、仓库补丁和适配层，两配置各有独立空运行目录，全程匿名。[历史回放说明](https://github.com/laincat/vensrc/blob/27ebf3d2dfd818562d686aa3f90d1b05b56d5846/reports/mods-client-fixtures/REPLAY.md)

CLI 固定于 `dd6ded39844e56902d3880b1fc1c201a6d1d1fda`。本轮直接取得两客户端固定提交清单中的五个文件并逐一核验 SHA-256；四次 `runtime.load` 均返回对应配置名、提交与 bootstrap 摘要。执行宿主为 Windows Node v26.12.1。固定客户端提交及文件摘要随本轮记录保存。[适配器清单](../monitor/clients.json)

安装、切换来源、同版本替换，以及第 7 页历史和 `Shelf` 条目的持久化证据来自首轮生产 Dart 方法的隔离夹具。本轮只重跑 CLI 现场访问；安装版桌面窗口的端到端迁移仍待验证。[首轮迁移方法与覆盖范围](MODS_CLIENT_REGRESSION.md)
