# Vensrc 三订阅：补录四个已验证的官方原件

内容标签 `rolling-81e82523a37eff89`。以生产版 `rolling-7fa5ce36435a0eeb` 为基线，主订阅追加 `hitomi` 1.1.2、`jcomic` 1.0.0；扩展追加 `Komiic` 1.0.3、`goda` 1.2.1。原有 92 个条目保持顺序及所有字段，包括 BB-CHICKEN `jm` 完整作者日志。MOD 附件字节不变。现为 **主 28、扩展 64、MOD 4，共 96 个唯一 key**。

四项使用 [venera-app/venera-configs 固定官方源码](https://github.com/venera-app/venera-configs/tree/a04e05591f7832f7166d6660546613c114d6738a)，非合并或改写。依据定版站点热度，hitomi.la、jcomic.net 在 9、10 月各连续两月达 high；komiic.com 两月 hold，godamanga.com 两月 unknown，故后两项归扩展。热度不是用户数。

| 归属与官方版本 | VeneraX 2.3.6 匿名实测：搜索返回的作品 → 详情 → 章节 → 下载及解码 |
| --- | --- |
| 主 · `hitomi` 1.1.2 | `naruto` 返回 25 项，图集 4375654 的默认单章有 104 图；首图 33,842 字节、1732 × 1193。 |
| 主 · `jcomic` 1.0.0 | `火影` 返回 21 项，选中实际返回作品，详情给出的章 1 有 28 图；首图 97,863 字节、750 × 1000。此处使用成功的搜索运行，未使用先前全标题零结果的直达样本。 |
| 扩展 · `Komiic` 1.0.3 | `火影忍者` 返回 3 项，作品 207、章 2847 有 190 图；首图 327,722 字节、980 × 1412。 |
| 扩展 · `goda` 1.2.1 | `火影忍者全彩版` 返回 5 项，选择实际作品，章 `5205@412417` 有 57 图；首图 133,120 字节、623 × 960。与旧目录同 key 构建字节相同，规范来源改为官方固定点。 |

阅读证据采用 2026-12-03 16:23–16:24 UTC 的固定源码和真实 VeneraX 桥接回调；验证各一张正文图片，不能外推全部章节、地区或账号。此次补录不改变授权边界，不把其它待核实来源列入订阅。

| 固定下载 | 条数 | SHA-256 |
| --- | ---: | --- |
| [index.json](https://raw.githubusercontent.com/laincat/vensrc/ec5e246bf6761997b446d4bef537f6f0bc2186f5/reports/batches/official-four-a04e055/index.json) | 28 | `4158d99ca33414038fc311b70f3498022f605b01fa7d88d76d968529adbbe0e3` |
| [extended.json](https://raw.githubusercontent.com/laincat/vensrc/ec5e246bf6761997b446d4bef537f6f0bc2186f5/reports/batches/official-four-a04e055/extended.json) | 64 | `fc3392600461b006a7198e7f169ed65e900ec1e3a921ce52bb85cec8901371a6` |
| [mods.json](https://raw.githubusercontent.com/laincat/vensrc/ec5e246bf6761997b446d4bef537f6f0bc2186f5/reports/batches/official-four-a04e055/mods.json) | 4 | `5834ebffb08eca8caa90d400f56233d8d00d3420283fa12132190acaacf4d28f` |
