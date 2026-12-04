# 两项 MOD 的版本与来源差异

旧订阅已使用本仓维护版。逐个下载旧订阅和 MOD 的固定源码，与官方固定版本及本地文件比较。两个 MOD 的公开文件均与本地文件逐字节一致。以下阅读结果来自既有记录。[旧订阅快照](https://github.com/laincat/vensrc/tree/5be681c46cd266f3596b46545dd4d6f989c89951/subscriptions) · [官方基线](../data/official-exclusions.json)

| 源 | 官方原版 | 旧订阅 | 本版 |
| --- | --- | --- | --- |
| 热辣漫画 | [1.0.0](https://raw.githubusercontent.com/venera-app/venera-configs/a04e05591f7832f7166d6660546613c114d6738a/hot_manga.js) | [主订阅 1.0.1](https://raw.githubusercontent.com/laincat/vensrc/1c490abf4721628bc3eb0533995de47ee03f2887/sources/hot_manga.js) | [MOD 1.0.2](https://raw.githubusercontent.com/laincat/vensrc/896f1ec3cf292c81aea6b99c330fdd93fe60a675/sources/hot_manga.js) |
| 绅士漫画 | [1.0.6](https://raw.githubusercontent.com/venera-app/venera-configs/a04e05591f7832f7166d6660546613c114d6738a/wnacg.js) | [扩展订阅 1.4.2](https://raw.githubusercontent.com/laincat/vensrc/8c827da3230406c2f6b70aacb0e93a628efbf699/sources/wnacg.js) | [MOD 1.4.3](https://raw.githubusercontent.com/laincat/vensrc/896f1ec3cf292c81aea6b99c330fdd93fe60a675/sources/wnacg.js) |

两项本版均在显示名加入「Vensrc MOD」，保留原 key 并迁入 MOD 订阅。相对旧订阅，执行代码仅改显示名和版本号，热辣另有注释修订。[版本提交](https://github.com/laincat/vensrc/commit/896f1ec3cf292c81aea6b99c330fdd93fe60a675)

## 热辣漫画

官方已有分组章节、作者检索、画质切换和接口域名设置。1.0.1 按同站接口独立实现，首页改为最近更新、人气、最新上架和全彩，分类改为主题和排序。主题标签从跳分类改为搜索，作者按详情中保存的作者标识检索。更新、状态改为简介文字，避免点击报错。画质从 800、1200、1500 三档改为 800、1500 两档。官方的账号、网络收藏和章节遇 HTTP 210 等待重试功能未移入。[官方引入记录](https://github.com/venera-app/venera-configs/commit/2cccbc16e2a50bfe7549102988dbee64e5a4516d) · [当前实现](../sources/hot_manga.js)

## 绅士漫画

官方已有榜单、地址刷新、合集阅读和收藏夹。维护版基于官方阅读解析，将账号密码登录改为 App 内网页登录或 Cookie 导入，按登录域名校验会员权限。网页登录参考 Gandum2077 的私有页识别及同步回调，另兼容「我的书架」标题。独立维护的移动页面解析和地址同步容错可追溯到下列提交。[官方合集与收藏修复](https://github.com/venera-app/venera-configs/commit/e28e134074308c0006408272639a53b9af9ce9da) · [登录参考版本](https://raw.githubusercontent.com/Gandum2077/venera-configs/cbde997745bb9891d2c53ae1c1265f34ba562384/wnacg.js) · [当前实现](../sources/wnacg.js)

- **1.4.1** 修复旧版移动首页为空、分类、搜索和详情解析报错。兼容桌面及移动卡片，过滤广告，优先显示作品标题，适配榜单、连载翻页和缩略图。样本连载两页共 14 章。会员权限和收藏列表分开检查，匿名收藏被拒绝，真实会员收藏及重启后的会话保留待验证。[1.4.1 源码](https://github.com/laincat/vensrc/blob/685494cc7b63c1f0834374558d3516acb3f5c734/sources/wnacg.js) · [移动版回放和失败复现](WNACG_MOBILE.md)
- **1.4.2** 修复两个发布页均同步失败时启动中断。自动同步失败记录原因和时间，保留内置与缓存地址，手动刷新仍会报错，同步成功清除错误记录。固定作品 `397513` 曾返回 131 个图片地址并抽样解码，另一次搜索返回 24 项后详情遇到挑战，未进入章节。地址同步容错不能保证详情可读。[1.4.2 差异](https://github.com/laincat/vensrc/commit/8c827da3230406c2f6b70aacb0e93a628efbf699) · [两轮记录](VENERAX_ACCEPTANCE.md)
- **1.4.3** 已有 VeneraX 记录显示同一作品返回 131 个图片地址，抽样解码 339,994 字节。交互登录、会员收藏等阶段跳过，整源为部分通过。[本版实测](ROUND_47063583529.md)
