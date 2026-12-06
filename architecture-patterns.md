# AI Assistant Architecture Patterns (v5)

Reference for **Stage 3**. First analyze each directory's actual content and triage/classify messy folders (never map folders 1:1 to assistants mechanically), then choose **Topology I (Single Project Assistant)** or **Topology II (1 Supervisor + N Specialist Sub-Assistants)** before composing archetypes and cross-cutting modules.

## 0. Topology Selection & Directory Triage (Before Picking Archetypes)

Real projects rarely have clean, uniform folders. Before designing assistants, classify every directory/file cluster into one of four destinations (custom-planned per project, never hardcoded):

| Destination | When to choose | What it becomes |
| --- | --- | --- |
| **Dedicated Specialist Sub-Assistant** | Distinct domain with unique modality, scripts, or risk boundary (e.g., finance ledgers vs product specs vs marketing copy) and recurring tasks | `助理/<专职名>/AGENTS.md` + dedicated scripts/standards |
| **Merge into One Sub-Assistant** | Physically split folders that serve the same business function (e.g., product docs + customer FAQ) | Mapped together inside one specialist's routing table |
| **Shared Read-Only Knowledge Base** | Cross-cutting reference material everyone reads (company intro, general policies, brand glossary) | Referenced in `资料索引/知识库地图.md`, no dedicated assistant |
| **Triage / Classify First, or Archive/Skip** | Mixed/messy folder with unrelated file types or outdated dumps | Default: logical classification map in `资料索引/目录分类与归属策划表.md` (non-destructive); optional physical reorganization only after explicit user approval of a move plan |

**Topology Rule:**
- **Topology I — Single Project Assistant**: Use when the knowledge base serves 1 cohesive domain (compose 1 primary archetype + at most 2 add-on archetypes). Keep it lightweight.
- **Topology II — 1 Supervisor + N Specialist Sub-Assistants (2–5 specialists)**: Use whenever the project spans multiple heterogeneous domains (different modalities, styles, or privacy red lines). **NEVER force the user to pick only one domain out of several** — instead, let the root `AGENTS.md` act as the **Super Coordinator (超级总控)** that dispatches single-domain requests to one specialist and chains multi-domain requests via verified conclusion cards in `共享总线/`.

---

## 1. Six Data Modalities

| Modality | Typical sources | Mandatory mechanism |
| --- | --- | --- |
| **知识文档型** | Notes, SOPs, tutorials, reading highlights, weekly reports, lesson plans, internal policies | Routing index + confirmed/unverified separation + revision-diff standard loop |
| **数值流水型** | Alipay/bank statements, trade logs, orders, quotes, invoices, inventory, loan schedules | Local script computes; model interprets and maintains `分类与计算口径.md` |
| **高噪音时序流型** | WeChat/Feishu chats, meeting transcripts, email threads, AI chat exports, diaries | Slice by person/group/date, pre-filter by script, authority and latest-wins rules |
| **高严谨证据与红线型** | Medical records, insurance policies, contracts, tax and legal files | Exact citations, refusal without evidence, no professional diagnosis, local-only privacy |
| **实体档案型** | Clients, candidates, contacts, suppliers, vehicles, pets, appliances, documents, collections, novel characters | One object per card + type index + relationship and last-interaction fields |
| **代码工程型** | Git repositories, PRDs next to code, issue exports | Respect existing repo conventions, append rather than overwrite, decision log |

## 2. Four Cross-Cutting Needs

| Need | Trigger | Module |
| --- | --- | --- |
| **非文本预处理** | Screenshots, scans, PDFs, Office files, recordings | M1: OCR / transcription into `转写/` + `预处理记录.md` |
| **前瞻提醒** | Expiry, renewal, follow-up, repayment, application deadlines | M2: `提醒台账.md` + `check_reminders.py` + session-start check |
| **持续增量** | New exports arrive weekly/monthly | M3: `增量导入流程.md` + `导入记录.md` |
| **多人共用** | Family or team shares one assistant | M4: `共享/` + `私人/<成员>/` + `共享与隐私分区.md` |

---

## 3. Eleven Archetypes

### Pattern A: Local Knowledge-Driven Assistant (本地知识驱动型)
- **Best for**: Consulting, training delivery, research, internal policy Q&A, onboarding, career archive, reading vault.
- **Mechanism**: Lean `AGENTS.md` router + `全局/` + `资料索引/知识库地图.md` + `事项/` + `规范/`.

