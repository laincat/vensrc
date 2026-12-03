# VeneraX 巡检适配范围

当前巡检使用 `monitor/clients.json` 中锁定的 VeneraX。`setup-cli` 下载并校验真实 `assets/init.js`、版本声明、Dart 引擎和源解析器；`client_bridge.mjs` 在 CLI 的 Node 宿主中提供网络、Cookie、数据、HTML 和图片操作。图片采样须完成实际下载与解码。无法实现的宿主消息报告 `runtime_unsupported`。

`minAppVersion` 仍取源文件的原始声明。框架、网络地区、账号会话、Flutter UI 与用户设备可能影响实际结果。客户端提交、适配层、上游 CLI 和依赖锁均随巡检记录；提交与哈希不符时停止。本轮只用 VeneraX 作为巡检、候选晋级与发布依据。

[固定客户端文件](../monitor/clients.json) · [VeneraX 实测](VENERAX_ACCEPTANCE.md) · [归属规则](../docs/订阅与版本规则.md)
