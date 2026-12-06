---
name: kb-to-ai-assistant
description: >-
  Audits a user's knowledge base or Markdown archive (notes, SOPs, WeChat/Feishu
  chats and meetings, Alipay or bank ledgers, medical/insurance/contract records,
  client or asset profiles, screenshots, scans, recordings, or code repositories),
  runs targeted interviews, proposes an architecture, and generates a
  project-level AI assistant workspace (AGENTS.md, CLAUDE.md, routing index,
  write-back memory, entity cards, reminder ledger, incremental import routine,
  local Python helper scripts, project skills, a usage guide, optional scheduled
  runs, and a generated dashboard). Use when the user provides a
  knowledge base or document folder and wants it researched, an AI assistant plan
  proposed, and a project-level AI assistant built (当用户提供任意形态的知识库并要求研究、出 AI 助理方案、沟通后生成项目级 AI 助理时使用).
---

# Knowledge Base to Project-Level AI Assistant

Turn any knowledge base into a maintainable **project-level AI assistant** compatible with Cursor, Claude Code, and Codex.

## Core Principles

1. **Audit before reading**: Run `scripts/audit_kb.py` first, then sample high-signal files only. Never bulk-read a knowledge base.
2. **Non-destructive by default**: Treat the source knowledge base as read-only. Reference paths instead of copying or moving originals. If the target already has `AGENTS.md`, `README.md`, or `CLAUDE.md`, merge into them instead of overwriting.
3. **Convert non-text before reasoning**: Screenshots, scans, PDFs, Office files, and recordings must be converted to text (OCR, transcription, format conversion) into a separate `转写/` folder before analysis. Never infer content from file names.
4. **Code for math and filtering, model for meaning**: Ledgers, orders, and large chat logs go through local deterministic Python scripts. Never let the model mentally sum rows or scan megabytes of raw logs.
5. **Confirmed facts vs assumptions**: Confirmed cross-task facts go in `全局/关于我.md`; unverified inferences go in `全局/待确认.md`. Never fabricate numbers, goals, or commitments.
6. **Authority, evidence, and privacy**: Multi-person logs need decision authority and latest-wins rules. High-stakes archives need exact citations, refusal when evidence is missing, and local-only privacy. Shared assistants need per-person privacy partitions.
7. **Proactive, not only reactive**: When data contains due dates (证件、保修、续费、复诊、还款、签证节点), surface them through a reminder ledger and `check_reminders.py` instead of waiting to be asked.
8. **Built for ongoing data**: When new exports keep arriving, generate an incremental import routine. Never design a one-shot import for living data.
9. **Hard gate and MVP discipline**: No target workspace files before user approval. Start with 1–3 real high-frequency tasks, keep `AGENTS.md` <= 150 lines, and embed write-back and standard-extraction loops.
10. **Cross-tool portability**: `AGENTS.md` is the single source of truth; `CLAUDE.md` and optional `.cursor/rules/` delegate to it.
11. **Usage modes are layers on one folder**: Always build mode 1 (对话做事) and mode 2 (换工具接力). Add mode 3 (定时与聊天入口) or mode 4 (看板) only when the user asks or hits its trigger; otherwise list them as a roadmap. Files are the only shared memory across sessions, tools, and scheduled runs.
12. **Triage first, orchestrate instead of forcing single-choice**: Real projects have varied, sometimes messy folders. Never force the user to pick only one domain out of several (e.g., finance vs product vs marketing), and never mechanically create one assistant per folder. First classify every folder's destination (dedicated specialist / merge / shared read-only / triage-first or skip), then propose either a lightweight single assistant or a **1 Supervisor + N Specialist Sub-Assistants** linked architecture tailored to the actual knowledge base.

## 5-Stage Workflow

```text
Task Progress:
- [ ] Stage 1: Audit & classification (read-only)
- [ ] Stage 2: Targeted alignment interview
- [ ] Stage 3: Architecture proposal & approval [HARD GATE]
- [ ] Stage 4: Generate the project-level assistant
- [ ] Stage 5: Cold-start verification
```

---

### Stage 1: Audit & Classification (Read-Only)

1. Run the bundled auditor:

```bash
# 本地知识库 / 文件夹
python scripts/audit_kb.py "<kb_path>" --format markdown

# 飞书云端知识库（客户资料主要在飞书 Wiki 时：先列空间请本人选，再单空间只读扫描）
python scripts/audit_feishu_wiki.py --profile <profile> --list-spaces
python scripts/audit_feishu_wiki.py --profile <profile> --space-id <space_id> --format markdown
```

*(If Python is unavailable, inspect layout, extension counts, large files, and 5–10 representative files manually.)*

