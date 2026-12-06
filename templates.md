# Project-Level AI Assistant Templates (v4)

Adapt these templates during **Stage 4 (Generate)**. Replace every `{{placeholder}}` with real, audit-verified facts and user-confirmed choices. Generate **only** the modality templates that match the approved design.

---

## 1. Root `AGENTS.md` (Single Source of Truth, Keep <= 150 Lines)

```markdown
# {{项目名称}} · AI 助理运行规范

> 本文件是本项目的总控入口（Cursor / Claude Code / Codex 共用）。每次新会话先按本文件路由按需读取，禁止全量硬扫原始知识库。

## 1. 角色与工作目标
- **服务对象与背景**：按需阅读 `全局/关于我.md`
- **核心职责**：{{1-3项已确认的高频真实任务}}
- **总入口地图**：`README.md`

## 2. 信息管道（按需路由表）
| 当任务涉及... | 优先读取 / 执行 | 备注 |
| --- | --- | --- |
| 我的身份、沟通风格、偏好 | `全局/关于我.md` | 仅含已确认事实 |
| 尚未核实的推测项 | `全局/待确认.md` | 使用前向用户核实 |
| 查找原始知识库位置 | `资料索引/知识库地图.md` | 先查地图再按需读取 |
| 某件事项的当前状态 | `事项/<事项名>/README.md` | 先读 README，再按需查 `动态.md` |
| 写作/分析/交付复用标准 | `规范/工作标准/` | 按任务类型加载 |
| 上下文写回与记录维护 | `规范/上下文使用规则.md` | 阶段收尾或收到纠正时执行 |
{{若为数值流水型，保留下行：}}
| 账单/流水/订单数值汇总与统计 | 运行 `scripts/analyze_data.py` + 读 `规范/分类与计算口径.md` | **严禁肉眼心算大表** |
{{若为高噪音时序流型，保留下行：}}
| 微信/飞书聊天或会议检索 | 运行 `scripts/filter_logs.py` + 读 `规范/权威口径与冲突裁决.md` | 先切片过滤再读正文 |
{{若为实体档案型，保留下行：}}
| 某个客户/联系人/物品/证件的情况 | `档案/<类型>/索引.md` → 对应卡片 | 先查索引再打开卡片 |
{{若启用前瞻提醒，保留下行：}}
| 到期、续费、复诊、还款等提醒 | 运行 `scripts/check_reminders.py` + `规范/提醒台账.md` | 新会话开场先检查 |
{{若启用持续增量，保留下行：}}
| 导入新一批数据 | `规范/增量导入流程.md` + `资料索引/导入记录.md` | 只处理未导入的文件 |
{{若启用非文本预处理，保留下行：}}
| 图片、扫描件、录音的内容 | `转写/` + `资料索引/预处理记录.md` | 引用时同时注明原件路径 |
{{若启用用法 3 定时运行，保留下行：}}
| 定时任务做什么、上次跑得怎样 | `规范/定时运行.md` + `资料索引/运行记录.md` | 无人值守时只整理不对外 |
{{若启用用法 4 看板，保留下行：}}
| 看全局：待办、提醒、待确认 | 先运行 `python scripts/build_dashboard.py`，再读 `看板.md` | 看板是生成物，不手改 |

## 3. 硬性边界（红线）
1. **不编造事实与数据**：缺材料直接列待补清单并询问，绝不猜造数字、条款或承诺。
2. **保护原始知识库**：对 `资料索引/知识库地图.md` 中标注为只读的原库，只读不改、不搬移。
3. **人机卡点**：{{如：对外发布/发送/报价/下单/医疗与法务最终决策必须由本人确认}}。
4. **先核对再续做**：跨会话续做前，先简报“读了哪份记录、当前停在哪一步、准备做什么”。
5. **单对话单事项与多记录先问人**：一个对话只推进一件事，中途聊到不相关事项先提醒另开对话；检索到多份相似主记录或版本时，先列出路径与日期请本人选定，不擅自猜。
{{按需附加条件红线：}}
6. **数值准确红线（流水/台账型适用）**：所有汇总、同比、占比、排行必须由本地脚本计算得出，禁止模型心算。
7. **证据出处与隐私红线（高严谨/敏感型适用）**：每条关键结论必须附原始文件路径与日期/条款；敏感原始明细仅本地处理，禁止整表外传。
8. **转写可信度红线（启用非文本预处理时适用）**：来自转写的金额、日期、姓名、剂量必须标注“来自转写”，低置信内容先请本人对照原件核实。
9. **共享隐私红线（多人共用时适用）**：只在当前使用人有权限的分区内读写；`私人/<成员>/` 的内容不得出现在其他成员的回答或共享文件中。

## 开场检查（启用前瞻提醒时保留）
每次新会话开始，先运行 `python scripts/check_reminders.py`；有逾期或即将到期事项时，先简要汇报，再处理用户的请求。

## 4. 沉淀与自演化触发器
- **收到纠正或新决定时**：先改当前结果，再按 `规范/上下文使用规则.md` 写回对应事项 `README.md` 与 `动态.md`。
- **出现可复用偏好/分类口径时**：先查是否与 `AGENTS.md`、已有规范或子 Skill 冲突，列改动单经用户确认后再写入 `规范/工作标准/` 或 `规范/分类与计算口径.md`。
- **阶段收尾时**：简短报告本次更新了哪些文件、留下了什么下一步。
- **交接只靠文件**：换会话、换工具或定时运行时不依赖聊天记忆；做完一段必须写回 `事项/<事项名>/动态.md`。

## 5. 项目专属技能与脚本
{{列出已创建的 1-3 个子 Skill 及本地脚本，标注触发条件与命令}}
```

