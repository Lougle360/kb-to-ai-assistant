# Modality, Cross-Cutting & Usage Mode Templates (Load On Demand)

> 仅加载 Stage 3 已批准的形态与模块：项目子 Skill、数值流水、高噪音聊天、脚本规范、实体档案、前瞻提醒、持续增量、非文本预处理、多人隐私分区、代码工程接续、用法 3 定时运行、用法 4 看板。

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
