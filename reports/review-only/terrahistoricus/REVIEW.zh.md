# 泰拉记事社同站合成审阅

2026-12-03 UTC。候选沿用 `terrahistoricus`。用户可以把官网作品链接直接还原成原书架使用的分区作品键。固定章的分页元数据遇到一次空体 503 时，候选在原地址恢复阅读。此次仅在独立审阅目录提供源码与测试。

## 跨 key 筛查

按 `data/site-build-inventory.jsonl` 的 881 个构建归并实际站点和显示名，分别得到 44 个多 key 站点组、62 个多 key 名称组（小写归一，两类有重叠）。以构建固定点、已记录的章节样本和文件许可复核优先组。同名“快看漫画”还命中 `mkzhan`，说明仅按名称会混入其它站点。

| 实际候选 | 核对结果 |
| --- | --- |
| `kuaikan`、`kuaikanmanhua` | 同属 `kuaikanmanhua.com`。已选 `ad550aa4ecaf` 的既有样本为 `766/744903`。本轮分别运行两个 Apache 构建 `27c142534cee`、`c288897cfeaa` 的真实章节解析器，两者对 `744903` 抛错，对 `ep_744903` 返回数值字符串 `744903`。可对应底层章节，但旧键不能直接重开。已选脚本无文件许可声明，固定仓库树也未见 LICENSE；缺少可复用双方源码及互补收益的证据。此次没有请求快看付费接口。 [已选文件](https://github.com/cattoldme/venera-configs/blob/8b62410bcd576551bf12523968d6373a0f28230d/kuaikan.js) · [Apache 版本](https://github.com/LX7kM9/venera-configs/blob/dbdbb6c9b3b5f626971610da763eb0775aa609c2/kuaikanmanhua.js) |
| `wuxian`、`comicabc` | 同站清单命中 `8comic.com`。既有样本 `15124/ep_1` 在前者已能导入并解码，后者停在章节加载。尚缺后者在同一作品上的独有增益。 |
| `Komiic`、`komiic_cc`、`komiic_multi` 等 | 清单命中 `komiic.cc`。既有 `9145/238269` 样本止于授权，另一仓库的 MIT 条款仅覆盖其自身文件。没有证实同时具备文件许可和同章互补收益的跨 key 对。[逐文件固定点及已有试验](../../INTEGRATION_CANDIDATES.md) |

## 来源、许可与变更

| 输入 | 文件依据及取舍 |
| --- | --- |
| 基线 SHA-256 `0d3210279f763ccd5869fd833adef4b35227d2ebefabe3a8049e642382d972a7` | 文件头标记 Apache-2.0，注明 Keiyoushi 贡献者及转换来源。保留署名、两个分区、目录顺序、分类、搜索和 UTC 更新时间。[基线](https://github.com/handahao666-boop/venera_comic_source/blob/a59bdea5b75b00f3770c2b831ef830aac05cc67e/terrahistoricus.js) |
| 供体 SHA-256 `31c892dc52d96abd51fb374979ad94993baafe10e91896a64f3b53d013e975be` | 同文件 Apache-2.0。采用作品链接导入和分页元数据有限重试，重新收紧两者的适用条件。供体捕获任意错误并最多请求三次，其链接正则可匹配其它 URL 中嵌入的官网字串。候选用完整 HTTPS 主机及路径匹配，并按明确响应状态决定是否重试。源文件头已标注修改，附完整许可证。[供体](https://github.com/LX7kM9/venera-configs/blob/dbdbb6c9b3b5f626971610da763eb0775aa609c2/terrahistoricus.js) · [许可证](LICENSE.txt) |

`terra-historicus`、`talos-ii-historicus` 是稳定分区键。中文显示名“泰拉”“塔卫二”仅用于界面。两份上游均无独立语言选择器。候选沿用 `topic:cid` 与 `ep_<cid>`，对真实两分区列表逐项验证作品链接回到原 ID。章节链接、未知分区、非官网和 CDN 链接不进入作品导入。

仅在分页元数据 GET 收到空体 502、503、504，且无错误、认证、限流或挑战标头时，原样再请求一次。正文图片下载失败时移除了基线的无条件刷新，因为回调没有提供可区分拒绝访问的状态。代价是过期图片或不透明的网络异常需手动重开；有正文的网关错误也直接返回。无账号读写、切换域名或时间戳改写。

## 原生引擎同样本 A/B

Windows 发布包 VeneraX 2.3.6，ZIP SHA-256 `d8e8b99847d11ce171f72b1e92ddda5fce5bc809e391078b35bdae65f2c6884a`。测试校验发布包内 QuickJS DLL 和 `assets/init.js` 的 SHA-256，在两个新上下文中分别执行原脚本和候选。由发布版 `Network.get` 发出请求，Python 实现宿主传输并禁用重定向。真实图片用 Pillow 解码。覆盖源回调和发布版 JS 引擎，原生窗口分发、Flutter 图像组件与用户数据库未在此轮执行。[发布包](https://github.com/Kyosee/VeneraX/releases/tag/v2.3.6) · [对应源码固定点](https://github.com/Kyosee/VeneraX/tree/a4e20b9f14061fd333e89ca31c6458571e7a7e00)

| 检查 | 基线 | 候选 |
| --- | --- | --- |
| 匿名实站搜索“序言组曲”，打开 `terra-historicus:3114` | 《序言组曲：火与路》，章节依次为 `ep_1565`、`ep_6303` | 相同 |
| `ep_1565` 页序 | 41 个连续官网分页地址 | 数量、顺序及完整清单哈希相同 |
| 第 1 页下载及完整解码 | `res01.hycdn.cn`，866632 字节，1200 × 1691 | 主机、尺寸、字节哈希相同 |
| 导入作品详情自己的分享地址 | 无回调 | 返回 `terra-historicus:3114` |
| 确定性夹具：首次分页元数据返回空体 503，随后可返回该页成功响应 | 第一次调用即报错 | 同页调用两次，取得与正常读取相同的图片地址 |

页清单 SHA-256 `c4ad0b1104906f2bef497a0058b2ab3feff5739503e1e6037d588f090c398449`，首图 SHA-256 `17dd02cdafd52f996bdf780f74c97fc4ca2eacf1a0d4dd9bee020b92d3aa349a`。两版各自访问官网；仅故障序列由测试注入。每版抽查一张正文图。未以此估计线上故障发生率。

负例覆盖持续 502/504 的两次上限、401/403/404/429、带 `Retry-After`、认证、挑战标头或 HTML 的 503，后三类都是一次调用即结束。作品链接检查伪子域、用户信息、后缀伪装及外站查询参数。分页键换主机或换章节时零请求；分页返回伪 CDN、带用户信息的 CDN、明文 HTTP、官网自身的图片地址时直接失败。

在 Windows 解压上述固定发布包，使用已安装 Pillow 的 Python 从本目录执行 `python -B native_test.py <发布包目录>`。脚本重新校验基线和引擎，打印两版请求路径、目录、页数及图像摘要。候选 SHA-256 `430e9e1438a1927881bb30a0b7943928de902e54645e571a567ee33d4aa9ec71`。[测试入口](native_test.py) · [断言与故障夹具](native_cases.js)

## 回退

审阅目录可直接移除。若在隔离测试安装中已替换脚本，恢复上表基线固定点的 `terrahistoricus.js` 并验证完整 SHA-256。保留原 key 和来源关联，重新打开 `terra-historicus:3114/ep_1565` 并对照页序及首图。两版都沿用 1.0.1，此候选通过摘要识别。无需迁移账号、作品或章节记录。