---

## 2. Root `CLAUDE.md` (Thin Pointer for Claude Code)

```markdown
# CLAUDE.md

请先完整阅读本目录根路径下的 `AGENTS.md`，并严格遵守其中的信息管道路由、脚本调用约定、硬性边界与上下文写回规则。
```

---

## 3. Optional `.cursor/rules/assistant-core.mdc` (For Cursor)

```markdown
---
description: Load project AI assistant core routing and boundaries from AGENTS.md
alwaysApply: true
---

Always follow `AGENTS.md` at the workspace root for context routing, deterministic script usage, source-of-truth boundaries, and write-back updates. Never bulk-read large raw knowledge bases or mentally sum large tables.
```

---

## 4. Root `README.md` (Human & AI Entry Map)

```markdown
# {{项目名称}} · AI 助理工作区

> 搭建日期：{{YYYY-MM-DD}} | 数据形态：{{知识文档 / 数值流水 / 时序聊天 / 高严谨证据}} | 适用工具：Cursor / Claude Code / Codex

## 这个工作区负责什么
{{简明说明核心服务的业务/生活场景与 1-3 项主打任务}}

## 目录导航
- `AGENTS.md` / `CLAUDE.md`：AI 助理总控规范与路由入口
- `全局/`：跨事项背景（`关于我.md`）与待核实项（`待确认.md`）
- `资料索引/`：原始知识库路径地图（只读引用，不破坏原库）
- `事项/`：正在推进的具体工作（含 `README.md`、`动态.md`、`产出/`）
- `规范/`：上下文写回规则、工作标准（及按需配置的计算口径/权威裁决规范）
- `scripts/`：（可选）本地计算、日志预过滤与提醒检查脚本
- `档案/`：（可选）客户、联系人、物品、证件等对象卡片与索引
- `转写/`：（可选）图片、扫描件、录音转成的文字，原件仍在原库
- `共享/`、`私人/<成员>/`：（多人共用时）共享资料与个人私密资料分区

## 当前活跃事项
| 事项 | 状态 | 入口 | 下一步 |
| --- | --- | --- | --- |
| {{事项1}} | 进行中 | [README.md](事项/{{事项1}}/README.md) | {{下一步动作}} |

## 新会话起手话术
1. `继续处理「{{事项1}}」，先汇报当前进度和下一步。`
2. `{{结合本场景的 1 个高频查询/分析话术}}`
3. `把我刚才的修改或新口径沉淀进对应规范文件。`
```

