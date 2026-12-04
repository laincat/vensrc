# 跨 key 合并对已安装用户的影响

首批 MOD 换库保留 `hot_manga`、`wnacg` 的原 key。已有两端实测用相同 key 重新绑定来源、替换文件，并从历史和书架数据库重读成功。把多个不同 key 收敛为一个 key 会改变查找条件，须单独验证。本文核对固定版客户端的源码和已有实验，未迁移用户设备数据。

| 影响 | VeneraX 2.3.6 | Venera-Next 1.18.0 |
| --- | --- | --- |
| 阅读历史、本地书架 | `ComicType.fromKey` 经 `SourcePlatformResolver` 查该 key 先前登记的整数类型，否则取规范 key 的 `hashCode`。一般插件的规范 key 就是传入的 key。实验按漫画 ID 与类型查历史和书架。 | `ComicType.fromKey` 对远程源直接取 `key.hashCode`。生产历史、本地收藏按漫画 ID 和类型查询。 |
| 仓库关联与订阅更新 | 提供库和更新选择按源 key 匹配。新 key 作为另一个源安装；移除旧索引条目会中断旧 key 通过该索引获得后续版本。显式换库会清理源内登录及数据。 | 已安装源可显式关联含同 key 的仓库，再显式更新脚本。新 key 的仓库条目无法用同 key 关联流程接管旧安装。 |
| 设置、账号、多账号 | 保存旧源数据直至用户选择如何迁移。源内设置、会话和网络收藏取决于构建及其账号实现；不依据相同作品或主机复制认证状态。 | 关联仓库可以保留同 key 的设置；跨 key 安装或切换认证目的地需由用户重新配置或登录。各插件自定义字段及账号列表不假定相容。 |

固定源码见 [X 的 ComicType](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/lib/foundation/comic_type.dart)、[X 的平台映射](https://github.com/Kyosee/VeneraX/blob/a4e20b9f14061fd333e89ca31c6458571e7a7e00/lib/foundation/source_platform.dart)、[Next 的 ComicType](https://github.com/CyrilPeng/Venera-Next/blob/47f7416cecc2dbbc97c7618f8dd53aa92f587601/lib/foundation/comic_type.dart)。生产方法、仓库设置重读、同版替换实测与窗口验证边界见[双端回归](MODS_CLIENT_REGRESSION.md)。

## 逐组处置

- **拷贝漫画**：`copy_manga_multi_accounts`、`copy_web_routes`、`source_05_1be182` 各有独立标识。在同一本漫画上匹配 slug 或章节 UUID 仍不足以迁移已保存的源类型。现有用户可能依赖多账号选择、网络收藏或某个访问路径；页面标题与作品一致不能授权复制账号信息。候选脚本若复用其中一个 key，也只能沿用该 key 的订阅更新链路。
- **禁漫天堂**：`jm`、`jmx` 即使能读取相同作品，客户端仍分别保存来源。须为每个被替代的 key 核对历史中的作品与章节标识、页序、收藏以及账号作用域，不能把匿名阅读成功算作登录成功。
- **绅士漫画**：保留本仓 `wnacg` 单一维护实现及原 key。其它名字或 CDN 相似的站点不能继承其浏览器会话、会员收藏或订阅资格。

以后若决定逐步替换旧 key，可先让新实现以独立审阅项与旧安装并存。选取真实的旧 key 历史、书架与章节记录的脱敏夹具，逐条映射漫画 ID、章节 ID、页码和来源类型；在两个客户端分别验证冲突、重试和回退。取不到唯一映射的条目保留原记录和旧源入口。按源和账户各自授权登录，测试数据只使用合成会话或用户在本机显式授权的流程。当前审核分支保留全部 98 个既有 key。
