# 拷贝漫画合并复核

**结论：保留分源。** `copy_web_routes` 和待选 `yuxuanmian` 1.4.8 能匿名读同一章。后者确有更广的搜索结果、较小的 WebP 文件以及裸 UUID 章节 ID。以上收益使用这个独立构建即可取得。两条网页线路均出现目录缩减，实测没有证明拼接后能恢复完整目录。多账号源的分账号书架是独有能力，但没有证据表明网页分支能继承其账号状态，也没有查到可覆盖这几个文件的合并再发布授权。因此本次交付为复核报告，没有生成候选脚本或合并回归用例。

当前适配层还以相同作品与章节实跑了四份固定源码。`copy_web_routes` 未取得目录，`copy_manga` 1.4.8 详情可读但章节无图片，多账号源返回空对象，URL 型转换源遇到 210。四份均未在这次 VeneraX 环境完成正文解码；下文另列固定脚本的直连探针和既有巡检。候选没有建立新的跨域授权或替换旧 key。[本轮逐项结果](VENERAX_ACCEPTANCE.md)

## VeneraX 证据范围

本次合并判断仅面向 VeneraX。固定脚本的匿名探针测量源入口；VeneraX 客户端证据来自仓库中同摘要的既有 `venerax` 巡检。历史 `venera-next` 记录仅供溯源，本次未启动 Next 任务。

## 匿名同书对照（2026-12-03 UTC）

查询 `火影`，样本为《火影忍者特典》，作品 ID `huoyingrenzhetedian`。章节《皆之书》的底层 UUID 为 `09a0024c-e0fb-11e8-a1df-00163e0ca5bd`。本轮在 Node 里直接调用固定 JS 的 `search.load`、`comic.loadInfo`、`comic.loadEp`，用轻量 DOM、客户端对象和转换接口适配器、空存储和普通匿名 GET。以下“本轮”结果仅代表这些入口。VeneraX 巡检结果另列。

| 构建 | 本轮搜索页 1 / 2 | 同书详情与章节 | 图片结果 |
|---|---|---|---|
| `copy_web_routes` 2.3.2，默认 copy4000 | 16 / 0，声明 1 页 | 首次详情 7 章，返回 `ep_` + UUID；入口接受带前缀和裸 UUID | 6 张，重复抽检通过 |
| 待选 `copy_manga` 1.4.8，默认 mangacopy | 12 / 12，声明 3 页，第 2 页有 12 个第 1 页未见的 ID | 首次详情 7 章，同名同 UUID，目录按组返回裸 UUID；章节入口原样使用传入的 ID | 6 张，重复抽检通过 |
| `copy_manga_multi_accounts` 1.4.1 | 既有匿名巡检的首页 27 项；本轮未重复其签名请求 | 既有 VeneraX 巡检使用同一作品和裸 UUID，详情和章节均通过。本轮对默认 API 的同书详情发一次无签名 GET，HTTP 和业务码均为 210，止于此处 | 既有 VeneraX 巡检返回 6 张，下载解码 1 张。本轮无法验证其多页字节稳定性 |
| `source_05_1be182` 0.2.0 | 用同一关键词实际调用，0 / 0 | 搜索没有可传递的详情 ID。该实现将 ID 当作 URL 解析，再将章节 URL 当作下一跳。把其他源的 slug/UUID 手工塞入不能验证其正常阅读入口 | 无可测图片。既有 VeneraX 巡检使用另一关键词也止于搜索 |

两次独立调用章节入口，各自得到相同顺序的六个 URL。在每次调用中取第 1、4、6 页，逐页核对 HTTP 200、图片 MIME、字节数及流式 SHA-256。没有落盘媒体或请求记录。

| 构建 | MIME | 第 1 / 4 / 6 页字节数 | 两轮同位置摘要 |
|---|---|---|---|
| `copy_web_routes` | `image/jpeg` | 417413 / 351141 / 346938 | 3/3 相同 |
| `yuxuanmian` | `image/webp` | 352578 / 286408 / 278490 | 3/3 相同 |

跨构建三页的字节摘要均不同。两种编码足以解释为何不能用文件哈希互认缓存。这里没有进行像素级比对。稍后再次调用同书详情，`copy_web_routes` 报目录为空，`yuxuanmian` 只交付 1 条。后者源码在解码目录为空时会接受详情 HTML 中的章节链接；单条结果不能证明目录完整。故仅凭“有章节”自动切换可能把原有 7 章缩成 1 章。同样，直接改 key 或替换历史章节 ID 会影响书架、历史记录或下载的匹配。

既有 VeneraX 匿名结果按 SHA 核对，策略为 `pages=1`、`imageSamples=1`。 1.4.1 首个失败项是发现页列表契约，2.3.2 则是排行榜列表契约。阅读链通过不代表这两个列表入口已通过。[客户端记录](../data/client-results.json) · [巡检摘要](CLIENT_RESULTS.md)