---

## 5. `全局/关于我.md` & `全局/待确认.md`

### `全局/关于我.md`
```markdown
# 关于我（已确认背景）

> 仅记录经本人明确确认、跨事项长期有效的事实与偏好。未经确认的推测请放 `全局/待确认.md`。

## 身份与场景定位
- {{已确认的身份、项目目标或生活背景}}

## 沟通与输出偏好
- {{如：先结论后依据、数字精确、关键判断附原文出处}}

## 隐私与决策底线
- {{时间/预算/隐私隔离/对外发布红线}}
```

### `全局/待确认.md`
```markdown
# 待确认事项与背景推测

> 以下内容由 AI 体检知识库时初步识别，尚未经本人拍板。核实后移入 `全局/关于我.md` 或删除。

- [ ] {{推测项 1}}（来源：`{{路径}}`）
- [ ] {{推测项 2}}（来源：`{{路径}}`）
```

---

## 6. `资料索引/知识库地图.md`

```markdown
# 原始知识库地图（信息管道）

> 原始知识库路径：`{{source_kb_path}}`
> 访问策略：**只读索引**（未经明确授权，不修改、不移动原库文件）

## 核心权威区（优先查阅）
| 主题 / 对象 | 位置 | 数据形态 | 读取方式 |
| --- | --- | --- | --- |
| {{主题1}} | `{{路径}}` | 文档 / 流水表 / 聊天记录 | 直接按需读取 / 先跑脚本 |

## 参考与历史区（按需抽查）
| 主题 / 对象 | 位置 | 读取限制 |
| --- | --- | --- |
| {{主题2}} | `{{路径}}` | 仅按关键词或日期范围检索，禁止整目录通读 |

## 噪音 / 跳过区（默认忽略）
- `{{路径或目录名}}`：{{跳过原因}}

{{若接入微信、飞书、MCP、录音等动态来源，保留本节：}}
## 动态信息通道（活源头只记地址不搬全量）
> 原始聊天、会议与录音留在源头；只把定下来的结论、纠正过的规矩和可复用经验写进长期记录。严禁记录密码、Token、Cookie 或授权回调链接。

| 来源名称 | 源头位置 | 读取方式（MCP/CLI/手动） | 更新频率 | 长期沉淀 vs 用到现读 | 最近抽样核对（时间与样本） |
| --- | --- | --- | --- | --- | --- |
| {{来源1}} | {{账号/空间的可辨认名称}} | {{MCP / CLI / 手动导出}} | {{实时 / 每日 / 按需现读}} | {{长期记结论，原始记录按需读}} | {{YYYY-MM-DD：核对近 3 天某条真实样本一致}} |

- **接完必抽检**：每新增一个动态通道，先拉取 1 条近 3 天内的真实样本交由本人核对，确认读得对再正式启用。
```

---

## 7. `规范/上下文使用规则.md`

