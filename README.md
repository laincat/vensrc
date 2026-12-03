# Vensrc

为 VeneraX 与 Venera-Next 整理、巡检社区漫画源。主订阅按 VeneraX 结果收录，Venera-Next 使用相同样本独立对照。

## 订阅

在客户端的漫画源仓库管理中添加所需列表的固定地址。三个列表可同时添加。审核分支中的三个 JSON 是候选快照，MOD 的 Latest 地址在人工批准并切换后生效。

| 列表 | 固定地址 |
| --- | --- |
| 主订阅 | [index.json](https://github.com/laincat/vensrc/releases/latest/download/index.json) |
| 扩展订阅 | [extended.json](https://github.com/laincat/vensrc/releases/latest/download/extended.json) |
| MOD 订阅 | [mods.json](https://github.com/laincat/vensrc/releases/latest/download/mods.json) |

主订阅收录满足阅读门槛且有热度证据的原版，扩展收录其余可读原版。本仓自改、合并或独立维护的版本优先进入 MOD。各端和各项能力的实测状态见[双端报告](reports/CLIENT_RESULTS.md)。

## 文档

- [首版三索引候选、迁移差异与回退](reports/MODS_FIRST.md)
- [订阅安装、收录条件与版本规则](docs/订阅与版本规则.md)
- [每日巡检、自动化与结果报告](docs/巡检与自动化.md)
