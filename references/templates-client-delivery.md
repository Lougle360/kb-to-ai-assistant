# External / FDE Client Delivery Templates (Load Only for Client Delivery)

> 面向外部客户（FDE）的多客户适配交付模板：不把单一工具或硬件写死，区分维护源头、运行环境与客户交付入口。

## 22. [Optional: Client Delivery] 多客户适配上线验收与交接卡骨架

Generate only when building an assistant for an external client (e.g., FDE delivery). Never hardcode one tool/hardware across different clients; always keep client profile, runtime, and delivery entry adaptable, and never fabricate prices, timelines, or credentials. For a visual, client-facing interactive presentation and live acceptance checklist, copy the bundled single-file HTML template `assets/fde-delivery-workbench.html`.

### `上线验收单.md`（核心骨架）
```markdown
# {{项目名称}} · AI 助理上线验收单

> 状态：本地草稿（尚未同步客户侧） | 维护源头：{{维护源头}} | 运行环境：{{运行环境}} | 客户交付入口：{{飞书/企微/钉钉/本地看板}}
> 使用人群：{{非技术老板与业务团队 / 业务+IT 协同 / 技术团队}} | 本期可见触达：{{看板 / 定时汇报 / 到期提醒}}

## 现场实测项（通过打 [x]）
- [ ] **A. 资料只读与安全**：原始资料未改未搬；旧配置冲突已处理；活源头近 3 天抽样核对一致；文档与仓库零明文密钥。
- [ ] **B. 首批任务与可见触达**：1–3 项高频任务用真实数据跑通；数值由脚本计算；看板或定时汇报在客户常用工具里现场触达。
- [ ] **C. 写回与冷启动**：现场口头纠偏 1 次并写回主记录；新开空白会话不给路径可找回最新状态。
- [ ] **D. 权限与人机红线**：无人值守仅只读整理与内部汇报；对外发消息/报价/付款/删改均先停下问人；多人场景隐私隔离已验。
- [ ] **E. 交接培训与自检**：已交付匹配技术门槛的操作卡；客户亲手完成派活、看结果、口头纠偏 3 动作；清楚 3 步异常自检法。

## 遗留项与双签
- 遗留与二期项：`【待填】`
- 客户验收确认：`________`　交付确认：`________`　日期：`____-__-__`
```

### `交接培训一页纸操作卡.md`（核心骨架）
```markdown
# {{项目名称}} · AI 助理一页纸操作卡

> 适用对象：{{按客户画像定制，面向非技术客户零命令行}} | 状态：本地草稿（尚未同步客户侧）

## 1. 专属入口
- 派活与查看入口：`【待填：飞书群/企微/看板链接】`
- 每天汇总时间与位置：`【待填】`
- 支持联系人：`【待填】`

## 2. 日常 3 动作
1. **派活**：说清「做什么 + 给谁看 + 交到哪」，无需背口令。
2. **验收**：看来源日期是否可查、状态口径（草稿 vs 已发）是否清楚。
3. **纠偏**：直接指错并说明「只改这一次」还是「以后同类都按此执行」。

## 3. 绝不越界的 4 条红线
不自动对外发送/报价/付款；不修改原始资料；严禁在对话或文档里发密码/Token；缺证据直说「待确认」不编造。

## 4. 异常 3 步自检
1. 查宿主设备供电与网络；2. 查协作平台登录/授权是否过期（仅本人重扫，不发密钥）；3. 查目标群或看板权限，仍异常则带「截图+时间+上次正常时间」联系交付方。
```

---

## 23. [Client Delivery] Mac mini launchd + 飞书内部定时汇报配置

适用于「专属 Mac mini + Codex + 飞书定时汇报」类客户（其他环境按实际替换，不写死）：
1. 复制 ssets/com.fde.ai-assistant.daily.plist.tpl 到客户 Mac mini 的 ~/Library/LaunchAgents/<label>.plist，替换 {{LABEL}}、{{WORKSPACE_DIR}}、{{CODEX_BIN}}、{{PYTHON_BIN}} 与触发时间。
2. 复制 scripts/push_feishu_digest.py 到项目 scripts/，由本人扫码完成 lark-cli --profile <name> 授权后，先执行一次 --dry-run 再实测：
`ash
python scripts/build_dashboard.py --format both
python scripts/push_feishu_digest.py --profile personal --file 看板.md --folder-token <内部文件夹token> --dry-run
`
3. 硬边界：无人值守定时脚本只允许写入已授权的内部汇报文档或草稿目录，严禁自动给外部客户发消息、报价或付款；每次运行在 资料索引/运行记录.md 留痕。

## 24. [Client Delivery] 交互网页版交付工作台

- 仓库内置单文件离线网页模板：ssets/fde-delivery-workbench.html（含 01 售前调研 → 02 交付方案 → 03 现场打勾验收 → 04 老板一页纸操作卡，顶部切换客户档位/入口/部署环境实时联动，支持导出定制 Markdown 与打印 PDF）。
- 面向客户演示或现场验收时，直接复制到项目 产出/ 目录用浏览器打开即可。