```markdown
# 上下文使用与写回规则

## 1. 什么变化必须写回
- 目标、范围、交付形式或关键约束发生变化
- 产生新的确认版成果物（标注确切文件名与路径）
- 用户纠偏指出旧理解错误、旧方案作废或新增分类/统计口径

## 2. 写回位置分工
- **最新状态与下一步** → 更新到 `事项/<事项名>/README.md`（覆盖旧状态，让旧方案退出“当前情况”）
- **变更过程与原因** → 追加到 `事项/<事项名>/动态.md`（日期、变更点、依据来源）
- **跨事项复用标准** → 经用户确认后写入 `规范/工作标准/<标准名>.md`
- **分类与统计口径（流水型）** → 经用户确认后写入 `规范/分类与计算口径.md`
- **个人长期背景修正** → 更新 `全局/关于我.md`

## 3. 写回前检查
1. 区分“只针对这一次”与“以后同类都适用”。
2. 新决定推翻旧决定时，务必把旧记录标为“已作废”或移出当前状态区。
3. **入库前先查冲突**：新增或修改长期规矩、子 Skill 前，先检查是否与 `AGENTS.md`、已有规范或子 Skill 互相打架；有冲突或大改动先列「改动单（拟新增 / 修改 / 作废）」交本人拍板再落盘。
4. **控制总规矩厚度**：只把所有任务都必须守的底线留进 `AGENTS.md`，单类任务的细则拆入对应子 Skill 或 `规范/工作标准/` 按需加载，避免规则越写越笨。
```

---

## 8. `事项/<任务名>/README.md` & `动态.md`

### `事项/<任务名>/README.md`
```markdown
# {{任务名}}

- **当前状态**：进行中
- **最终目标**：{{要交付给谁、解决什么问题}}
- **当前采用方案**：{{一句话说明当前有效方向}}

## 相关资料入口
- {{原知识库资料路径与用途}}

## 产出物清单
| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `产出/...` | 草稿 / 已确认版 | {{说明}} |

## 下一步
1. {{具体下一步动作}}
```

### `事项/<任务名>/动态.md`
```markdown
# {{任务名}} · 动态记录

## {{YYYY-MM-DD}}
- **事件/决定**：初始化事项骨架
- **依据**：{{来自知识库体检与对齐确认}}
- **影响**：明确目标、资料入口与边界规则
```

---

## 9. Project Sub-Skill Template (`.agents/skills/<skill-name>/SKILL.md`)

Only create for repeatable high-frequency tasks (max 1–3 initially):

```markdown
---
name: {{skill-name}}
description: >-
  {{Third-person description of WHAT this project skill does and WHEN to trigger it.}}
---

# {{技能中文名}}

## 适用场景
{{触发条件与对应业务/生活环节}}

## 执行前必读
1. `全局/关于我.md`
2. 对应规范文件（`规范/工作标准/`、`规范/分类与计算口径.md` 或 `规范/权威口径与冲突裁决.md`）
3. `资料索引/知识库地图.md`

## 执行步骤
1. **核对范围**：明确本次时间范围、对象或目标；缺关键信息先提问。
2. **确定性取数（如适用）**：先运行对应 `scripts/` 脚本获取精确汇总或过滤后的片段，禁止全库硬读或肉眼心算。
3. **生成与溯源**：产出结构化结果，关键事实注明原始文件路径与日期。
4. **交付与留档**：保存到 `事项/<任务名>/产出/`，标注人工核对项。

## 人工卡点与复盘
- {{明确哪些动作绝不自动执行}}
- 若用户纠正了表达、判断或分类，提炼 1–3 条候选规则，经确认后写入对应规范文件。
```

---

## 10. [Modality: 数值流水型] `规范/分类与计算口径.md`

Generate when the knowledge base contains Alipay/bank ledgers, trade logs, orders, or quotations:

```markdown
# 分类与计算口径（已确认）

> 本文件由人与 AI 共同维护。`scripts/analyze_data.py` 与 AI 分析必须严格遵循以下口径；遇到未覆盖的模糊商户或转账对象，先列入“待归类清单”交由本人确认后再补充。

## 1. 数据清洗与去重红线
- **退款/撤单抵消**：{{如：同笔交易发生退款时，净额扣减，不重复计入收支}}
- **内部倒腾排除**：{{如：本人银行卡/余额宝/零钱通互转标记为“内部划转”，不计入真实消费或收入}}
- **币种与单位**：统一换算为 `{{CNY}}`，保留两位小数

## 2. 自定义归类映射（持续生长）
| 匹配关键词 / 交易对手 | 归属一级分类 | 归属二级分类 | 备注 |
| --- | --- | --- | --- |
| {{如：物业/房东姓名}} | 固定刚性支出 | 住房与物业 | 按月固定发生 |

## 3. 未识别项处理规则
- 无法确定用途的个人转账或通用商户名，禁止擅自归类，输出“Top N 大额待归类清单”供人工一句话确认。
```

