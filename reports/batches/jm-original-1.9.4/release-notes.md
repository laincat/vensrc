# Vensrc 三订阅：主索引新增禁漫天堂 1.9.4

内容标签 `rolling-7fa5ce36435a0eeb`。以上一生产版 `rolling-d089cb8b3f4fb454` 为基线，按人工指名仅在主索引末尾加入 `jm`。主 26、扩展 62、MOD 4，共 92 个唯一 key。扩展与 MOD 附件沿用上一版字节。

`jm` 使用 BB-CHICKEN 的原版 `recode-jm.js`，固定提交 `5996229a5b7387c66082b19ba5dc5d4e0f3e1aef`，SHA-256 `fc26300c3e48c82eabb670c1a425d02a3e63c98b3ca8c6366a1b0dae5f6ca584`。描述逐字取自同提交 `index.json` 与 `version.json`，保留四条原文及换行。[固定候选](https://github.com/laincat/vensrc/blob/b57d52ab8aa927a11d143e7539a8115a4372a185/reports/candidates/BB-CHICKEN-jm-1.9.4.json) · [作者原文](https://github.com/BB-CHICKEN/venera-jm/blob/5996229a5b7387c66082b19ba5dc5d4e0f3e1aef/version.json)

上轮正式巡检中该源搜索超时、详情及章节请求失败。本次人工指名引用依据另含 2026-12-03 13:40 UTC 的 VeneraX 2.3.6 作品码样本：输入 `1485211`，从实际详情选中 `ep_1485211`；章节返回 214 页，抽取第 1、107、214 页，均完成正文下载、插件变换与解码，均为 800 × 1169。此样本验证了作品码入口及三个抽样页，未覆盖关键词搜索、全章逐页或真实账号功能。[同窗实测及逐页摘要](https://github.com/laincat/vensrc/blob/8cc9d9bb3d4e18ad37c0c6590fd27cbbb0cf7e6a/reports/JM_SAME_WINDOW.md)

| 固定下载 | 数量 | SHA-256 |
| --- | ---: | --- |
| [index.json](https://raw.githubusercontent.com/laincat/vensrc/0a3f5c0d6c9f79a11d4838c2834f145a13ca6d4e/reports/batches/jm-original-1.9.4/index.json) | 26 | `7cebb10c70a4d87bac2dd1c00c126d94d1c9d2def62a575f74712e49eb675fb7` |
| [extended.json](https://raw.githubusercontent.com/laincat/vensrc/0a3f5c0d6c9f79a11d4838c2834f145a13ca6d4e/reports/batches/jm-original-1.9.4/extended.json) | 62 | `45ee8aee7cad0a35392dfe7c9e98fe1057c3a7aba1598a2fd5ba05a7cada5c89` |
| [mods.json](https://raw.githubusercontent.com/laincat/vensrc/0a3f5c0d6c9f79a11d4838c2834f145a13ca6d4e/reports/batches/jm-original-1.9.4/mods.json) | 4 | `5834ebffb08eca8caa90d400f56233d8d00d3420283fa12132190acaacf4d28f` |
