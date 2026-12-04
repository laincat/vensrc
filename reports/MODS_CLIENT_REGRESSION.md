# 历史记录：首批 MOD 客户端回归实测

此记录对应首轮审核时的客户端与适配层。现行验收只使用 VeneraX。以下命令、夹具和其它客户端结果均按当时的固定版本解释。

2026-12-03 UTC，Windows x64。`hot_manga` 和 `wnacg` 的候选字节在两个 CLI 客户端配置上均完成匿名搜索、固定详情、章节、正文图片下载与解码。两个固定提交的 Flutter 客户端也在隔离测试目录完成旧脚本安装、显式切换和同版本替换，切换后重新读取到原阅读页码及本地书架条目。**仅添加 `mods.json` 不足以证明迁移成功**，尤其是两个条目均保留旧版本号。

## 现场访问证据 · 客户端 bootstrap + CLI 宿主

两端分别运行，使用空运行时目录、本仓库的适配层与各自固定的 `assets/init.js`。每格为该次运行的原始阶段结果。解码阶段要求实际图片宽、高均大于零；CLI 摘要只保留字段名，无法从中还原具体宽高。表内下载量为一张正文图片的字节数。逐次运行 ID、UTC、输入策略、源码 SHA-256、原始报告 SHA-256、阶段计数和耗时见 [脱敏阶段摘录](MODS_CLIENT_LIVE.json)。

| 配置 | 源 | 搜索结果数 | 固定详情 | 章节图片数 | 正文下载 | 正文解码 | 总阶段通过／失败／跳过 |
| --- | --- | ---: | --- | ---: | ---: | --- | --- |
| VeneraX | hot_manga | 27 | 通过 | 6 | 352604 | 通过 | 20／0／0 |
| Venera-Next | hot_manga | 27 | 通过 | 6 | 352604 | 通过 | 20／0／0 |
| VeneraX | wnacg | 24 | 通过 | 131 | 339994 | 通过 | 20／0／14 |
| Venera-Next | wnacg | 24 | 通过 | 131 | 339994 | 通过 | 20／0／14 |

两源搜索词均为 `火影`。`hot_manga` 的漫画 ID 为 `huoyingrenzhetedian`，章节 ID 为 `09a0024c-e0fb-11e8-a1df-00163e0ca5bd`。`wnacg` 使用漫画 ID `397513`，由源返回章节。`wnacg` 的跳过项涉及账号、网络收藏及设置回调，整源结果为 partial。本地书架另由下述客户端数据库测试覆盖。

## 迁移证据 · 生产 Dart 方法，隔离数据夹具

