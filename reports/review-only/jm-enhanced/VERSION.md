# 禁漫天堂 · Vensrc MOD · `jm`

## BB-CHICKEN 上游 v1.9.4

v1.9.4 更新内容：

- 修复：签到接口 daily_chk 成功返回数组时被误判为失败，现兼容数组响应并正确提示「签到成功」
- 修复：收藏夹加载捕获到 Login expired 时不再吞错，重新抛出让框架自动重登重试
- 稳定性：登录过期错误由「登录已过期」统一改为「Login expired」，与框架约定的异常标识一致
- 稳定性：post 增加 _allowNonString 参数，允许非字符串响应直接返回，避免有效数据被误判为无效数据

原始文件 `recode-jm.js`，SHA-256 `fc26300c3e48c82eabb670c1a425d02a3e63c98b3ca8c6366a1b0dae5f6ca584`。[固定版本](https://github.com/BB-CHICKEN/venera-jm/tree/5996229a5b7387c66082b19ba5dc5d4e0f3e1aef) · [Apache License 2.0 原文](LICENSE)

上游署名及声明摘自[固定 README](https://github.com/BB-CHICKEN/venera-jm/blob/5996229a5b7387c66082b19ba5dc5d4e0f3e1aef/README.md)。

> 本项目基于 [venera-app/venera-configs/jm.js](https://github.com/venera-app/venera-configs/blob/main/jm.js)（原始版本 v1.4.0）重构而来，感谢原作者的贡献。
>
> 本插件仅供个人学习与研究使用，所有漫画内容版权归原作者所有。
>
> - 本插件不对任何第三方网站、内容的版权纠纷承担责任
> - 使用本插件所产生的一切法律责任由使用者自行承担
> - 请在法律允许的范围内使用，请勿用于商业用途

## 本地审阅候选 v1.9.5

本版：支持导入作品链接，详情读取只使用 `/album/` 路径中的作品编号。

相对原来源：保留 BB-CHICKEN 1.9.4 的章节 ID 和阅读设置，独立修正了域名及查询参数中的数字混入作品编号的问题。JMX 仅用于行为对照，本版没有合并其实现。

- 新增作品链接识别。打开 `18comic.vip` 或 `www.18comic.vip` 的 `/album/数字` 链接时，使用路径中的作品编号，并保留前导零。
- 详情页粘贴同一链接时，域名、查询参数和片段中的数字不再混入作品编号。

基于上述 BB 固定文件独立修改。最低客户端版本 `1.16.0`。候选更新地址为空，仅供本地审阅。候选文件 58,980 字节，SHA-256 `2d897209696f94443ed8a53d86641ac3a81a97248c1ee90e701802b8deb840c3`。[候选脚本](recode-jm.js) · [离线比较](../../JM_PUBLIC_COMPARISON.md)