## 账号和多账号证据

1.4.1 的 VeneraX 历史账号巡检通过主账号登录、列出收藏夹、读取收藏。子账号登录与清理回调、收藏写入、退出均跳过。本轮仅取既有阶段的状态。跨账号收藏归属、合并分页顺序和会话隔离仍缺少已登录实证。[账号结果](ACCOUNT_RESULTS.md) · [阶段记录](../data/account-results.json)

本轮另在无网络、空存储适配器中，对 1.4.1 和两份待选 1.4.2 调用相同入口。仅设置两个虚构显示名。`favorites.loadFolders(作品ID)` 在三份脚本里都产生全部 `-1`、主号 `0`、两个子号 `1`、`2`，已收藏账号集为空。对 `0`、`1`、`2` 分别读第一页，三份均返回“未登录”。源码为各账号选择各自的存储槽，并为“全部”维护归并游标。此测试验证了路由和缺少会话时的行为。`copy_web_routes` 没有账号入口；1.4.8 的网页登录/收藏代码使用站点会话，其账号流程本轮未执行。

对照固定文件的文本，hea784 的 1.4.2 相对官方 1.4.1 仅变更版本及更新 URL。Magentadots 的同版本另加空 ID 检查，修正详情错误状态引用及刷新地址。这些修改中没有多账号归并逻辑改进。

## 旧 key、地区与分区、迁移和回退

当前 `index.json` 收录多账号源与网页源；转换源仍有巡检记录。下表也覆盖待选构建声明的每个独立 key，以便识别曾手动安装的同名源。[订阅索引](../subscriptions/index.json) · [巡检目录](../monitor/catalog.json)

| 旧 key | 用户可见的迁移影响与处理 |
|---|---|
| `copy_manga_multi_accounts` | 保留作品 slug、裸章节 UUID、分号书架、收藏排序和账号设置。CDN 地区 `0` 为海外（默认）、`1` 为大陆。发现页取 API 首页，分类含排行和主题；切换到网页会改变这些入口，现有会话不应跨源转移。 |
| `copy_web_routes` | 保留 `line` 的 copy4000/mangacopy 选项与 `ep_` 章节标识。网页分类“地区”的 `0/1/2` 为日本/韩国/欧美，描述作品产地。把数值直接写入多账号源的 CDN 地区会改变联网线路。首页按站点分区，题材、状态和榜单各有独立入口；迁移书架不能自动迁移这些筛选。 |
| `source_05_1be182` | 转换源使用 URL 型详情和章节标识。正常搜索未产出可对照书目；现存 URL 历史、收藏与下载应继续通过旧 key 打开。没有可验证的地区或分区映射。 |
| `copy_manga` | 多个仓库和同版本构建复用此 key。同 key 覆盖会同时替换地区、首页与章节处理代码。先按已安装文件摘要识别原构建；1.4.8 的裸 UUID、分组目录与 WebP 样本仅适用于其自身。 |
| `mangacopy` | 两个固定构建分别在详情和章节阶段中断，登录入口也不同。未建立同一书目的可读 ID 对照；保留原构建、历史和会话边界。 |
| `personal_copy` | 独立 alpha 构建有 VeneraX 通过记录；缺少与旧源共同验证的章节、分区及收藏映射，不能自动接管旧记录。 |
| `source_61_acb91b` | 搜索模板未生成有效请求；和另一转换源同名仍不足以证明详情 URL、章节 URL 或分区兼容。保留原 key。 |

**回退路径。** 本轮没有迁移或发布操作。若以后独立 key 的实验发现目录缺章、阅读位置错位或分区错配，可在 VeneraX 切回原 key 与原线路，按下表固定提交和摘要核对原脚本，再用原书架打开样本章节并核对阅读位置。若同 key 脚本曾被覆盖，应恢复用户先前安装的同摘要构建；仅恢复脚本无法撤销已重写的历史记录。因此并行评审应保留旧记录、下载和账号存储，实验数据独立保存。此回退流程是设计说明，未在用户安装中执行。

## 固定版本、试跑与许可

以下 3 个复核对象和当前待选清单中全部 19 个拷贝构建均从固定提交下载，逐文件核对完整 SHA-256。链接包含完整提交及实际路径，表中显示摘要前 12 位。待选历史试跑以**文件摘要**关联，所以同字节的其他提交或镜像能提供相同脚本的运行证据，但不能提供授权。特别是 Junkrat 的 2.3.1 对应的是 LX7kM9 历史试跑的同一摘要。[现有源目录](../monitor/catalog.json) · [文件摘要](../data/sources.zh.csv) · [待选清单](../data/pending-updates.json) · [候选实测](../data/candidate-results.json)

