# Toomics 玩漫（繁中）· 本地审阅版 1.0.0

**本版**　可从繁中官网作品链接或章节链接打开所属作品，再从原目录选择免费章节。

**相对原来源**　沿用 handahao666-boop 版的繁中搜索、免费目录、章节编号和阅读记录。参考 LX7kM9 版的作品链接入口，独立识别官网实际给出的章节路径，并校验完整主机与路径。

## 同书同章实测

三个构建在 VeneraX 中匿名搜索「甩掉渣男老公」，均只命中《甩掉渣男老公的我當上皇帝》`8272`。三份免费目录同为 3 章。官网标示免费的第一话 `ep_233367_1` 返回 214 个图片地址，顺序、主机和路径一致，完整 URL 摘要随请求变化。三次首图下载均为 85,211 字节，同一 SHA-256，Flutter 解码为 720 × 500。[逐构建结果](evidence.json)

| 官网输入 | 当前版 | 同站分支 | 审阅版 |
| --- | --- | --- | --- |
| `/tc/webtoon/episode/toon/8272` | 无入口 | `8272` | `8272` |
| 公开目录第一话 `/tc/webtoon/detail/code/233367/ep/1/toon/8272` | 无入口 | 未识别 | `8272`，可打开详情 |
| 作品路径后加 `/unknown` | 无入口 | 误识别为 `8272` | 拒绝 |

候选仅接受 `https://global.toomics.com` 的上述两种繁中路径。编号仅用于打开作品；读取章节仍从免费目录取键。历史清单以「火影」检索失败，本次使用已知书名片段验证查找同书，并未修改搜索算法。没有测试付费、分级确认、账号或手机系统链接唤起。[原生测试与回滚](../mikagogo-toomics-tests/README.md)

## 来源、许可与恢复

| 文件 | SHA-256 |
| --- | --- |
| [基础文件 · handahao666-boop](https://raw.githubusercontent.com/handahao666-boop/venera_comic_source/a59bdea5b75b00f3770c2b831ef830aac05cc67e/toomics.js) | `3151796678a25b83f3f1e52222f89b2c1d28af85c52f093e9750db013270c5ee` |
| [功能对照 · LX7kM9](https://raw.githubusercontent.com/LX7kM9/venera-configs/dbdbb6c9b3b5f626971610da763eb0775aa609c2/toomics.js) | `717c23554644f65a2986b298931779b8cdad21715fd9bd74f7e6f80d36ef2082` |
| [审阅脚本](toomics.js) | `6bc5b769be711b9007807dfdf6fa1a84b41e3641bfac1f06b74abc30707ac591` |

两份输入均有文件级 Apache-2.0 声明，固定仓库根目录均无 NOTICE。脚本保留 Keiyoushi contributors 署名、原 Mihon 扩展固定链接，并标注本次修改。保留 `toomics`、版本 `1.0.0` 和现有章节编号，关闭审阅版的更新地址。在审阅配置中用上表基础字节替换同名脚本后重载；第 1 章第 7 页的同书历史在回滚后核对通过。[许可证全文](LICENSE.txt)
