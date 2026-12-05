# kb-to-ai-assistant：把知识库变成项目级 AI 助理

给它一个知识库（Markdown 笔记、SOP、微信/飞书聊天与会议记录、支付宝/银行流水、体检和保单、客户档案、截图录音、代码仓库……），它会先体检、再和你对齐、出方案，等你确认后生成一个 **Cursor / Claude Code / Codex 通用** 的项目级 AI 助理工作区。

设计参考了生财有术《个人 AI 助理丨大航海实战手册》和 28 篇真实落地案例。

## 工作流程

1. **体检（只读）**：运行 `scripts/audit_kb.py` 扫描结构，抽样阅读，判断数据形态（知识文档、数值流水、聊天时序、高严谨证据、实体档案、代码工程）和通用需求（非文本预处理、前瞻提醒、持续增量、多人共用）。
2. **对齐访谈**：只问文件里看不出来的事，每轮 3–5 个问题。
3. **出方案（硬门禁）**：从 11 种助理原型里选型，给出目录骨架、信息管道、红线、首批能力和使用方式；**你确认前不写任何文件**。
4. **生成**：`AGENTS.md`（唯一规则正文）、`CLAUDE.md`、路由索引、写回记忆、事项记录、按需的档案卡/提醒台账/导入流程/本地脚本、`使用指南.md`。
5. **冷启动验收**：用一件真实小任务试跑，检查路由、脚本、跨工具交接，然后带你过一遍使用指南。

## 建好之后怎么用：四种用法分层

四种用法共用同一个助理文件夹，按需逐层叠加：

| 用法 | 怎么用 | 什么时候加 |
| --- | --- | --- |
| 1 对话做事 | 在 Codex / Claude Code / Cursor 打开文件夹，直接说任务，做完写回动态 | 一直用 |
| 2 换工具接力 | 换个工具打开同一文件夹，靠 `动态.md` 接着做 | 常换工具或想让不同模型分工 |
| 3 定时与聊天入口 | 系统定时任务无人值守运行，或从手机派活 | 每天都要手动让它做同一件事 |
| 4 看板 | `scripts/build_dashboard.py` 汇总待办、提醒、待确认 | 文件多到看着累 |

对外动作（发布、回复、付款、推送、删除）在任何用法下都需要本人确认。

## 安装

把仓库克隆到对应工具的 skills 目录（任选其一或都装）：

```bash
git clone https://github.com/Lougle360/kb-to-ai-assistant.git ~/.cursor/skills/kb-to-ai-assistant
git clone https://github.com/Lougle360/kb-to-ai-assistant.git ~/.claude/skills/kb-to-ai-assistant
git clone https://github.com/Lougle360/kb-to-ai-assistant.git ~/.codex/skills/kb-to-ai-assistant
```

想多个工具共用一份，可以只克隆一次，再用软链接（Windows 用 `New-Item -ItemType Junction`）挂到其他目录。

脚本需要 Python 3.9+，只用标准库。

## 使用

在工具里说：

> 研究一下 `<知识库路径>`，给我出一个 AI 助理方案。

## 文件说明

| 文件 | 作用 |
| --- | --- |
| `SKILL.md` | 主流程与原则 |
| `architecture-patterns.md` | 数据形态、通用需求、11 种原型、混合场景表、反模式、四种用法 |
| `templates.md` | 生成工作区用的全部模板 |
| `scripts/audit_kb.py` | 只读体检脚本 |
| `scripts/check_reminders.py` | 提醒台账检查，复制进生成的项目 |
| `scripts/build_dashboard.py` | 看板生成，复制进生成的项目（依赖 `check_reminders.py`） |
