# 两段 MOD 更新日志与 92 项整合审核

上轮三索引 `rolling-fd14972743aa3a95` 已由人工审核通过。此次新增两项 MOD 的累计差异说明，以及 27 个主订阅和 65 个扩展订阅的逐项整合评估。没有发布或切换 Latest。

## 92 项整合结果

92 条普通源逐项核对后，建议 27 条留主、65 条留扩，调组 0、跨 key 合并 0；新增实验未写入三索引。本轮样本 92 条均有入口、详情、章节、图片下载和解码成功。整源状态分别为 24 条通过、15 条部分通过、53 条失败；52 条搜索成功，另 40 条通过发现或分类入口取得阅读资格。单地区单样本不能证实全站及所有线路可用。

| 范围 | 实际处置及理由 |
| --- | --- |
| 拷贝、禁漫 | 保留各自两个主订阅 key。拷贝同书同章对应裸 UUID 和带 `ep_` 的 ID，地区字段与账号书架含义也不同。JM 两个已选构建本轮解码成功但样本不是同一册，历史同册对照受限；JMX 复用授权亦未获证实。 |
| 漫画柜、Komiic、绅士 | 漫画柜在 `20224/233848` 已覆盖搜索、详情、链接导入及解码，保留现有主订阅实现。Komiic 匿名章节遇授权限制，绅士沿用独立 MOD，仅作边界对照，二者都不计入 92 项普通源。 |
| 过期和移动路径 | 86 个固定源文件与查得的默认分支字节相同，5 个原路径已改、1 个移路径且改实现。六个更新另列待审，保留当前可读 pin。`manwaba_imagefix` 须重新验证新路径、图片主机及多页行为。 |
| 可独立验证的收益 | 新增实验 `xkcd` 链接导入，维持原书号和章节。两份固定对照文件均有 Apache-2.0 声明；候选在选中实现上补入严格的整条 URL 匹配，并保留许可及修改说明。修改后 SHA-256 `b87d50d97659082630b25d75724e7a06c2bb0cc9a240aaf84e006a068e49ec06`。VeneraX 匿名 CLI 对 `3314/strip` 实跑 16 阶段全过，链接回读 ID `3314`，正文下载 32,444 字节并解码；系统原生链接唤起未验证。原 BH3 候选沿用同 SHA 已有实测。 |
| 进一步取优 | 另对 6 份同 key、Apache 标记的上游实现验证链接回调及固定字节（含 xkcd，不重复计数）。其余五个 key 为 NamiComi、米卡插画、泰拉记事社、Toomics、杂志迷。单条链接映射成立，章节兼容、预览图误作正文、重试收益或跨域别名仍须分别验证；不据此覆盖用户现有来源。 |

[92 条逐项决策、热度和固定阅读证据](DECISIONS_2EE17A5_KEYS.csv) · [分组、迁移及上游差异](DECISIONS_2EE17A5.md) · [同 key 六组固定字节与回调结果](DECISIONS_2EE17A5_LINK_PINS.csv) · [独立候选的许可、实作与 VeneraX 回归](INTEGRATION_CANDIDATES.md) · [xkcd 代码与测试](review-only/xkcd/)

## 三份暂存附件

固定提交 `a7bac5c1629b1f4af514ab8398683e1fd6a1173b`，新内容标签 `rolling-5058aa81ec24fd0f`。使用真实巡检 `47063583529` 的原始输入重新执行正式生成及 `release_index.stage(check_latest=True)`；逐条比较 94 个条目，仅两条 MOD 的 `description` 变化，源 key、版本、URL、读取到的脚本字节和许可不变。三个下载 URL 均已回读校验。

| 固定下载 | 项数 | SHA-256 |
| --- | ---: | --- |
| [index.json](https://raw.githubusercontent.com/laincat/vensrc/a7bac5c1629b1f4af514ab8398683e1fd6a1173b/subscriptions/index.json) | 27 | `498536ccc85066d959ad50518e66a2ee5b85e20931a2a475c1595dade1b1a0bf` |
| [extended.json](https://raw.githubusercontent.com/laincat/vensrc/a7bac5c1629b1f4af514ab8398683e1fd6a1173b/subscriptions/extended.json) | 65 | `8147606734be28a11b5fbc2dd27cf2bd1f2f68a634d82f77faf7aaa6ebf9b823` |
| [mods.json](https://raw.githubusercontent.com/laincat/vensrc/a7bac5c1629b1f4af514ab8398683e1fd6a1173b/subscriptions/mods.json) | 2 | `fc4a85bbd225097fb35b064cec5f783246302a2a901ad48493ca0747e1036ec6` |

## Windows VeneraX 2.3.6 目录实显

**热辣漫画**

> v1.0.2 本版：显示名改为「热辣漫画 · Vensrc MOD」，原主订阅用户请改用 MOD 订阅。
>
> 相对原来源：对照官方 1.0.0 独立重写阅读流程。作者和标签可搜索，更新与状态移入简介。保留高清、省流两档，无账号与网络收藏。

**紳士漫畫**

> v1.4.3 本版：显示名改为「紳士漫畫 · Vensrc MOD」，原扩展订阅用户请改用 MOD 订阅。
>
> 相对原来源：基于官方 1.0.6 独立维护。1.4.1 修正移动卡片与连载分页，1.4.2 在发布页同步失败时沿用已有地址继续启动。

在一次性 Windows 安装版的 `Source Libraries → Review MOD` 目录中，两张卡片均完整显示两段及末尾句号（窗口 1040 × 744）。换库选择器展示库和可用版本；确认弹窗展示源名、目标库、版本及登录清理提醒。显式换库、回退及重启后均通过文件和关联核对，两条 `Shelf` 及第 1 章第 7 页历史保留。真实会员账号不在本次验证范围。本次元数据变更沿用已核实的阅读证据；热辣固定章节 6 图并解码 352,604 字节，绅士固定作品 `397513` 返回 131 图并解码 339,994 字节。

[上游固定源码与逐版差异](MOD_BASELINE_COMPARISON.md) · [本次 Windows 运行与截图](https://github.com/laincat/vensrc/actions/runs/47071460715) · [本次 Linux CI](https://github.com/laincat/vensrc/actions/runs/47071676151) · [已批准上一轮与阅读实测](ROUND_47063583529.md)
