# 禁漫天堂：直接引用 BB-CHICKEN 的固定原版

**交付 1 条 `jm` 候选，当前不入选主、扩或 MOD。** [候选 JSON](candidates/BB-CHICKEN-jm-1.9.4.json) 供审阅元数据和来源；实际发行仍须匿名阅读通过。已批准的 `rolling-d089cb8b3f4fb454` 三附件没有 `jm`，本次没有增加、替换或发布生产条目。`jmx` 有独立 key 和固定样本。

## 原作者发布说明与源码

2026-12-03 UTC 查询时，`BB-CHICKEN/venera-jm` 的默认 HEAD 和 `v1.9.4` 标签都指向 `5996229a5b7387c66082b19ba5dc5d4e0f3e1aef`。下载该提交中的 `recode-jm.js` 得到 58,443 字节，SHA-256 `fc26300c3e48c82eabb670c1a425d02a3e63c98b3ca8c6366a1b0dae5f6ca584`；上游 v1.9.4 发布附件也声明相同大小和哈希。[固定原脚本](https://raw.githubusercontent.com/BB-CHICKEN/venera-jm/5996229a5b7387c66082b19ba5dc5d4e0f3e1aef/recode-jm.js) · [上游发行](https://github.com/BB-CHICKEN/venera-jm/releases/tag/v1.9.4)

从该提交的 `index.json` 读取 `description`，与 `version.json` 的 `notes` 比较，完整字符串相等。候选保留名称「禁漫天堂」、key `jm`、版本 `1.9.4`、最低应用版本 `1.16.0`、文件名和换行。唯一调整是下载地址固定到同提交的同一文件，以免未来的新脚本配到旧日志。原文 UTF-8 字符串 SHA-256 为 `c873bd1486d985e2b0e99b14447a805257f845c24050b33cc176e35f670bc89c`。[上游索引](https://raw.githubusercontent.com/BB-CHICKEN/venera-jm/5996229a5b7387c66082b19ba5dc5d4e0f3e1aef/index.json) · [上游版本记录](https://raw.githubusercontent.com/BB-CHICKEN/venera-jm/5996229a5b7387c66082b19ba5dc5d4e0f3e1aef/version.json)

```text
v1.9.4 更新内容：
- 修复：签到接口 daily_chk 成功返回数组时被误判为失败，现兼容数组响应并正确提示「签到成功」
- 修复：收藏夹加载捕获到 Login expired 时不再吞错，重新抛出让框架自动重登重试
- 稳定性：登录过期错误由「登录已过期」统一改为「Login expired」，与框架约定的异常标识一致
- 稳定性：post 增加 _allowNonString 参数，允许非字符串响应直接返回，避免有效数据被误判为无效数据
```

## 生成与升级核验

同一作者的 1.9.2、1.9.3、1.9.4 日志分别有 3、10、4 条，按各自原始脚本 SHA-256 关联同提交的两份元数据。旧版若被选中，应显示该旧版自己的全文。对上次正式发布采用的 47089568749 原始输入重新生成并暂存，三份附件仍与线上逐字节一致（25／62／4，`rolling-d089cb8b3f4fb454`）。在临时目录中另用 47063583529 的同一 1.9.4 成功记录作生成器正例，输出的完整条目与本页候选 JSON 逐字段相等。这个混合夹具仅测试成功分支，没有用来发布或认定当前可读。[按固定点保存的作者元数据](../data/jm-author-notes.json)

## 阅读与发布差异

上次生产快照采用的 47089568749 证据中，1.9.4 搜索超时，详情和章节失败（源记录 502），未产生可下载图片。此次同固定字节 VeneraX 匿名复测中，搜索超时、详情 HTTP 500；直接传入 `1485211/ep_1485211` 后得到 214 个图像入口，抽样 95,024 字节并完成变换与解码。完整入口、详情、章节和正文链仍未过。签到、收藏、重登等日志属于上游作者对版本变化的描述，本轮没有执行登录或写操作。[实测报告和逐阶段证据](JM_AUTHOR_LIVE.md)
