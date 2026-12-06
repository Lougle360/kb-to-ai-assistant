# kb-to-ai-assistant (v5)：通用 AI 助理生成器

> **母机是通用的，生出来的每个助理是专属的。**
> 给它任意一堆本地资料或飞书知识库，它会先只读体检、帮你把杂乱目录分类整理、出方案等你拍板，然后生成一个 **Cursor / Claude Code / Codex 通用** 的专属项目级 AI 助理——简单项目生成 1 个轻量助理，多职能复杂项目生成 **「1 个超级总控 + N 个专职子助理联动」**，并配齐面向 FDE 客户的网页看板与交付套件。

## 适合什么场景？

- **企业 / FDE 客户批量交付**：把客户零散的本地目录或飞书知识库变成老板能直接用的 AI 助理（配网页看板、Mac mini + 飞书定时汇报、调研/方案/验收/老板一页纸交互网页交付台）。
- **多职能项目总控联动**：同一个知识库里同时有财务、产品、营销、公共制度与杂项目录时，先分析分类整理，再搭「1 超级总控 + N 专职子助理 + 结论卡交接」，既能联动又不串味、不泄露原始账本。
- **个人盘活老资料**：账单流水、体检保单、会议聊天、自媒体素材、证件到期提醒、代码仓库，原文件不动，三端接力不失忆。
- **收口混乱的旧 AI 资产**：自动盘点项目里已有的旧规则、旧 Skill、Obsidian 库（绝不读 `mcp.json` 密钥），先解决冲突再建干净入口。

设计参考了生财有术《个人 AI 助理丨大航海实战手册》和 28 篇真实落地案例，并经真实 FDE 客户交付实践迭代至 v5。

## 工作流程（5 阶段）

1. **只读体检**：本地库跑 `scripts/audit_kb.py`（自动识别旧 AI 规则/Skill/Obsidian 且绝不读 `mcp.json` 密钥），飞书云端知识库跑 `scripts/audit_feishu_wiki.py` 只读扫描目录树，再抽样阅读并判定 6 种数据形态与 4 类通用需求。
2. **对齐访谈**：只问文件里看不出来的事（每轮 3–5 题）；外部客户场景额外问清客户技术门槛、主用入口（飞书/企微/钉钉/IDE）、部署环境与日常可见触达，不写死单一方案。
3. **出方案（硬门禁）**：先对各目录做**分类整理与去向策划**（单设专职子助理 / 合并 / 共享只读底料 / 混杂先分类整理或跳过），不机械 1:1 建助理，也绝不逼你多选一；按项目复杂度策划**单体助理**或**1 超级总控 + N 专职子助理联动**，**你确认前不写任何文件**。
4. **按需生成**：按 `templates.md` 索引只加载本次需要的模板模块（核心骨架 / 专项形态 / 多助理总控联动 / FDE 客户交付），输出 `AGENTS.md`（<= 150 行）、`CLAUDE.md`、路由索引、写回记忆、脚本、`使用指南.md` 及可选的网页看板/交互交付台。
5. **验收交接**：先跑 `scripts/verify_workspace.py` 一键检查断链、明文密钥泄漏、行数和脚本语法，再做真实冷启动试跑与交接演练。

## 四种用法分层（共用同一个文件夹）

| 用法 | 怎么用 | 什么时候加 |
| --- | --- | --- |
| 1 对话做事 | 在 Codex / Claude Code / Cursor 打开文件夹，直接说任务，做完写回动态 | 一直用 |
| 2 换工具接力 | 换个工具打开同一文件夹，靠 `动态.md` 交接 | 常换工具或不同模型分工 |
| 3 定时与聊天入口 | Windows `schtasks` / Mac mini `launchd` 定时运行，配合 `push_feishu_digest.py` 推内部汇报 | 每天重复做同一件事，或面向非技术老板交付 |
| 4 看板工作台 | `scripts/build_dashboard.py --format both` 生成 `看板.md` 和老板可直接点开的 `看板.html` | 文件多到看着累，或客户需要每天一眼看全局 |

对外动作（发布、回复、报价、付款、推送、删除）在任何用法下都必须本人确认。

## 安装

把仓库克隆到对应工具的 skills 目录（任选其一或都装）：

```bash
git clone https://github.com/Lougle360/kb-to-ai-assistant.git ~/.cursor/skills/kb-to-ai-assistant
git clone https://github.com/Lougle360/kb-to-ai-assistant.git ~/.claude/skills/kb-to-ai-assistant
git clone https://github.com/Lougle360/kb-to-ai-assistant.git ~/.codex/skills/kb-to-ai-assistant
```

想三端共用一份代码，只克隆一次，再用软链接（Windows 用 `New-Item -ItemType Junction`）挂到其他目录。

脚本需要 Python 3.9+，全部只用标准库（飞书脚本需本机已装并登录 `lark-cli`）。

## 常用命令与回归自测

```bash
# 1. 本地知识库只读体检
python scripts/audit_kb.py "<知识库路径>" --format markdown

# 2. 飞书云端知识库只读体检（先列空间，再单空间扫描）
python scripts/audit_feishu_wiki.py --profile personal --list-spaces
python scripts/audit_feishu_wiki.py --profile personal --space-id <space_id>

# 3. 生成 Markdown + 老板可读网页看板（同时兼容 事项/ 与 工作/）
python scripts/build_dashboard.py --root "<工作区路径>" --format both

# 4. 交付前一键体检（断链、明文密钥、AGENTS 行数、脚本语法）
python scripts/verify_workspace.py "<工作区路径>"

# 5. 运行本 Skill 全套自动化回归测试
python scripts/test_skill.py
```

## 目录与文件说明

| 文件 | 作用 |
| --- | --- |
| `SKILL.md` | 5 阶段主流程与核心原则 |
| `architecture-patterns.md` | 6 种数据形态、4 类通用需求、11 种原型、14 条反模式、4 种用法分层 |
| `templates.md` | 按需模板总索引（拆分为 `references/` 下 3 个小模块，减轻上下文负担） |
| `references/templates-core.md` | 核心工作区底座模板（每次生成必读） |
| `references/templates-modalities.md` | 专项形态、通用模块、子 Skill 与用法 3/4 模板（按需加载） |
| `references/templates-client-delivery.md` | FDE 多客户适配交付、Mac mini `launchd` 与飞书定时汇报配置模板 |
| `references/templates-multi-agent.md` | 目录分类整理策划表、1 超级总控 + N 专职子助理联动与 `共享总线/` 结论卡模板 |
| `assets/fde-delivery-workbench.html` | 单文件离线交互网页版交付工作台（调研 → 方案 → 现场打勾验收 → 老板操作卡） |
| `assets/com.fde.ai-assistant.daily.plist.tpl` | Mac mini `launchd` 定时任务模板 |
| `scripts/audit_kb.py` | 本地知识库只读体检脚本（含旧 AI 资产盘点，不读 `mcp.json` 内容） |
| `scripts/audit_feishu_wiki.py` | 飞书云端知识库只读目录体检脚本 |
| `scripts/verify_workspace.py` | 交付前一键验收脚本（断链、明文密钥、行数、脚本语法） |
| `scripts/check_reminders.py` | 提醒台账检查脚本（复制进生成项目） |
| `scripts/build_dashboard.py` | 看板生成脚本，支持 `看板.md` 与单文件网页版 `看板.html` |
| `scripts/push_feishu_digest.py` | 内部飞书汇报安全同步脚本（支持 `--dry-run` 与运行留痕） |
| `scripts/test_skill.py` | Skill 仓库自动化回归测试脚本 |