---

## 11. [Modality: 高噪音时序流型] `规范/权威口径与冲突裁决.md`

Generate when the knowledge base contains WeChat chats, Feishu meeting/group logs, or long email threads:

```markdown
# 权威口径与冲突裁决规范

## 1. 角色与信息源权重
- **最终拍板人**：{{列出关键决策人/老板/项目负责人姓名或角色}}
- **仅作背景讨论**：{{他人闲聊、头脑风暴或未获确认的提议，不自动写入“已定方案”}}
- **信息源优先级**：{{如：最新带签字/确认的会议纪要 > 拍板人在群内的最新明确指令 > 早期草稿文档}}

## 2. 时间线覆盖原则（防旧结论复活）
- 同一事项出现前后矛盾时，**默认以最新日期且经拍板人确认的表述为准**，同时在输出中注明：“旧方案（YYYY-MM-DD）已被新决定（YYYY-MM-DD）替代”。
- 对只说“回头看/再议”但无明确结论的话题，标记为 `待决策`，绝不写成已敲定。

## 3. 降噪信号白名单与黑名单
- **必须提取的信号**：{{如：明确承诺与截止时间、阻塞风险、报价/预算变更、客户核心异议、需要本人拍板的事项}}
- **默认忽略的噪音**：{{如：寒暄、表情包、纯转发无评论的链接、已完结的临时接龙}}

## 4. 强制溯源格式
- 每条关键结论末尾必须附：`[来源: 文件名 | 日期 | 发言人]`。
```

---

## 12. [Modality: 脚本辅助规范] Project Helper Scripts Design Guide

When Stage 4 requires deterministic scripts inside the target project's `scripts/` folder:

- **`scripts/analyze_data.py`（数值流水型必配）**：
  - Pure Python 3 standard library (`csv`, `re`, `pathlib`, `json`, `collections`, `datetime`), zero third-party dependency unless user's environment explicitly has `openpyxl`/`pandas`.
  - Parses Markdown pipe tables (`| col1 | col2 |`) or `.csv` files under the read-only KB path.
  - Supports CLI flags like `--start YYYY-MM-DD --end YYYY-MM-DD --group-by month|category|counterparty --unclassified` and outputs clean Markdown/JSON summary tables.
  - Reads user-maintained category rules (e.g., JSON/Markdown table from `规范/分类与计算口径.md`) so classification improves automatically without editing code.
- **`scripts/filter_logs.py`（高噪音时序流型按需配）**：
  - Pure Python 3 standard library.
  - Filters large chat/meeting Markdown archives by `--contact`, `--group`, `--start`, `--end`, `--keyword`, or `--speaker`, returning compact matched snippets with file path + line number + timestamp so the AI never reads raw multi-megabyte logs.
- **`scripts/check_reminders.py`（前瞻提醒必配）**：
  - Do not rewrite it. Copy the bundled `scripts/check_reminders.py` from this skill into the target project's `scripts/` and run it once against the generated ledger.

---

## 13. [Modality: 实体档案型] `档案/<类型>/<对象>.md` & `档案/<类型>/索引.md`

### Card (one per object)
```markdown
# {{对象名称}}

- **类型**：{{客户 / 候选人 / 联系人 / 车辆 / 宠物 / 家电 / 证件 / 藏品 / 角色}}
- **状态**：{{如：跟进中 / 已成交 / 面试中 / 在保 / 已过期}}
- **关键日期**：{{如：下次跟进 2026-01-10 / 保修到期 2027-03-01}}（需要提醒的同步登记到 `规范/提醒台账.md`）
- **来源**：`{{原始资料路径}}`

## 固定字段
| 字段 | 内容 | 依据 |
| --- | --- | --- |
| {{按 Stage 2 确认的字段}} | {{值，未知则留空}} | `{{来源路径}}` |

## 关系
- {{如：由 张三 介绍 / 购买过 产品A / 与 角色B 是师徒}}

## 互动与变化记录
- {{YYYY-MM-DD}}：{{发生了什么、谁说的、下一步}}（来源：`{{路径}}`）
```

