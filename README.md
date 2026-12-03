# Vensrc

为 VeneraX 整理、巡检社区漫画源。正式收录、候选晋级与发布均以 VeneraX 的固定样本证据为准。

## 订阅

在客户端的漫画源仓库管理中添加所需列表的固定地址。三个列表可同时添加。审核分支中的三个 JSON 是候选快照，MOD 的 Latest 地址在人工批准并切换后生效。

| 列表 | 固定地址 |
| --- | --- |
| 主订阅 | [index.json](https://github.com/laincat/vensrc/releases/latest/download/index.json) |
| 扩展订阅 | [extended.json](https://github.com/laincat/vensrc/releases/latest/download/extended.json) |
| MOD 订阅 | [mods.json](https://github.com/laincat/vensrc/releases/latest/download/mods.json) |

主订阅收录满足阅读门槛且有热度证据的原版，扩展收录其余可读原版。本仓自改、合并或独立维护的版本优先进入 MOD。两源新版本的实测结果见[当轮审核记录](reports/ROUND_47063583529.md)。

## 文档

- [新批搜索修复、合成候选与只读三索引](reports/SEARCH_MOD_BATCH.md)
- [上轮两段日志、固定三件及主扩 92 项整合审核](reports/MOD_CUMULATIVE_REVIEW.md)
- [已通过的上轮审核、阅读实测与窗口换库](reports/ROUND_47063583529.md)
- [前次审核与设计依据](reports/MODS_FIRST.md)
- [订阅安装、收录条件与版本规则](docs/订阅与版本规则.md)
- [巡检入口、自动化与结果报告](docs/巡检与自动化.md)