- **VeneraX** 使用真实 `ComicSourceParser.createAndParse` 和 `ComicSourceManager.add` 安装旧索引所指的脚本，记录旧来源。回环 HTTP 服务分别提供本分支切换后的三份目录，以及旧目录与 MOD 同时提供该 key 的情境。切换后，`checkComicSourceUpdate()` 报 0 项更新，`originId` 仍为旧库，`updateLibraryId` 已为 MOD，唯一提供库为 MOD，解析出的下载地址等于候选固定 URL。在重叠情境中两个库都出现在提供列表。夹具执行选择器确认回调所用的来源写入、清理钩子和真实 `updateSourceFile()`，从候选 HTTPS 地址下载、替换并重新加载。两源的实际文件和来源均通过断言。选择器点击由方法调用代替。测试版号与路径通过平台测试接口注入，桌面窗口生命周期未运行。[VeneraX 夹具](mods-client-fixtures/venerax_test.dart)
- **Venera-Next** 使用 `SourceRepositories.save/parseCatalog` 解析真实旧索引和 MOD 索引，`ComicSourceManager.installScript` 以旧字节及来源安装两源。生产方法 `link` 更新来源和固定 URL，当场读取安装文件仍为旧字节。随后显式调用 `SourceUpdateService.update`，断言请求顺序是 MOD 目录、候选固定 URL。Dio 夹具只为这两个精确 URL 返回目录和候选字节。真实管理器完成替换并写盘，两源文件和来源均通过断言。该步骤的下载响应是夹具；两条固定 HTTPS 源码另经匿名 GET 逐字节核对。[Venera-Next 夹具](https://github.com/laincat/vensrc/blob/fa3d91d7a54c629377e5a043cce2f9802f4d8e56/reports/mods-client-fixtures/venera_next_test.dart)
- **历史与书架** 在绑定旧库后，分别经真实历史和本地收藏接口写入样本第 1 章第 7 页和 `Shelf` 条目。绑定 MOD、替换脚本后按同一漫画 ID 和类型重读成功。测试进程退出后再次只读打开测试 SQLite 文件和设置文件，两个配置均读到 `397513` 类型 `823512256`、`huoyingrenzhetedian` 类型 `29663848`，页码均为 7，`Shelf` 中两条记录均在。两个 key 的来源均指向测试中的 MOD 库，落盘脚本 SHA-256 均等于下表候选值。测试使用新建的历史数据，未覆盖已有用户数据库升级、真实登录状态、云同步或客户端重启后页面渲染。

## 用户可见的切换步骤 · 依据固定客户端源码

**VeneraX** 在源仓库管理中添加并启用 `mods.json`，打开漫画源页检查更新。在旧库与 MOD 都提供同 key 时，已安装源行的 **Update from another library** → 选择 MOD 及版本 → **Switch source library** 确认。该操作会替换脚本并清除该源登录及源内本地数据。历史和本地书架由独立数据库保存。完成后来源行应显示 **From MOD**。首次从 MOD 安装则在 MOD 库目录选条目安装；普通重复安装会拒绝同 key。[来源选择器](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/lib/pages/comic_source_page.dart#L2099)

切换后三索引仅 MOD 提供 key，此时选择按钮要求的“多于一个提供库”条件不成立。成功刷新旧库后 MOD 可成为更新地址，来源标签仍可能显示旧库；同版本不会自动替换。需要显式重绑时，可临时添加对应旧索引的固定快照，刷新至两个启用库均列出该 key，再按上段切换。夹具实测了这种目录重叠和单库条件；临时库的添加与移除、按钮可见性和标签均未在安装版窗口中点击确认。[旧主索引](https://raw.githubusercontent.com/laincat/vensrc/5be681c46cd266f3596b46545dd4d6f989c89951/subscriptions/index.json) · [旧扩展索引](https://raw.githubusercontent.com/laincat/vensrc/5be681c46cd266f3596b46545dd4d6f989c89951/subscriptions/extended.json) · [更新库选择逻辑](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/lib/pages/comic_source_page.dart#L225)

**Venera-Next** 在 **Repositories** 添加 MOD，打开已安装源的 **Source actions → Manage source origin → MOD**，选同 key 条目的 **Use this repository** 并确认 **Link repository**。此时来源已切换，已安装文件和设置保留。需要取回候选字节时再次打开该源的 **Source actions → Update**。`hot_manga` 可用下表 SHA-256 区分是否下载过新文件。`wnacg` 字节相同，需检查来源库或固定 URL。首次安装在 MOD 目录中选择 **Install source**。[来源管理](https://github.com/CyrilPeng/Venera-Next/blob/47f7416cecc2dbbc97c7618f8dd53aa92f587601/lib/features/comic_source/source_repository_page.dart#L490) · [操作菜单](https://github.com/CyrilPeng/Venera-Next/blob/47f7416cecc2dbbc97c7618f8dd53aa92f587601/lib/features/comic_source/comic_source_page.dart#L712)

## 界面及原生组件覆盖

Windows 开始菜单、运行进程及 PATH 查询均未发现目标客户端，随后下载两个官方 Windows ZIP。两客户端的 `App.init` 均使用操作系统应用支持／缓存路径，Next 还会检查旧 Windows 路径。未找到可将安装版完整用户目录指向本工作树的启动参数。**安装版窗口上的四组安装、切换、历史及书架操作均未验证。** Next 上游 `comic_source_page_test.dart` 通过 2 项，其中一项在 Flutter widget tester 渲染并操作真实页面，覆盖更新取消、重试、仓库编辑等夹具情境；未使用本次两个实际源验证界面。另通过 Next 仓库方法套件 43 项、X 源库与本次合并运行 25 项，以及本仓库两源 Node 单测 25 项。

独立组件测试直接加载两个 ZIP 中的 `flutter_qjs_plugin.dll` 与各自打包的 `init.js`，分别以全新上下文加载两源的旧／新字节。八次均通过 key、版本和样本断言。`hot_manga._comic` 返回样本 ID，`wnacg._imageUrl` 返回规范化 URL。这一层仅验证原生 JS 引擎组件。[QuickJS 夹具](mods-client-fixtures/quickjs_probe.py)

## 固定输入

| 源／构建 | 源码 Git 提交 | SHA-256 |
| --- | --- | --- |
| hot_manga 1.0.1 旧主索引 | `1c490abf4721628bc3eb0533995de47ee03f2887` | `519ec86d7ad3215c4f0db55c10fa6724ec6c99a100870907131cd54f7923be16` |
| hot_manga 1.0.1 当前文件及 MOD | `1530824f47d0ba6a2a091eb7240aa7989c4a00e0` | `9100f4e178fb3023ebe8025c6bd4bf411761c505a26a6e0b9b40cc44385f9a73` |
| wnacg 1.4.2 旧扩展及 MOD | `8c827da3230406c2f6b70aacb0e93a628efbf699` | `86df16976e3db28bedb3aed5ef14b8e79b9116dd8e2f7389207d48ed998c8212` |

旧目录基线 `5be681c46cd266f3596b46545dd4d6f989c89951`。`hot_manga` 两次提交之间该文件的改动是四行注释。MOD 目录 SHA-256 为 `cc37dad809c14b2bce4f4d3cef1cea1dd1d89c95269157237dd164b7655db3b7`。其余新旧目录摘要见 [候选快照](../data/mods-first-review.json)。

| 环境 | Dart／CLI 配置提交及 SDK | Windows Release 标签提交 | ZIP SHA-256 | QuickJS DLL SHA-256 |
| --- | --- | --- | --- | --- |
| Kyosee/VeneraX 2.3.6 | `a4e20b9f14061fd333e89ca31c6458571e7a7e00`，Flutter 3.44.3 | `0b06d172699be4ca5d405f4d99379299194603ac` | `d8e8b99847d11ce171f72b1e92ddda5fce5bc809e391078b35bdae65f2c6884a` | `f8590ab13072a6139a55d7066233c68a611a8317231d2ebc0042ad07d31b2f41` |
| CyrilPeng/Venera-Next 1.18.0 | `47f7416cecc2dbbc97c7618f8dd53aa92f587601`，Flutter 3.41.4 | `3602e2605ddda8c776cdfc327bad1dfd641ef95c` | `a343ab2d3c12e0b89a6391b5b7b89841d21514fc105279df06157853c0d8a78d` | `fd98cd089fcaf758279dda8629b2218039f5ce25f13fc07ac8bfbb0b690b48f9` |

ZIP 摘要逐一比对 GitHub Release 返回的 SHA-256。两个 release 标签提交均与巡检用源码提交不同。X 打包的 bootstrap 原始哈希为 `695ae894d90b82a990f427bb4f2be82d0d7cc05f59fa909fc25ea3260c603961`，CRLF 转 LF 后与巡检 pin 一致。Next 打包字节与配置 pin 完全一致。CLI `Gandum2077/venera-patrol-cli@dd6ded39844e56902d3880b1fc1c201a6d1d1fda`，包 1.0.0，Node v26.12.1，`venera-runtime` 0.1.2，`sharp` 0.35.5。CLI lock SHA-256 `7ea394a32e59776dfb39647d0434c106283ae3f275e7329b694f660b771974de`，`client_bridge.mjs` SHA-256 `ec822f73af3def047ae82031ce89deb80930619cf966bfc0b280b2e8c011e5e5`。CLI 运行于 Windows Node worker；各 profile 文件按清单校验。[配置及接口哈希](../monitor/clients.json) · [当时的复测命令](https://github.com/laincat/vensrc/blob/fa3d91d7a54c629377e5a043cce2f9802f4d8e56/reports/mods-client-fixtures/REPLAY.md)