### Index (one row per object)
```markdown
# {{类型}}索引

| 名称 | 状态 | 关键日期 | 下一步 | 卡片 |
| --- | --- | --- | --- | --- |
| {{对象名称}} | {{状态}} | {{日期}} | {{下一步}} | [卡片]({{对象名称}}.md) |
```

Rule: every update to a card also updates its index row in the same turn.

---

## 14. [Need: 前瞻提醒] `规范/提醒台账.md`

The column names must match what `scripts/check_reminders.py` reads.

```markdown
# 提醒台账

> 办完一项把状态改为“已完成”；周期性事项办完后把到期日改成下一次的日期。

| 事项 | 到期日 | 提前天数 | 周期 | 状态 | 来源 |
| --- | --- | --- | --- | --- | --- |
| {{护照到期，需提前办理换发}} | {{2027-05-20}} | {{90}} | 无 | 待办 | `{{原件路径}}` |
| {{车险续保}} | {{2026-03-01}} | {{30}} | 每年 | 待办 | `{{保单路径}}` |
```

Usage:
```bash
python scripts/check_reminders.py                      # 默认读取 规范/提醒台账.md，提前 30 天
python scripts/check_reminders.py --write 今日提醒.md   # 同时写入提醒文件
```

Delivery options (configure only what the user chose):
1. **新会话开场检查**（默认，三端通用）：写进 `AGENTS.md` 的开场检查段落。
2. **每日提醒文件**：用客户端自带的定时任务 / 自动化功能，或系统定时任务（Windows 任务计划程序、macOS/Linux cron）每天运行带 `--write` 的命令。
3. 不要在未确认的情况下替用户续费、付款、预约或发消息。

---

## 15. [Need: 持续增量] `规范/增量导入流程.md` & `资料索引/导入记录.md`

### `规范/增量导入流程.md`
```markdown
# 增量导入流程

- **新数据来源**：{{如：每月从支付宝导出账单 / 每周导出微信聊天}}
- **放置位置**：`{{原库中的收件目录}}`
- **频率**：{{每月 / 每周 / 不定期}}

## 每次导入步骤
1. 对照 `资料索引/导入记录.md`，只处理尚未登记的新文件。
2. 需要时先转写（见 `资料索引/预处理记录.md`）。
3. 去重：{{如：按 交易单号 / 消息时间+发言人+内容 去重}}。
4. 更新受影响的内容：{{如：重跑 scripts/analyze_data.py、更新 档案/ 卡片、追加 事项 动态、补充 提醒台账}}。
5. 新出现的未归类项或疑问，列给本人确认后再写入规范。
6. 在 `资料索引/导入记录.md` 追加一行。
```

### `资料索引/导入记录.md`
```markdown
# 导入记录

| 导入日期 | 文件 | 覆盖时间段 | 新增条目 | 处理结果 |
| --- | --- | --- | ---: | --- |
| {{YYYY-MM-DD}} | `{{文件路径}}` | {{2026-01-01 ~ 2026-01-31}} | {{数量}} | {{已更新汇总 / 有 3 项待归类}} |
```

---

## 16. [Need: 非文本预处理] `转写/` & `资料索引/预处理记录.md`

- `转写/` mirrors the source path: `原库/体检/2025.jpg` → `转写/体检/2025.md`. Never write into the source knowledge base.
- Each converted file starts with a header:

```markdown
> 原件：`{{原始文件路径}}` | 方式：{{模型识图 / 本地 OCR / 语音转写 / 格式转换}} | 日期：{{YYYY-MM-DD}} | 待核对：{{低置信的金额、日期、姓名，或“无”}}
```