| 固定脚本 | key · 版本 | SHA-256 前缀 | VeneraX 既有巡检或注明的本轮探针 | 文件许可 |
|---|---|---|---|---|
| [venera-app/venera-configs](https://raw.githubusercontent.com/venera-app/venera-configs/a04e05591f7832f7166d6660546613c114d6738a/copy_manga_multi_accounts.js) | `copy_manga_multi_accounts` 1.4.1 | `1d8d8f855fed` | VeneraX 历史阅读链通过；本轮空账号路由验证 | 未见授权 |
| [Ra1nbo-w/mhy-v](https://raw.githubusercontent.com/Ra1nbo-w/mhy-v/53c133b354b968586d69d57b09e630e0e23b848f/sources/copy_manga.js) | `copy_web_routes` 2.3.2 | `7a472063e163` | 本轮 7 章、6 页，稍后目录为空 | README 未统一授权 |
| [KadishJoey/venera-json](https://raw.githubusercontent.com/KadishJoey/venera-json/180044b426aa2772be5633f511e876ddf8b347f0/source_05_1be182.js) | `source_05_1be182` 0.2.0 | `6b38e35fde75` | 同词搜索两页均空 | 未见授权 |
| [handahao666-boop/venera_comic_source](https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/76539b0fe8d1a6635b419c6176a40c97e3db2177/copy_manga.js) | `copy_manga` 1.7.2 | `3b96bb8d7338` | 详情缺少 base_url | 个人学习研究 |
| [hea784/venera-configs](https://raw.githubusercontent.com/hea784/venera-configs/ce60e313209dc9192a910e885a5c6a2b31b10798/copy_manga.js) | `copy_manga` 1.4.4 | `cfc7ddb4645b` | 详情缺少 base_url | 未见授权 |
| [hea784/venera-configs](https://raw.githubusercontent.com/hea784/venera-configs/ce60e313209dc9192a910e885a5c6a2b31b10798/copy_manga_multi_accounts.js) | `copy_manga_multi_accounts` 1.4.2 | `015642798121` | VeneraX 历史试跑地址核对失败；本轮空账号路由验证 | 未见授权 |
| [ZhiLin-Sam/venera-sources](https://raw.githubusercontent.com/ZhiLin-Sam/venera-sources/cfa87d83b41ed02886d9da7b0832265487644bc1/sources/mirror/venera_comic_source/copy_manga.js) | `copy_manga` 1.6.6 | `06ea2676323e` | 详情缺少 base_url | 镜像未获授权 |
| [hp5588/venera-sources](https://raw.githubusercontent.com/hp5588/venera-sources/c3d9fbcc85711a5f3f19df693d353acab296a22d/sources/copy.js) | `personal_copy` 0.1.0-alpha.2 | `970460752771` | VeneraX 历史试跑通过 | 未见授权 |
| [istayheart/my-venera-sources](https://raw.githubusercontent.com/istayheart/my-venera-sources/0ebb89e6326a5a20d49b5cc3b7739d3d1ea2f609/mangacopy_1_4_5.js) | `mangacopy` 1.4.5 | `d76d21887830` | 详情缺少 base_url | 未见授权 |
| [Junkrat9527/venera-sources](https://raw.githubusercontent.com/Junkrat9527/venera-sources/9a82f61848daa18d2bcf4ffbc907e4a19e1a8e29/copy_manga.js) | `copy_manga` 2.3.1 | `ea1f834157ac` | 初始化未完成 | 未见授权 |
| [KadishJoey/venera-json](https://raw.githubusercontent.com/KadishJoey/venera-json/180044b426aa2772be5633f511e876ddf8b347f0/source_61_acb91b.js) | `source_61_acb91b` 0.2.0 | `ac108c730710` | 搜索生成非法模板 URL，本轮亦未能发出有效请求 | 未见授权 |
| [lldaydayhappy/venera-sources](https://raw.githubusercontent.com/lldaydayhappy/venera-sources/c4c746845a2100fed299ae5225e07f5385eb5042/copy_manga.js) | `copy_manga` 2.3.1 | `9f248fb4b64d` | 初始化未完成 | 未见授权 |
| [LX7kM9/venera-configs](https://raw.githubusercontent.com/LX7kM9/venera-configs/2a6b4638926e60b0c9fef886c5150d48e64158ed/copy_manga.js) | `copy_manga` 2.4.0 | `ead40dd8254e` | 初始化未完成 | 自定义二改条款 |
| [Magentadots/venera-configs](https://raw.githubusercontent.com/Magentadots/venera-configs/a45ef9b84eea4054a1c7cfdfad40ffb3879e9556/sources/copy_manga.js) | `copy_manga` 1.6.1 | `b352baa7ce4d` | 详情缺少 base_url | 未见授权 |
| [Magentadots/venera-configs](https://raw.githubusercontent.com/Magentadots/venera-configs/a45ef9b84eea4054a1c7cfdfad40ffb3879e9556/sources/copy_manga_multi_accounts.js) | `copy_manga_multi_accounts` 1.4.2 | `d70f680003d1` | 历史搜索 worker 退出；本轮空账号路由验证 | 未见授权 |
| [maplessovo/venera-configs](https://raw.githubusercontent.com/maplessovo/venera-configs/213fa29faff51e446a85fc2b737f439921cd05dc/copy_manga.js) | `copy_manga` 1.4.4 | `d6f574c13a37` | 详情缺少 base_url | 未见授权 |
| [nightcat3254/venera-sources](https://raw.githubusercontent.com/nightcat3254/venera-sources/293d647adfc1fbd9d70af161bb1dad980dcb6b89/copy_manga.js) | `copy_manga` 1.4.4 | `962506c70015` | 详情缺少 base_url | 未见授权 |
| [xiaoxingmian/venera-configs](https://raw.githubusercontent.com/xiaoxingmian/venera-configs/aa9fea3526294435982e765cc96ce916be6748a6/copy_manga.js) | `copy_manga` 1.6.1 | `e0a8d25704b8` | 详情被站点限制 | 未见授权 |
| [YUIRIKIiii/venera-sources](https://raw.githubusercontent.com/YUIRIKIiii/venera-sources/a74dad6fc320dd6dedea7d94f051e3497ebad800/mangacopy.js) | `mangacopy` 1.1.1 | `6aa12f16583d` | 章节未下发图片数据，站点要求登录 | 未见授权 |
| [yuxuanmian/venera-configs](https://raw.githubusercontent.com/yuxuanmian/venera-configs/de37c2bd7d7007adc622534cceb53f339f908a95/copy_manga.js) | `copy_manga` 1.4.8 | `f4260141dea3` | VeneraX 历史核心链通过；本轮 7 章、6 页，稍后目录仅 1 条 | 未见授权 |
| [zakkida/venera-sources](https://raw.githubusercontent.com/zakkida/venera-sources/a5d8118da700c44f4823e82494d4ca816054afaf/copy_manga.js) | `copy_manga` 1.4.4 | `fcb90412e0d1` | 详情缺少 base_url | 未见授权 |
| [zakkida/venera-sources](https://raw.githubusercontent.com/zakkida/venera-sources/a5d8118da700c44f4823e82494d4ca816054afaf/copy_manga_multi_accounts.js) | `copy_manga` 1.4.4 | `e2ba75d47461` | 文件名带 multi_accounts，声明 key 为 copy_manga；详情缺少 base_url | 未见授权 |

许可栏的“未见授权”表示在固定脚本、所在提交的文件树及可取得的根 README 中，未找到适用于该脚本的明确修改及再发布条款。所有 18 个仓库的提交树均完整返回。Junkrat、istayheart 的根 `README.md` 返回 404。公开镜像和脚本中的更新地址均不能补足作者授权。以下是需要单独区分的条款。

- Ra1nbo-w 明说来源说明不构成额外授权，仓库没有统一许可证。[固定 README](https://github.com/Ra1nbo-w/mhy-v/blob/53c133b354b968586d69d57b09e630e0e23b848f/README.md)
- handahao666-boop 写明个人学习研究用途。其 Apache-2.0 许可限定于清单所列 20 个 Mihon 转换源，清单没有 Copy。ZhiLin-Sam 的 NOTICE 明说本仓库不授予许可，并将该目录列为授权未解决的原样镜像。[转换清单](https://github.com/handahao666-boop/venera_comic_source/blob/76539b0fe8d1a6635b419c6176a40c97e3db2177/docs/Mihon转Venera漫画源发布记录_2026-11-12.md) · [镜像 NOTICE](https://github.com/ZhiLin-Sam/venera-sources/blob/cfa87d83b41ed02886d9da7b0832265487644bc1/NOTICE.md)
- LX7kM9 README 的自定义条款为“允许二次修改发布但不允许直接搬运原创源”。它没有使用命名开源许可证，且 README 同时提及基于 Venera-App 源修改。这项说明不足以授予其他作者的代码权利。该构建 VeneraX 历史试跑止于初始化。[固定 README](https://github.com/LX7kM9/venera-configs/blob/2a6b4638926e60b0c9fef886c5150d48e64158ed/README.md)

最有希望的组合是网页匿名阅读加独立的主号及子号书架。实测支持共享作品 ID 和一个章节的对应关系，尚无互补线路恢复完整目录的成功样本、跨账号书架回归结果或覆盖两套实现的授权。保持各自的章节命名、图片策略与账号存储边界，能保留已经验证的功能。
