# Vensrc

面向 [VeneraX](https://github.com/Kyosee/VeneraX) 整理并巡检漫画源。当前主要适配 VeneraX（核对基线 2.3.6），Venera-Next 仅保留历史核对记录，不再作为收录、替代或验收依据。公开订阅使用人工批准的冻结快照。[当前 Release](https://github.com/laincat/vensrc/releases/latest) 提供本期订阅更新日志和三个附件的 SHA-256。发布完成后只保留当前 Release，历史快照按 Git 标签追溯。

| 订阅 | 固定下载 |
| --- | --- |
| 主订阅 | [index.json](https://github.com/laincat/vensrc/releases/latest/download/index.json) |
| 扩展订阅 | [extended.json](https://github.com/laincat/vensrc/releases/latest/download/extended.json) |
| MOD | [mods.json](https://github.com/laincat/vensrc/releases/latest/download/mods.json) |

[订阅安装与收录规则](docs/订阅与版本规则.md) · [巡检、候选产物及发布](docs/巡检与自动化.md) · [已冻结的发布快照](reports/batches/)

## 依赖维护

Dependabot 每天检查 Actions，patch/minor 合成一个 PR。**本仓的 Dependabot PR 由 validated-merge 在 validation 绿后自动合**（`dependabot-auto-merge.yml` + `scripts/dependabot_merge.py`）：只有 patch/minor、且被合并的那个提交本身跑过 CI 才合，major 与无法确认的元数据一律不动，留给人工。这条路与 VeneraCat 家族（Core / Sources / Nekophage / Nekularity / nsgo-pilot）不同 —— 那五个仓一律人工合并。