### Pattern B: Content Creation & Diff-Learning Engine (内容创作与改稿闭环型)
- **Best for**: Official accounts, Xiaohongshu, X, video scripts, podcasts, speeches, books.
- **Mechanism**: Asset index + style standards + diff loop comparing `AI初稿` and `人工定稿` to extract rules into `规范/工作标准/写作标准.md`.
- **Boundary**: Automate to draft only; publishing stays manual.

### Pattern C: Task-Card & Version-Continuity Hub (任务卡与版本接续型)
- **Best for**: Multi-day batch deliverables, recurring events, proposals, grant applications, tenders, wedding or moving projects.
- **Mechanism**: One task per folder (`README.md` + `动态.md` + `输入/` + `产出/`) with an explicit `已确认版`.

### Pattern D: Information Radar & Digest (信息降噪与需求雷达型)
- **Best for**: Saved articles/videos, GitHub repos, industry groups, rankings, voice memos, research paper feeds.
- **Mechanism**: `Inbox → Signal Filter → Structured Pool` with user-defined signals. Run manually before scheduling.

### Pattern E: Supervisor + Specialist Sub-Assistants Orchestration (超级总控 + 多专职子助理联动型)
- **Best for**: Multi-department or multi-domain knowledge bases (e.g., finance + product + marketing; sales + delivery + ops) where different folders have conflicting modalities, tones, or privacy boundaries.
- **Mechanism**:
  - Root `AGENTS.md` acts as the **Supervisor (超级总控)**: triages user requests, routes single-domain tasks to 1 specialist, orchestrates multi-step cross-domain tasks in order, performs final consistency/red-line checks, and reports back.
  - Each specialist lives in `助理/<专职名>/` with its own lean `AGENTS.md`, narrow read-only source scope, dedicated scripts (e.g., finance Python calculator), and domain standards (e.g., marketing tone) — loaded strictly on demand so contexts never pollute each other.
  - Cross-assistant handoff happens ONLY through verified, desensitized **Conclusion Cards** in `共享总线/` (e.g., finance writes a bottom-line margin card without exposing raw ledger rows to marketing).
- **Boundary**: Never map folders 1:1 blindly; merge related folders, treat general references as shared read-only, triage messy folders before assigning, and cap active specialists at 2–5 in v1.

### Pattern F: Ledger & Quantitative Review (数值流水与台账分析型)
- **Best for**: Alipay/WeChat Pay bills, trade statements, store orders and refunds, quotes, small-business invoices and reimbursements, loans and mortgages.
- **Mechanism**: `scripts/analyze_data.py` parses tables and computes exact totals; the model reads only aggregates and unclassified rows, asks the user, and records rules in `规范/分类与计算口径.md`.
- **Boundary**: Zero model mental math; raw rows stay local.

### Pattern G: Communication Chief-of-Staff (会议聊天与人脉参谋型)
- **Best for**: Company Feishu (meetings + chats), WeChat private/client/group logs, email archives, team 1-on-1 notes.
- **Mechanism**: Entity/group index + `scripts/filter_logs.py` pre-filter + `规范/权威口径与冲突裁决.md`; outputs briefing cards, commitment trackers, blocker lists, each linked to file and date.

### Pattern H: High-Stakes Evidence Advisor (高严谨证据与红线顾问型)
- **Best for**: Medical checkups and medication history, elderly care records, insurance lookup and claim prep, contract review, tax documents.
- **Mechanism**: Evidence-first retrieval with file/date/clause citations; explicit "资料中未找到依据"; outputs are checklists and questions for doctors, insurers, lawyers, or accountants.

### Pattern I: Entity Archive & Relationship Manager (实体档案与关系型)
- **Best for**: Client CRM, recruiting pipeline, supplier directory, personal contacts, vehicles, pets, home appliances and warranties, documents and certificates, collections, novel character and world bibles.
- **Mechanism**:
  - `档案/<类型>/<对象>.md`: one card per object with fixed fields, status, relationships, last interaction, and source links.
  - `档案/<类型>/索引.md`: one row per object for fast lookup and filtering (status, owner, next action, key date).
  - Every interaction or change appends a dated line to the card's history and updates the index row.