### `资料索引/预处理记录.md`
```markdown
# 预处理记录

| 原件 | 转写文件 | 方式 | 状态 | 待核对项 |
| --- | --- | --- | --- | --- |
| `{{原件路径}}` | `转写/{{路径}}.md` | {{方式}} | 已转写 / 已人工核对 | {{如：第 2 页金额模糊}} |
```

Method choice: small batches use the model's own image reading; large batches prefer a local OCR or transcription tool or an installed transcription skill. Ask before installing anything.

---

## 17. [Need: 多人共用] `规范/共享与隐私分区.md`

```markdown
# 共享与隐私分区

## 使用人
| 成员 | 可读 | 可写 |
| --- | --- | --- |
| {{我}} | 全部 | 全部 |
| {{家人 / 同事 A}} | `共享/`、`私人/{{A}}/` | `共享/`、`私人/{{A}}/` |

## 规则
1. 开始工作前先确认当前使用人是谁；不确定就先问。
2. `私人/<成员>/` 的内容只回答给该成员本人，不写进 `共享/`，不出现在其他人的汇总里。
3. 共享汇总（如家庭账单总览、团队周报）只使用 `共享/` 中的资料或本人同意公开的部分。
4. 涉及他人隐私的新资料，先确认归属分区再保存。
```

---

## 18. [Modality: 代码工程型] Section to Append to an Existing `AGENTS.md`

Append this section to the repo's existing `AGENTS.md` instead of creating a new one. Keep the repo's own build, test, and style rules untouched.

```markdown
## AI 助理接续规则

- **进度接续**：开始前先读 `docs/进度.md`，说明上次停在哪里、准备做什么；结束前更新它。
- **决策记录**：重要设计选择、放弃的方案及原因，追加到 `docs/决策记录.md`（日期 + 决定 + 原因 + 影响范围）。
- **凭证**：只记录凭证存放位置和使用规则，不把密钥写进仓库。
- **红线**：未经确认不推送、不部署、不改数据库结构、不删除分支。
```

---

## 19. [Usage: 用法 1–2] Root `使用指南.md` (Always Generate)

Explains daily use and the upgrade roadmap from [architecture-patterns.md](architecture-patterns.md) section 7. Fill in only the modes and prompts that fit this assistant.

```markdown
# 使用指南

## 每天怎么用（用法 1：对话做事）
1. 在 {{Codex / Claude Code / Cursor}} 里打开本文件夹，新开一个对话。
2. 直接说任务，不用交代背景和路径。它会先读 `AGENTS.md`，再按路由找资料和事项记录。
3. 检查它交出的实际文件，不满意就直接指出。
4. 收尾说一句"把今天的进展写回去"。

| 时机 | 可以这样说 |
| --- | --- |
| 开工 | `今天有什么要处理的？` |
| 做事 | `{{本助理最高频的任务话术}}` |
| 纠错 | `这条不对，以 {{日期/来源}} 为准，以后同类也这样处理。` |
| 收工 | `把今天的进展和决定写回对应事项。` |

注意：一件事开一个对话；它不记得上一次聊天，只认文件里的记录；临时发给它的资料要让它存进文件夹。

## 换工具接着做（用法 2：换工具接力）
- 换工具打开同一个文件夹，说：`读一下「{{事项}}」的动态，接着做。`
- 每个工具做完都必须写回 `动态.md`，交接只靠文件。
- {{可选分工：一个模型负责规划和验收，另一个负责执行。}}

## 以后可以加的两层
| 用法 | 什么时候加 | 怎么加 |
| --- | --- | --- |
| 3 定时与聊天入口 | 每天都要手动让它做同一件事 | 按 `规范/定时运行.md` 配置定时任务，或接 WorkBuddy / 飞书机器人 |
| 4 看板 | 文件多到看着累 | 运行 `python scripts/build_dashboard.py` 生成 `看板.md` |

对外动作（发布、回复、付款、推送、删除）无论哪种用法，都要你本人确认。
```

