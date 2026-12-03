# VeneraX 账号巡检

[账号清单](../monitor/accounts.json) 是站点、凭据名称、允许构建及认证模式的依据。`account_patrol.py` 按本站白名单在独立容器内执行，源码版本、key 或宿主变化须重新核准。未授权的同站变体也不继承已有凭据。

Actions 只提供当前站点的输入。账号状态、Cookie、Token、原始响应及诊断 trace 不进发布包；签到、评论、收藏写入等动作关闭。缺凭据、交互登录、站点挑战、只读能力受限和执行失败分别记录。匿名阅读仍按 VeneraX 正式巡检独立判断。

`wnacg` 使用本人在客户端完成的浏览器会话；云端不注入本站密码。`hot_manga` 的当前实现没有账号能力。具体站点和构建结果见[账号报告](ACCOUNT_RESULTS.md)及[绅士漫画登录说明](WNACG_LOGIN.md)。