- **Boundary**: Fields not confirmed by sources stay empty or go to `全局/待确认.md`; never invent contact details or attributes.

### Pattern J: Deadline & Renewal Keeper (计划提醒与到期管家型)
- **Best for**: Passport/ID expiry, warranties, subscriptions and insurance renewals, vehicle inspection, follow-up visits, loan repayments, visa and application milestones, exam dates, birthdays.
- **Mechanism**:
  - `规范/提醒台账.md`: one row per due item with `事项 | 到期日 | 提前天数 | 周期 | 状态 | 来源`.
  - Copy `scripts/check_reminders.py` into the project; `AGENTS.md` runs it at session start and surfaces overdue and upcoming items before anything else.
  - Optional scheduled run (client automation feature, Windows Task Scheduler, or cron) writing `今日提醒.md`.
- **Boundary**: The assistant reminds and prepares material lists; it never renews, pays, or books on its own.

### Pattern K: Development Project Continuity (代码工程接续型)
- **Best for**: Indie developers, product managers with repos, maintainers handing work across sessions or tools.
- **Mechanism**: Append an assistant section to the repo's existing `AGENTS.md`; keep `docs/决策记录.md` (why each design choice was made), a progress file for unfinished work, and credential rules that point to locations instead of storing secrets.
- **Boundary**: Never rewrite existing conventions, never commit secrets, never push or deploy without confirmation.

---

## 4. Hybrid Scenario Table

| Scenario | Primary | Add-ons | Modules |
| --- | --- | --- | --- |
| 支付宝几年收支与转账 | F | H | M3 (monthly exports) |
| 公司飞书知识库（会议 + 聊天 + 文档） | G | A, C | M3, M4 |
| 微信私聊 / 客户聊天 | G | I (client cards) | M3 |
| 微信行业群 | D | G | M3 |
| 体检报告 / 全家保单 | H | J | M1 (scanned reports), M4 (family) |
| 父母养老照护 | H | J, I | M1, M4 |
| 证件、家电保修、车辆、宠物 | I | J | M1 (photos of certificates) |
| 订阅与会员续费 | J | F | M3 |
| 装修报价 + 合同 + 施工群 | F | H, G | M1 |
| 电商订单 + 退换货 + 差评 | F | D | M3 |
| 小老板发票报销与财税 | F | H | M1 (invoice photos), M3 |
| 股票交割单 + 复盘笔记 | F | B | M3 |
| 招聘：简历 + 面试记录 | I | G | M1 (PDF resumes), M4 (hiring team) |
| 客服：FAQ + 工单 | A | D | M3 |
| 销售 / 房产 / 保险客户跟进 | I | G, J | M3 |
| 老师：成绩 + 评语 + 家长沟通 | I (student cards) | G | M3 |
| 科研：论文 + 实验记录 | A | D | M1 (PDF papers) |
| 写小说 / 写书 | B | I (characters & settings) | — |
| 会议录音 / 播客 / 长辈口述回忆录 | B | G | M1 (transcription) |
| 求职 / 留学 / 签证申请 | C | J, I | M1 |
| 年度目标 + 日记 + 习惯打卡 | A | J | M3 (red line: no psychological diagnosis) |
| 成人备考 / 语言学习 | A | J | M1 (textbook scans) |
| 独立开发项目 | K | A | — |
| 多年 ChatGPT / Claude 对话 | G | A | — |

---

## 5. Anti-Patterns to Reject

