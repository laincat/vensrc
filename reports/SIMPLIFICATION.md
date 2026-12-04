# VeneraX 单端精简与正常入口

对照提交 `27ebf3d2dfd818562d686aa3f90d1b05b56d5846`。本轮保留固定订阅 URL、锁格式、账号白名单及观察期回退。每轮正式匿名巡检从 244 个构建各执行两套配置，收敛为 244 个 VeneraX 执行。候选和账号也只启动 VeneraX；部署前须获取与新目录同轮的新证据。

| 文件或用途 | 精简前 | 审核分支 | 变更理由 |
| --- | ---: | ---: | --- |
| `monitor/clients.json` 活动配置 | 2 | 1 | 只下载 VeneraX 的固定接口文件；不启动、比较或等待第二端。 |
| 每轮正式匿名客户端执行数（按 244 构建） | 488 | 244 | 同样本只需一个有效客户端身份。 |
| `scripts/cloud_audit.py` | 2354 行 | 2310 行 | 去掉第二端试跑与报表对照，晋级只检查一个 VeneraX 记录。旧双端队列重新试跑，旧观察计数不能触发删除旧构建。 |
| `scripts/client_bridge.mjs` | 260 行 | 251 行 | 移除另一客户端的实例生命周期检查与专用注册分支，保留 VeneraX 对账号、HTML、网络与图片回调的实际语义。 |
| 安装及运维说明 | 6 文件／322 行 | 5 文件／73 行 | 范围为 README、两份订阅与巡检说明、ACCOUNT_TESTING、CLIENT_COMPATIBILITY、OWN_SOURCES。删除重复且版本过期的 OWN_SOURCES；重点来源由真实目录及生成报告维护。 |
| `reports/mods-client-fixtures/` | 5 文件／576 行 | 4 文件／451 行 | 删除退出客户端的 Dart 执行夹具，历史报告保留固定提交链接；本轮回放入口仅准备 VeneraX。 |
| `.github/workflows/` | 5 文件／472 行 | 5 文件／491 行 | 保留 CI、巡检、访问、Release 与 Dependabot 入口；只读审核附件包含新增的全量清单、更新核实和实测。 |
| `scripts/` 全部生产、测试与审核脚本 | 31 文件／7424 行 | 33 文件／7741 行 | 新增逐站归属、历史与待审来源对照两份离线复算工具。另有回归断言用于拦截旧队列证据；总行数包括这些新增交付。 |

文件数按 Git 跟踪路径，行数按文件字节 `splitlines()`；不同用途的行有交叉，不相加。审阅证据、独立候选及许可证另存，排除在生产程序删减量之外。

## 调用链及保留项

- CI 调用 Python 用例与 `cloud_audit.py self-test`，然后在 Linux runner 执行真正的 `setup-cli`，包括镜像构建、隔离器及 VeneraX 桥接测试。`patrol-worker.c`、Dockerfile 与补丁属于正常调用链。
- `patrol.yml` 的 `promote → patrol/account_patrol → publish` 复核入库、执行、报告和锁。`access.yml` 消费同轮记录，`release.yml` 再验证 SHA、账户和访问结果。发布前的只读模式生成可下载审核包；线上首版仍要求人工确认内容标签。
- 客户端按原固定 URL 读取三个索引，安装、同版替换和显式换库行为见 [VeneraX 验收](VENERAX_ACCEPTANCE.md)。已有基线报告与锁均保留原时间、原始身份和哈希。
- `lizimh_api.py` 是 [Walter 审阅](WALTER_REVIEW.md) 提供给维护者的独立命令，有离线测试，不属于无调用的私有函数。`prepare_client.py` 的桥接安装、`maxPage` 补丁、账号授权与已登记的外部源仓库也各有实际消费者。名字含 `venera-next` 的上游源仓库与启动该客户端是两回事。
- 活动生成器负责后续单端报告。历史 JSON 不重写；同 SHA 成功与本次受限结果均可追溯。首次三索引候选冻结在原提交，当前验收优先查本轮真实输入和结果。