2. Inspect **5–10 high-signal files** without dumping large raw files into context. If key content exists only as images, scans, or recordings, inspect 2–3 samples directly (model vision or an available OCR/transcription tool) to understand them. Write nothing in this stage.
3. Classify the knowledge base. It is usually a hybrid.
   - **6 data modalities**: 知识文档型, 数值流水型, 高噪音时序流型, 高严谨证据与红线型, 实体档案型 (one object per card: clients, candidates, contacts, vehicles, pets, documents, collections), 代码工程型
   - **4 cross-cutting needs**: 非文本预处理, 前瞻提醒, 持续增量, 多人共用 (the last one is never detectable from files; always ask)
4. Present a concise **《知识库体检画像》**: structure, per-directory profiles & mixed-folder triage signals (`area_profiles` & `orchestration_hint`), active areas, detected modalities and needs with evidence, reusable assets, **existing AI configs/skills inventory (rules, skills, Obsidian vault, potential conflicts)**, and risks (large files, noise, sensitive data, unreadable media, raw-math risk).

---

### Stage 2: Targeted Alignment Interview

Ask **only what the files cannot answer**, at most **3–5 questions per round**.

**Always ask:**
1. **首要任务（1–3 项）**：最想让助理接手的高频真实工作是什么？
2. **工作区位置**：新建独立目录并只读引用原库，还是建在原库内？
3. **运行工具与用法**：Cursor / Claude Code / Codex 中用哪几个？是否需要它定时自动运行、从手机派活，或者一个汇总看板？（不确定就先不加，写进升级路线）
4. **权威区与人机红线**：哪些目录是当前有效的权威源？哪些动作必须由本人确认？
5. **使用人**：只有你自己用，还是家人或同事也会用？（有其他人则追问隐私分区）

**Ask only when the modality or need was detected:**
- *数值流水型*：统计口径（退款抵消、内部转账排除、自定义分类）？是否同意由本地脚本做精确计算、模型只读汇总和待归类项？
- *高噪音时序流型*：谁的发言算拍板？新聊天推翻旧纪要时是否按最新日期覆盖？关注哪些信号、忽略哪些内容？
- *高严谨证据与红线型*：是否要求每条结论附原件位置、缺据拒答？有哪些不可替代专业判断的红线（医疗、法务、财税）？
- *实体档案型*：档案对象是什么？每张卡必须有哪些字段？对象之间要追踪什么关系（谁介绍谁、哪个客户买过哪个产品）？
- *代码工程型*：助理服务这个仓库本身，还是借仓库服务更大的业务？仓库已有的 AGENTS.md、README、贡献规范是否沿用？
- *非文本预处理*：转写范围（全部 / 近一年 / 用到再转）？用什么方式（模型识图、本地 OCR、已安装的转写 Skill）？
- *前瞻提醒*：哪些日期需要提醒、提前几天？提醒出现在哪里（新会话开场汇报 / 每天写入提醒文件 / 系统定时任务）？
- *持续增量*：新数据多久来一次、什么格式、放到哪个目录？
- *已有 AI 配置 / 旧 Skill*（体检发现旧 `AGENTS.md`、`.cursor`/`.claude`/`.codex` 规则或 Skill、Obsidian 库时）：哪些继续沿用、哪些迁入新入口、哪些归档标为「AI 不读」？新旧规矩冲突时是否以新 `AGENTS.md` 为准？
- *动态信息源*（涉及微信、飞书、MCP、录音等活源头时）：源头在哪、怎么读、多久更新一次、哪些长期沉淀 vs 用到现读？
- *多职能分域或混杂目录*（体检发现多个不同职能/形态的目录，或存在未分类混杂目录时）：**严禁逼用户多选一**。直接展示初步目录分类策划（哪些单设专职子助理、哪些合并、哪些作为共享只读底料、哪些混杂目录先做逻辑分类整理还是物理整理），确认是否采用「1 超级总控 + N 专职子助理联动」以及最常发生的 1–2 个跨部门联动场景（例如：产品核卖点 → 财务算底价 → 营销出文案）。
- *外部客户交付（FDE / 代客户搭建时）*：客户使用人的技术门槛（非技术老板与业务团队 / 业务+IT 协同 / 技术团队）？主用协作入口（飞书 / 微信企微 / 钉钉 / 本地 IDE）？运行部署环境（如 Mac mini + Codex / 客户内网主机 / 云主机）？首发需要哪种日常可见触达（看板 / 定时汇报 / 到期提醒）？不把某一家客户的工具组合写死成通用默认。

Record "not sure yet" answers in `全局/待确认.md` and use safe MVP defaults.

---

### Stage 3: Architecture Proposal & Approval `[HARD GATE]`