1. **Model mental math on ledgers**: Always route sums, ratios, and rankings through a script.
2. **Dumping raw chat logs into context**: Slice and pre-filter first.
3. **Treating all speakers as equal truth**: Separate brainstorming from confirmed decisions.
4. **Reasoning from file names**: Unconverted screenshots and scans are unknown content, not empty content.
5. **Passive-only assistant for dated data**: If the archive holds expiry or follow-up dates, a reminder ledger is mandatory.
6. **One-shot import of living data**: Recurring exports need an import routine and an import log.
7. **Free-text entity notes**: Clients, contacts, and assets scattered across notes instead of one card each with an index.
8. **Mixing household or team members' private data**: Shared assistants need explicit partitions.
9. **Overwriting a repo's conventions**: Append to existing `AGENTS.md`; never replace it.
10. **Premature directory and skill explosion**: Cap initial sub-skills at 1–3 and create only folders with real content.
11. **Silent assumption lock-in**: Unverified traits, categories, or commitments belong in `全局/待确认.md`.
12. **Unchecked external actions**: No auto-publish, auto-reply, payment, renewal, booking, push, or professional advice without explicit human confirmation.
13. **Rule bloat & silent conflicts**: Never ignore existing `.cursor`/`.claude`/`.codex`/Obsidian configs during audit, and never append new permanent rules without checking for conflicts against `AGENTS.md` and existing sub-skills first.
14. **One-size-fits-all client delivery**: Never hardcode one client's tool stack or hardware (e.g., Feishu + Mac mini, or IDE-only) as universal across external clients; always separate maintenance source, runtime environment, and client-facing delivery entry, and match language, visible touchpoints, and handover training to each client's actual profile.
15. **Single-choice trap or mechanical 1:1 folder-to-agent mapping**: When a knowledge base contains multiple distinct domains (e.g., finance + product + marketing), never force the user to choose only one domain; conversely, never blindly create one assistant per folder without first analyzing, triaging messy folders, merging related areas, and leaving general references as shared read-only material.

---

## 6. Multi-Tool Sync (Cursor + Claude Code + Codex)

- **Single source of truth**: All rules live in `AGENTS.md` at the project root.
- **Claude Code**: `CLAUDE.md` points to `AGENTS.md` (or a symlink on single-device setups).
- **Cursor**: Optional `.cursor/rules/assistant-core.mdc` with `alwaysApply: true` delegating to `AGENTS.md`.
- **Project skills**: `.agents/skills/` (mirror or link to `.cursor/skills/` or `.claude/skills/` when requested).

---

## 7. Four Usage Modes (四种用法分层)

The 28 field cases split into four technical schools. They are **layers on one workspace folder, not alternatives**: every mode reads and writes the same `AGENTS.md`, `事项/`, `规范/`, and `资料索引/`. Mode 1 is always built; add a higher mode only when the user hits its trigger.

| 用法 | 怎么用 | 何时加 | 生成什么 | 案例 |
| --- | --- | --- | --- | --- |
| 1 对话做事（底座） | 在 Codex / Claude Code / Cursor 打开文件夹，直接说任务；做完写回动态 | 永远启用 | 核心入口 + `使用指南.md` | 松月、千酱、娃哥、Blake |
| 2 换工具接力 | 同一文件夹换工具打开，靠 `动态.md` 交接；可分"规划验收 / 执行"角色 | 额度常用完，或想让不同模型分工 | `CLAUDE.md` 指针、可选 `.cursor/rules/`、`AGENTS.md` 中的交接规则 | 闻鉴、西里、大 G |
| 3 定时与聊天入口 | 系统定时任务无人值守跑 `codex exec` / `claude -p`；或用 WorkBuddy、飞书机器人、Hermes 从手机派活 | 每天都要手动让它做同一件事 | `规范/定时运行.md` + `资料索引/运行记录.md` + 具体定时命令 | 根源、HeC、张怀涛、忬忆 |
| 4 看板工作台 | 打开脚本生成的 `看板.md` 看全局，在看板上做选择题；重度场景用多维表格或自建工作台 | 文件多到看着累，或数据要看汇总 | 复制 `scripts/build_dashboard.py`（依赖 `check_reminders.py`） | 南墙、伊万、易仁永澄 |

Guardrails:
- **Files are the only shared memory.** Never rely on chat history for handoff between sessions, tools, or scheduled runs.
- **Unattended runs are read-and-organize only.** Mode 3 may read, summarize, and write files inside the workspace; publish, reply, pay, push, or delete always wait for the user.
- **Every scheduled run leaves a trace.** One row per run in `资料索引/运行记录.md` (time, task, result, output file, error).
- **Views never own data.** Dashboards are regenerated from source files and are never edited by hand; heavy custom workbenches come only after weeks of real use.
- **Recommend the path, do not pre-build it.** In the proposal, list modes 3–4 as a roadmap with their triggers unless the user already asked for them. *(Exception for external non-technical client delivery: include at least one visible daily touchpoint—dashboard or scheduled digest—in v1 so the client immediately sees value in their daily tool, while keeping the maintenance source and client-facing entry cleanly separated.)*
