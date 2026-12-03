# NamiComi 中文独立审阅版

候选文件为 `namicomi.js`，SHA-256 为 `7b1cc46f31925d45da9b780838b0f359b6215f3364ce3544fc4e9c6f32e6c795`。保留来源键 `namicomi` 和基础版元数据版本 `1.0.0`，以文件摘要区分构建。此文件只供隔离审阅，更新地址为空。

## 固定输入与许可

按清单中 `namicomi` 行下载两个固定提交的原始文件并逐字节核对 SHA-256。两者文件头均标明 `SPDX-License-Identifier: Apache-2.0`，并署名 Keiyoushi contributors、链接到原 Mihon 扩展的固定提交。两个提交的仓库根目录均未列出 LICENSE、COPYING 或 NOTICE 文件。候选保留原三行声明，增加本次修改说明，随附 Apache 官方许可证全文。[六项决策清单](../../DECISIONS_2EE17A5_LINK_PINS.csv) · [许可证](LICENSE.txt)

| 用途 | 固定文件 | SHA-256 |
| --- | --- | --- |
| 基础阅读器 | [handahao666-boop / a59bdea](https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/a59bdea5b75b00f3770c2b831ef830aac05cc67e/namicomi.js) | `58374211f1bd2fdc04b877d21ff487b104b09954bc23eddc91660af7c0ecfee4` |
| 同站分支的导入与章节兼容逻辑 | [LX7kM9 / dbdbb6c](https://raw.githubusercontent.com/LX7kM9/venera-configs/dbdbb6c9b3b5f626971610da763eb0775aa609c2/namicomi.js) | `33d61a5ad8a096741fbc71ab121e71afba71f3b7227cf7dd5450181a02adc329` |

## 变更记录

- 以基础版为底稿，保留繁简双语检索、发现栏名称、分类、去重、目录顺序、游客权限过滤及正文分页。
- 移植分支的官网导入入口与 `idMatch`，在回调内独立校验完整地址。接受 HTTP(S) 下的 `namicomi.com` 或 `www.namicomi.com`、`/title/<ID>`，以及 `zh`、`zh-hant`、`zh-hans`、`en` 前缀。可带单段字母数字及连字符组成的标题别名、尾斜杠、查询和片段。拒绝其他主机、用户信息、显式端口、多余路径段及非八位作品编号。
- 采用分支的裸章节编号兼容思路，去除一层可选 `ep_` 后复用基础版的八位 ASCII 字母数字校验。目录继续生成带前缀的键。本次验证使用同一个已知章节的两种输入，未取得真实用户历史记录，也没有支持六至十二位长度的样本。

## 配对验证

2026-12-03 UTC，使用准备好的巡检 CLI、VeneraX 2.3.6 原始 bootstrap 与临时隔离状态。两侧均检索 `愛上我前未婚夫的祖父`，以 `73hLs8EN` / `ep_EiiT84c6` 读取匿名公开样本。CLI 各自扫描单一来源目录，采用 `check namicomi --no-env --json --config <config> --output <dir>`，配置 `pages=1`、`imageSamples=1`、`retries=0`、`concurrency=1`，并传入同一作品、章节、关键词及 `https://namicomi.com/zh/title/73hLs8EN`。

| 实测项 | 基础版 | 候选版 |
| --- | --- | --- |
| CLI 阶段 | 16 项通过 | 18 项通过，含链接及作品 ID 校验 |
| 官网作品链接的回调结果 | 无回调 | `73hLs8EN`，可继续载入详情 |
| `EiiT84c6` | 请求前拒绝 | 与带前缀输入返回同一有序页表 |
| 同词命中、游客章节、正文页数 | 1、3、44 | 1、3、44 |
| 首张正文图解码 | 2050 × 773，21030 字节 | 相同尺寸、字节数及内容摘要 |

`pair.mjs` 分别在两个来源实例上执行检索、详情、章节读取及解码，比较检索结果 ID、带名称的有序章节表、完整有序页表及首图摘要。受控夹具还覆盖繁简重复搜索结果、两种语言的可读章节、隐藏受限章节、全部受限时中止，以及异常主机、路径、章节输入在发起正文请求前被拒绝。在线验证仅在目标章节出现在游客目录时继续，遇到受限响应即终止。验证范围为 CLI 和 bootstrap 回调，手机系统链接分发尚未实测。各次 UTC 起止时间、环境固定值、报告摘要及比较结果见[脱敏证据](evidence.json)。

复测时设置 `VENERA_PATROL_DIR` 指向已准备好的 CLI 目录，在本目录执行下列命令，参数为上表基础文件的本地副本。首条仅用夹具，第二条访问公开接口并解码一张图片。

```sh
node pair.mjs /path/to/pinned/base.js
node pair.mjs /path/to/pinned/base.js --live
```

## 回滚

在隔离审阅配置中移除候选目录，改为只加载上表基础文件，核对基础 SHA-256 后重载来源。两版使用相同来源键，复测时应分开加载。已有 `ep_` 目录键可直接用于基础版，手工输入的裸章节编号需补回 `ep_`。本次交付位于审阅目录，回滚无需调整订阅或线上索引。
