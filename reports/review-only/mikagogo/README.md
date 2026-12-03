# 米卡插画 · 本地审阅版 1.0.0

**本版**　可由米卡官网图集链接打开作品。预览图缺少图片地址时，如果它自己的外层链接指向已核对格式的原站公开图片，仍能按原顺序显示该页。

**相对原来源**　沿用 handahao666-boop 版的搜索、分类、翻页和图集记录。参考 LX7kM9 版的链接导入与正文图片候选，独立实现严格匹配；分享图和社交卡片封面不会填入正文。

## 同书同章实测

VeneraX 匿名检索「火影」，三个构建均命中相同的 8 项。作品 `8506` 的 `gallery` 均列出相同顺序的 14 个图片 URL。下载首图 116,236 字节，Flutter 解码为 1080 × 1635。详情页上，前两张预览的外层链接与各自图片地址相同。

| 功能 | 当前版 | 同站分支 | 审阅版 |
| --- | --- | --- | --- |
| 官网 `/8506/` 导入 | 无入口 | `8506` | `8506` |
| 未知子路径 `/8506/unknown` | 无入口 | 误识别为 `8506` | 拒绝 |
| 夹具中第一张缺 `src`，第二张完整 | 仅第二张 | 仅第二张 | 两张按原顺序返回，忽略无关主机的链接 |
| 只有 `og:image` 的空正文 | 0 张 | 1 张社交封面 | 0 张 |

缺失图片地址为受控夹具；实站样本的图片地址完整。恢复仅适用于正文 `img` 自身的父链接，限定本样本中的 HTTPS 主机、年月路径和数字 WebP 文件名。未测试其它栏目或其它图片格式。[逐构建结果](evidence.json) · [原生测试与回滚](../mikagogo-toomics-tests/README.md)

## 来源、许可与恢复

| 文件 | SHA-256 |
| --- | --- |
| [基础文件 · handahao666-boop](https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/a59bdea5b75b00f3770c2b831ef830aac05cc67e/mikagogo.js) | `cb3c96f259cf31e7688aa309866e3e7a43489211c84684d3151d444afb6c51ed` |
| [功能对照 · LX7kM9](https://raw.githubusercontent.com/LX7kM9/venera-configs/dbdbb6c9b3b5f626971610da763eb0775aa609c2/mikagogo.js) | `f7f9d5a98833949f086a342a1e35a69c194ae7cf69afec932e4845c4afaa647d` |
| [审阅脚本](mikagogo.js) | `b26ffe254634a3bdfa98cdd3049b439666d2231e87487f68cd2d7d8d7a5c29ea` |

两份输入均有文件级 Apache-2.0 声明，固定仓库根目录均无 NOTICE。脚本保留 Keiyoushi contributors 署名、原 Mihon 扩展固定链接，并标注本次修改。审阅版保留 `mikagogo` 及版本 `1.0.0`，关闭脚本更新地址。在审阅配置中将同名脚本换回上表基础字节并重载；实测原来源与第 1 章第 7 页历史恢复可用。[许可证全文](LICENSE.txt)