---

## 20. [Usage: 用法 3] `规范/定时运行.md` & `资料索引/运行记录.md`

Generate only when the user chose scheduled runs. Prefer the client's built-in automation or scheduled-task feature when the user already uses one; otherwise use the OS scheduler below.

### `规范/定时运行.md`
```markdown
# 定时运行

| 任务名 | 频率 | 做什么 | 输出 | 禁止 |
| --- | --- | --- | --- | --- |
| {{每日雷达}} | {{每天 08:00}} | {{读取 收件箱/ 新资料，按 规范/权威口径与冲突裁决.md 出日报}} | `{{日报/YYYY-MM-DD.md}}` | 发布、回复、付款、删除 |

## 每次运行的规则
1. 只读资料、整理、写工作区内的文件；任何对外动作只写成"待你确认"清单。
2. 结束时在 `资料索引/运行记录.md` 追加一行；失败也要记录错误。
3. 没有新资料时只记录"无新内容"，不要编造。
```

### `资料索引/运行记录.md`
```markdown
# 运行记录

| 时间 | 任务 | 结果 | 输出 | 错误 |
| --- | --- | --- | --- | --- |
| {{YYYY-MM-DD HH:MM}} | {{每日雷达}} | 成功 / 失败 / 无新内容 | `{{日报/...}}` | {{无}} |
```

### Run script `scripts/run_daily.ps1` (Windows)
```powershell
Set-Location (Split-Path $PSScriptRoot -Parent)
codex exec --full-auto "按 规范/定时运行.md 执行「{{每日雷达}}」，结束时在 资料索引/运行记录.md 追加一行"
python scripts/build_dashboard.py
```

Register it (run once in PowerShell; replace the workspace path):
```powershell
schtasks /Create /TN "AI助理-{{每日雷达}}" /SC DAILY /ST 08:00 /TR "powershell -NoProfile -ExecutionPolicy Bypass -File \"{{工作区路径}}\scripts\run_daily.ps1\""
schtasks /Run /TN "AI助理-{{每日雷达}}"      # 立即试跑一次
schtasks /Delete /TN "AI助理-{{每日雷达}}" /F  # 不再需要时删除
```

macOS / Linux (`crontab -e`):
```bash
0 8 * * * cd "{{工作区路径}}" && codex exec --full-auto "按 规范/定时运行.md 执行「{{每日雷达}}」" >> 资料索引/cron.log 2>&1
```

Notes:
- Claude Code equivalent: `claude -p "<同一句任务>" --permission-mode acceptEdits`.
- CLI flags change between versions; confirm with `codex exec --help` or `claude --help` before registering, then trigger one manual run and check `资料索引/运行记录.md`.
- Unattended runs consume quota; keep the task small and the schedule no more frequent than needed.

---

## 21. [Usage: 用法 4] `看板.md` via `scripts/build_dashboard.py`

Copy `scripts/build_dashboard.py` and `scripts/check_reminders.py` together into the project's `scripts/`. The dashboard summarizes reminders, tasks (状态, 最近更新, 下一步), open items in `全局/待确认.md`, and the last scheduled run.

```bash
python scripts/build_dashboard.py                 # 在工作区根目录生成 看板.md
python scripts/build_dashboard.py --today 2026-12-05 --days 14
```

Rules:
- `看板.md` is generated output: never edit it by hand, and add a routing row in `AGENTS.md` saying "要看全局时先重新生成看板".
- It relies on the templates above: `**当前状态**：` in each `事项/<任务名>/README.md`, a `## 下一步` numbered list, and `## YYYY-MM-DD` headings in `动态.md`.
- Heavier views (飞书多维表格, a custom web workbench) are a later upgrade after weeks of real use; they must read from the same files rather than keep a second copy of the data.

---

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