Read [architecture-patterns.md](architecture-patterns.md). First plan **directory triage & classification** (dedicated specialist / merge / shared read-only / triage or archive — never mechanical 1:1 folder mapping), then choose **Topology I (Single Project Assistant)** or **Topology II (1 Supervisor + 2–5 Specialist Sub-Assistants linked via `共享总线/`)**, plus matching archetypes and cross-cutting modules.

Present a concrete **《项目级 AI 助理建设方案》**:

1. **目录分类整理与拓扑策划**：给出《目录分类与归属策划表》（写明每个目录是单设子助理、合并、共享只读、还是先分类整理/跳过），明确选「单体助理」还是「1 超级总控 + N 专职子助理联动」；多域联动时附 1–2 个跨助理联动剧本与数据隔离边界（**绝不逼用户多选一**）
2. **形态判定与原型选型**：各领域/子助理的数据形态、主原型、叠加原型、启用的通用模块及理由
3. **目录骨架**：拟建文件清单，标明新生成 / 只读引用原库 / 合并进已有文件（含可选的 `助理/<专职名>/` 与 `共享总线/`）
3. **信息管道与防爆上下文策略**：路由表、默认跳过区、本地脚本分工
4. **预处理、提醒与增量机制**（适用时）：转写范围与方式、提醒台账来源与提醒方式、新数据导入流程
5. **规则、权威与进化机制**：写回分工、口径与标准沉淀路径（含新增规矩前先查冲突与改动单）、已有旧规则/旧 Skill 的去留与冲突处理单、冲突裁决、证据与隐私红线、共享分区
6. **首批专属能力（1–3 个）**：项目子 Skill 或脚本的触发场景、输入、输出、人工卡点
7. **三端同步方案**：`AGENTS.md` + `CLAUDE.md`（+ 可选 `.cursor/rules/`）
8. **使用方式与升级路线**：按 [architecture-patterns.md](architecture-patterns.md) 第 7 节说明四种用法中本次启用哪几层，其余各层写明触发条件；若为外部客户（尤其非技术老板/业务团队）交付，须写清「维护源头 / 运行环境 / 客户交付入口」三分离，并在首发方案纳入至少一种日常可见触达（看板或定时汇报）及客户交接培训与上线验收单。

**HARD GATE**: Stop and wait for explicit approval or revisions. Create or edit nothing before confirmation.

---

### Stage 4: Generate the Project-Level Assistant

Read only the needed template files (indexed in [templates.md](templates.md)):
- Always read [references/templates-core.md](references/templates-core.md)
- Read [references/templates-modalities.md](references/templates-modalities.md) only for approved modalities/modules/modes 3–4
- Read [references/templates-multi-agent.md](references/templates-multi-agent.md) only when Stage 3 approved **1 Supervisor + N Specialist Sub-Assistants**
- Read [references/templates-client-delivery.md](references/templates-client-delivery.md) only for external / FDE client delivery

Build only the approved parts:

1. **Core entry**: `README.md`, `AGENTS.md` (<= 150 lines), `CLAUDE.md`, optional `.cursor/rules/assistant-core.mdc`, and `使用指南.md` (modes 1–2 plus the roadmap)
2. **Global context**: `全局/关于我.md`, `全局/待确认.md`, `资料索引/知识库地图.md`, `规范/上下文使用规则.md`, `规范/工作标准/README.md`
3. **Modality modules**:
   - *数值流水型*: `规范/分类与计算口径.md` + project script `scripts/analyze_data.py`
   - *高噪音时序流型*: `规范/权威口径与冲突裁决.md` + optional `scripts/filter_logs.py`
   - *高严谨证据与红线型*: citation and refusal rules in `AGENTS.md` and the related standards
   - *实体档案型*: `档案/<类型>/<对象>.md` cards + `档案/<类型>/索引.md`
   - *代码工程型*: append an assistant section to the repo's existing `AGENTS.md`; keep decisions in `docs/决策记录.md` (or the repo's existing docs location)
4. **Cross-cutting modules**:
   - *非文本预处理*: `转写/` mirroring the source structure + `资料索引/预处理记录.md`; flag low-confidence numbers, dates, and names for human check
   - *前瞻提醒*: `规范/提醒台账.md` + copy the bundled `scripts/check_reminders.py` into the project's `scripts/`; add a session-start reminder check to `AGENTS.md`; set up a scheduled task only if the user chose it
   - *持续增量*: `规范/增量导入流程.md` + `资料索引/导入记录.md`
   - *多人共用*: `共享/` and `私人/<成员>/` partitions + `规范/共享与隐私分区.md`
