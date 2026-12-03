# 米卡插画与 Toomics · VeneraX 原生回归

2026-12-03 UTC，在 Windows 上运行六个独立 Flutter 测试进程，每次使用全新的临时目录和匿名客户端。测试调用 VeneraX 的 `ComicSourceParser`、`resolveAppLink`、搜索／详情／章节接口、`ImageDownloader.loadComicImageUnwrapped(forDownload: true)` 及 Flutter `instantiateImageCodec`。每次先确认搜索命中固定作品、详情列出固定章节，再请求该章和一张正文图。没有导入现有用户配置或执行账号操作。[米卡插画结果](../mikagogo/evidence.json) · [Toomics 结果](../toomics/evidence.json)

## 环境与复测

使用 Windows Flutter 3.44.3 和 VeneraX 2.3.6 源码提交 `a4e20b9f14061fd333e89ca31c6458571e7a7e00`。固定源码中的 `assets/init.js` SHA-256 为 `bd9066a761b8aa0d7fa156c69917138072166c80667f7505d09fd26464bedc3a`。发布包的同名文件仅换行不同。Windows 发布 ZIP 的 SHA-256 为 `d8e8b99847d11ce171f72b1e92ddda5fce5bc809e391078b35bdae65f2c6884a`，`flutter_qjs_plugin.dll` 为 `f8590ab13072a6139a55d7066233c68a611a8317231d2ebc0042ad07d31b2f41`。网络、HTML 解析、链接分发、JS 执行和图片解码使用客户端代码；测试替换应用数据路径及软件包元数据。[固定客户端](https://github.com/Kyosee/VeneraX/tree/a4e20b9f14061fd333e89ca31c6458571e7a7e00) · [Windows 发布包](https://github.com/Kyosee/VeneraX/releases/tag/v2.3.6)

将 `native_test.dart` 复制为上述客户端临时检出目录的 `test/round_test.dart`。将解压后的发布 DLL 目录加入 `PATH`，在检出目录执行 `flutter pub get --enforce-lockfile`。分别为两个来源的三个构建运行 `flutter test --no-pub -r expanded test/round_test.dart`，传入下列环境变量。实测通过本机已有的 HTTPS 代理联网。

| 环境变量 | 内容 |
| --- | --- |
| `REVIEW_KEY` | `mikagogo` 或 `toomics` |
| `REVIEW_BUILD` | `base`、`donor` 或 `candidate` |
| `REVIEW_BASE` | 对应 README 所列固定基础文件的本地绝对路径 |
| `REVIEW_SCRIPT` | 本次构建的本地绝对路径，测试校验输入 SHA-256 |
| `REVIEW_RESULT` | 此次结果的独立 JSON 输出路径 |

## 历史与回滚

每个测试先安装基础文件，写入对应作品的本地测试历史（第 1 章第 7 页），替换为待测文件并调用 `ComicSourceManager.reload()`。阅读后在原位置恢复基础文件，再次重载并核对文件摘要、原版链接能力和 `HistoryManager` 返回的章节与页码。审阅时可使用一次性配置，并在关闭客户端后保留完整的测试配置副本；回滚只需换回基础脚本，无需清空来源数据或历史库。

每站仅测试一个作品、一个公开章节和首张正文图。其它图片只比较有序清单。历史验证覆盖同进程重载，未测试关窗重开、书架迁移、操作系统唤起、客户端界面渲染或整章离线下载。两份候选的中文两段日志在各自 README 中，不需要修改订阅索引。[米卡插画](../mikagogo/README.md) · [Toomics](../toomics/README.md)
