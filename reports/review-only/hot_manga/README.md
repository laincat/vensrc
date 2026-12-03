# 热辣漫画 1.0.3 审阅候选

`hot_manga` 的选中源与 `relamanhua` 声明的公开网页入口指向同一部作品、同一章。两者的默认 API 使用不同主机。供体 API 在匿名详情请求返回 403，其后端身份与章节响应仍未验证。候选仅在选中源上实现可独立验证的分页改进。适用范围是本地审阅，正式索引和安装源均沿用原文件。

## 来源与许可

| 输入 | 固定版本 | 文件 SHA-256 |
| --- | --- | --- |
| 项目自建 `hot_manga`，MOD 1.0.2 | [laincat/vensrc，896f1ec](https://raw.githubusercontent.com/laincat/vensrc/896f1ec3cf292c81aea6b99c330fdd93fe60a675/sources/hot_manga.js) | `26d00d38f6fe285e3faab89cb1913c5de2c94603458a28725a19a2c98623c322` |
| `relamanhua`，1.0.0 | [handahao666-boop/venera_comic_source，f74b80b](https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/f74b80b247dab8a264da5b4e53b01020e8c2d812/relamanhua.js) | `02e74b777aa3e51bc06a0bb6550c73a785be98e0bb79f55baa83bce5e9106e59` |
| 本地候选，1.0.3 | [hot_manga.js](hot_manga.js) | `e4fe8d96968635005958ebc2c728647df0fb7faf208df87c56e68e3e381f1327` |

供体文件头标明 `SPDX-License-Identifier: Apache-2.0` 并致谢 Keiyoushi contributors。本次借鉴其按实际返回长度推进、识别无新章节及条件排序的实现，改写为分组、裸 UUID 形式。源文件头标注了修改，附完整 Apache License 2.0。该许可声明适用于供体贡献。选中底本按项目自建来源记录。[供体注明的 Mihon 来源](https://github.com/keiyoushi/extensions-source/tree/db87bdbe77f8209d47cf5665b43ccd3ee7a3395f/src/zh/relamanhua) · [许可全文](LICENSE.txt)

## 同作品核对，2026-12-03 UTC

固定书号 `huoyingrenzhetedian`，书名《火影忍者特典》，作品 UUID `ea79f15a-9b84-11e8-baee-c8ff287e7c9d`。固定章节《皆之书》的 UUID 为 `09a0024c-e0fb-11e8-a1df-00163e0ca5bd`。

| 入口 | 匿名实测 |
| --- | --- |
| 选中源 `api.2024manga.com` | 正常 `comic2` 详情返回上述书名、书号和作品 UUID；默认组返回 7 章，含该章 UUID 和父书号。正常章节响应同名同 UUID，`is_lock=false`、`is_login=false`，共 6 个图像条目。三个 HTTP 状态及业务码均为 200。 |
| 供体 `api.manga2026.xyz` | 按固定脚本的公开 GET、Referer 和 `platform=1` 访问同一书号的 `comic2` 详情，HTTP 403。该主机探测止于此处。供体源码要求 `ep_` 输入，在请求正常章节路径前取出 UUID，且仅接受 `is_lock === false`。 |
| 供体声明的移动网页 | 移动详情页经站方 302 跳至公开 `www` 作品页，HTTP 200。HTML 标题含《火影忍者特典》和「熱辣漫畫」，页面源码含上述完整作品 UUID，以及 `/comic/huoyingrenzhetedian/chapter/09a0024c-e0fb-11e8-a1df-00163e0ca5bd` 链接。核对仅取作品 HTML，响应为 14,302 字节，SHA-256 `ee849b108df8a7b9e8a1ff420bb81f225e9b0c6f63715b1fb19474454f904f9f`。 |

公开网页与选中 API 的作品及章节标识直接对应。此次结论限于该公开目录样本；供体 API 是否由同一后端提供服务仍待直接证据。候选网络调用全部沿用选中源，账号、私有收藏、供体域名及网页跳转均未引入。[选中源详情](https://api.2024manga.com/api/v3/comic2/huoyingrenzhetedian?in_mainland=true&platform=3) · [供体声明的网页入口](https://m.2024manga.com/v2h5/details/comic/huoyingrenzhetedian) · [公开目录页](https://www.2024manga.com/comic/huoyingrenzhetedian)

## 变更与回归

- 每组按服务端实际返回条数推进偏移。页内及跨页重复 ID 去重。整页无新增 ID 或已知总数尚未读完便返回空页时报告错误，避免把残缺目录当作完整结果。缺总数时读到空页。
- 仅当组内所有可见章都提供有限数值 `ordered` 时按其稳定排序。排序字段不完整时保留首次出现顺序。沿用分组名、裸章节 ID 和作者标签搜索。阅读入口额外识别 `ep_` 加完整 UUID，选项仍支持 `h1500x`、`h800x`。
- 作者检索也带 `free_type=1`。列表、分组与章节行过滤显式私有或拒绝标记。详情、正文或图像条目标记限制访问时终止，即使响应附带图片 URL。后页重复 ID 出现限制标记时，从最终章节表剔除。
- 独立合成回归用每次最多两条的接口返回五章。1.0.2 只读到两章，候选按偏移 0、2、4 收齐五章。另测重复页、提前空页、缺总数、混合排序字段、私有条目、拒绝优先、作者回查及两种章节输入。5 项测试全部通过。运行 `node --test hot_manga.test.mjs`。[测试源码](hot_manga.test.mjs)

## VeneraX 匿名配对

从固定发布索引回读 `hot_manga` URL，校验索引 SHA-256 `fc4a85bbd225097fb35b064cec5f783246302a2a901ad48493ca0747e1036ec6` 及脚本逐字节等于冻结 Git blob。CLI 固定 `dd6ded39844e56902d3880b1fc1c201a6d1d1fda`、Node v26.12.1、VeneraX `a4e20b9f14061fd333e89ca31c6458571e7a7e00`。从固定提交导出 CLI，校验锁文件、生产补丁、适配器及 profile 文件，启用已有匿名阅读保护。各次运行独立数据目录，实际回调参数已核对。运行 `python -B replay.py <已备妥的巡检CLI目录>` 可重放。[固定发布索引](https://raw.githubusercontent.com/laincat/vensrc/a7bac5c1629b1f4af514ab8398683e1fd6a1173b/subscriptions/mods.json) · [重放脚本](replay.py) · [逐阶段记录](paired.json)

| 构建与输入 | 搜索「火影」 | 固定详情 | 固定章节 | 首图下载与解码 |
| --- | ---: | --- | ---: | --- |
| 发布版 1.0.2，裸 UUID | 27 | 通过 | 6 图 | 352,604 字节，解码通过 |
| 候选 1.0.3，裸 UUID | 27 | 通过 | 6 图 | 352,604 字节，解码通过 |
| 候选 1.0.3，`ep_` 加 UUID | 27 | 通过 | 6 图 | 352,604 字节，解码通过 |

每次实测只下载并解码一张图。公开样本的七章可一次取齐，多页收益由上述限页回归验证。

## 回退

此次交付只增加本审阅目录。临时安装候选后，可用同 key 的固定 1.0.2 脚本覆盖并核对表中 SHA-256。候选输出的分组、书号及裸章节 ID 可由底本继续读取；仅有 `ep_` 输入的调用方回退后须传入裸 UUID。未执行跨 key 历史、收藏或账号迁移。[冻结版脚本](https://raw.githubusercontent.com/laincat/vensrc/896f1ec3cf292c81aea6b99c330fdd93fe60a675/sources/hot_manga.js)