5. **Usage modes (only when approved)**:
   - *用法 3 定时与聊天入口*: `规范/定时运行.md` + `资料索引/运行记录.md` + `scripts/run_daily.ps1` (Windows) / `assets/com.fde.ai-assistant.daily.plist.tpl` (macOS / Mac mini) + optional `scripts/push_feishu_digest.py` (internal Feishu digest only); register the OS task only after the user confirms the command
   - *用法 4 看板*: copy the bundled `scripts/build_dashboard.py` (supports `--format markdown|html|both` and both `事项/` & `工作/`) and `scripts/check_reminders.py` into the project's `scripts/`
6. **Initial tasks (1–3)**: `事项/<任务名>/README.md` and `事项/<任务名>/动态.md`
7. **Project sub-skills (1–3, repeatable work only)**: `.agents/skills/<skill-name>/SKILL.md` (or `.cursor/skills/` / `.claude/skills/` per user preference)
8. **Client delivery kit (only for external / FDE client delivery)**: generate client-adapted `上线验收单.md` and `交接培训一页纸操作卡.md` (zero-CLI business language for non-technical clients, plus optional IT appendix, 3-step self-check, and human-in-the-loop red lines; never hardcode one tool/hardware across different clients). Optionally copy `assets/fde-delivery-workbench.html` for an interactive, client-adaptable HTML presentation and acceptance workbench.
9. **Supervisor + specialist sub-assistants (only when Topology II was approved)**: generate `资料索引/目录分类与归属策划表.md`, supervisor root `AGENTS.md`, each approved `助理/<专职名>/AGENTS.md` (with isolated source scope & scripts), and `共享总线/交接单模板.md`.

Verify every referenced path exists and every generated or copied script runs.

---

### Stage 5: Cold-Start Verification

Never stop at "files created":

1. Run the bundled pre-delivery verifier first:
```bash
python scripts/verify_workspace.py "<workspace_path>" --format markdown
```
Resolve any `FAIL` (broken links, plaintext secrets, missing core files, broken script syntax) before handing off.
2. Run **1 small real task** strictly through `AGENTS.md` (or a cold-start test: name the task without giving paths). Report which routed files and scripts were used, verify output quality and citations, and perform 1 write-back.
3. Run the checks that apply:
   - `python scripts/check_reminders.py` lists the right overdue and upcoming items
   - one dry-run of the incremental import routine on a sample new file
   - an entity lookup by name returns the right card with recent history
   - one converted file in `转写/` is spot-checked against its original
   - 若接入了动态信息源（MCP / CLI / 微信 / 飞书），每个通道拉取 1 条近 3 天真实样本请本人核对，并回填 `资料索引/知识库地图.md`
   - a cross-tool handoff: open the workspace in a second chosen tool and continue the task from `动态.md` alone
   - *用法 3*: one manual run (or `--dry-run` for `push_feishu_digest.py`) writes its output and a row in `资料索引/运行记录.md`
   - *用法 4*: `python scripts/build_dashboard.py --format both` generates `看板.md` and boss-friendly `看板.html` listing the real tasks, reminders, and open items
   - *多助理总控联动（Topology II）*: run 1 small cross-domain chain via root `AGENTS.md` (e.g., specialist A writes a verified conclusion card to `共享总线/`, specialist B consumes only that card, supervisor reconciles red lines) and confirm sensitive raw folders stay isolated
4. Fix routing gaps, script edge cases, or rule mismatches with the user immediately.
5. Walk the user through `使用指南.md`: the daily rhythm, 3 ready-to-use prompts, and when to add the next usage mode. For external client delivery, additionally walk through `上线验收单.md` (or `fde-delivery-workbench.html`) and have the client perform 3 live actions (assign 1 task, check 1 dashboard/digest, give 1 verbal correction), clearly separating local saved status vs synced client-side delivery status.

## Additional Resources

- Modalities, cross-cutting modules, 11 archetypes, the hybrid scenario table, and the four usage modes: [architecture-patterns.md](architecture-patterns.md)
- Modular template index (core / modalities / external client delivery): [templates.md](templates.md)
- Read-only local auditor: `scripts/audit_kb.py`
- Read-only Feishu Wiki auditor: `scripts/audit_feishu_wiki.py`
- Pre-delivery workspace verifier (links, secrets, budget, script syntax): `scripts/verify_workspace.py`
- Reminder checker to copy into generated projects: `scripts/check_reminders.py`
- Dashboard builder (Markdown + boss-friendly HTML, supports `事项/` & `工作/`): `scripts/build_dashboard.py`
- Internal Feishu digest publisher (via `lark-cli`): `scripts/push_feishu_digest.py`
- Mac mini `launchd` scheduled-run template: `assets/com.fde.ai-assistant.daily.plist.tpl`
- Interactive HTML client delivery workbench (survey → plan → live acceptance → one-pager handover card): `assets/fde-delivery-workbench.html`
- Skill self-test suite: `scripts/test_skill.py`
