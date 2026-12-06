#!/usr/bin/env python3
"""Dashboard builder for project-level AI assistants (Markdown & HTML).

Copy this file together with check_reminders.py into the target project's
`scripts/` folder. It reads the workspace files and writes a Markdown
dashboard (`看板.md`), a老板-friendly single-file HTML dashboard (`看板.html`),
or both. It never edits any source file.

Sources (each one is optional):
- 事项/<任务名>/README.md 或 工作/<任务名>/README.md -> 当前状态, first item under "## 下一步"
- 事项/<任务名>/动态.md   或 工作/<任务名>/动态.md   -> latest "## YYYY-MM-DD" heading
- 规范/提醒台账.md          -> overdue and upcoming reminders
- 全局/待确认.md            -> open "- [ ]" items
- 资料索引/运行记录.md      -> last table row of scheduled runs
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from datetime import date
from pathlib import Path

from check_reminders import check, parse_ledger

STATUS_RE = re.compile(r"\*\*(?:当前状态|状态)\*\*\s*[:：]\s*(.+)")
FALLBACK_STATUS_RE = re.compile(r"-\s*\*\*截至日期\*\*\s*[:：]\s*(\d{4}-\d{2}-\d{2})")
DATE_HEADING_RE = re.compile(r"^##\s*(\d{4}-\d{2}-\d{2})", re.MULTILINE)
NEXT_ITEM_RE = re.compile(r"^\s*(?:\d+[.、]|[-*])\s*(.+)$")
OPEN_TODO_RE = re.compile(r"^\s*-\s*\[\s\]\s*(.+)$", re.MULTILINE)
HEADING_TODO_RE = re.compile(r"^##\s+\d+[.、]\s*(.+)$")
QUESTION_LINE_RE = re.compile(r"^\s*-\s*\*\*需要确认的具体问题\*\*\s*[:：]\s*(.+)$")
INACTIVE_STATUS = ("已完成", "已关闭", "暂停", "搁置", "done", "closed")
TASK_DIR_CANDIDATES = ("事项", "工作")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig") if path.exists() else ""


def first_next_step(readme: str) -> str:
    in_section = False
    for line in readme.splitlines():
        if line.startswith("## "):
            in_section = line.strip().startswith("## 下一步")
            continue
        if in_section:
            m = NEXT_ITEM_RE.match(line)
            if m:
                return m.group(1).strip()
    return "—"


def extract_status(readme: str) -> str:
    m = STATUS_RE.search(readme)
    if m:
        return m.group(1).strip()
    if FALLBACK_STATUS_RE.search(readme):
        return "进行中"
    return "—"


def collect_tasks(root: Path) -> list[dict[str, str]]:
    tasks: list[dict[str, str]] = []
    seen: set[str] = set()
    for base_name in TASK_DIR_CANDIDATES:
        task_root = root / base_name
        if not task_root.is_dir():
            continue
        for folder in sorted(p for p in task_root.iterdir() if p.is_dir()):
            readme = read(folder / "README.md")
            if not readme:
                continue
            rel_path = f"{base_name}/{folder.name}/README.md"
            if rel_path in seen:
                continue
            seen.add(rel_path)
            dates = DATE_HEADING_RE.findall(read(folder / "动态.md"))
            fallback_date = FALLBACK_STATUS_RE.search(readme)
            updated = max(dates) if dates else (fallback_date.group(1) if fallback_date else "—")
            tasks.append({
                "name": folder.name,
                "status": extract_status(readme),
                "next": first_next_step(readme),
                "updated": updated,
                "path": rel_path,
                "folder": base_name,
            })
    active = [t for t in tasks if not any(s in t["status"].lower() for s in INACTIVE_STATUS)]
    inactive = [t for t in tasks if t not in active]
    active.sort(key=lambda t: (t["updated"] != "—", t["updated"]), reverse=True)
    return active + inactive


def last_run(root: Path) -> list[str]:
    rows = [line.strip() for line in read(root / "资料索引" / "运行记录.md").splitlines() if line.strip().startswith("|")]
    data_rows = [r for r in rows[2:] if not set(r.replace("|", "").strip()) <= set("-: ")]
    return rows[:2] + data_rows[-1:] if data_rows else []


def collect_todos(root: Path) -> list[str]:
    text = read(root / "全局" / "待确认.md")
    if not text:
        return []
    checkboxes = [t.strip() for t in OPEN_TODO_RE.findall(text)]
    if checkboxes:
        return checkboxes
    # Fallback: extract "## 1. Title" + optional "需要确认的具体问题" blocks
    items: list[str] = []
    cur_title = ""
    cur_question = ""
    for line in text.splitlines():
        hm = HEADING_TODO_RE.match(line.strip())
        if hm:
            if cur_title:
                items.append(f"{cur_title}：{cur_question}" if cur_question else cur_title)
            cur_title = hm.group(1).strip()
            cur_question = ""
            continue
        if cur_title:
            qm = QUESTION_LINE_RE.match(line)
            if qm:
                cur_question = qm.group(1).strip()
    if cur_title:
        items.append(f"{cur_title}：{cur_question}" if cur_question else cur_title)
    return items


def collect_snapshot(root: Path, today: date, lead_days: int) -> dict:
    reminders = {"enabled": False, "overdue": [], "upcoming": [], "problems": [], "error": ""}
    ledger = root / "规范" / "提醒台账.md"
    if ledger.exists():
        reminders["enabled"] = True
        try:
            overdue, upcoming, problems = check(parse_ledger(ledger), today, lead_days)
            reminders["overdue"] = overdue
            reminders["upcoming"] = upcoming
            reminders["problems"] = problems
        except ValueError as exc:
            reminders["error"] = str(exc)

    tasks = collect_tasks(root)
    todos = collect_todos(root)
    run = last_run(root)
    title_line = ""
    root_readme = read(root / "README.md")
    for line in root_readme.splitlines():
        if line.startswith("# "):
            title_line = line[2:].strip()
            break

    return {
        "title": title_line or root.resolve().name,
        "today": today.isoformat(),
        "reminders": reminders,
        "tasks": tasks,
        "todos": todos,
        "run": run,
    }


def render_markdown(snap: dict) -> str:
    out = [
        f"# 助理看板（{snap['today']}）",
        "",
        "> 由 `scripts/build_dashboard.py` 生成，请勿手改；改源文件后重新生成。",
        "",
    ]

    rem = snap["reminders"]
    if rem["enabled"]:
        out.append("## 提醒")
        if rem["error"]:
            out += ["", f"- 提醒台账无法解析：{rem['error']}", ""]
        elif not rem["overdue"] and not rem["upcoming"]:
            out += ["", "- 近期没有到期或逾期事项", ""]
        else:
            out += ["", "| 事项 | 到期日 | 情况 |", "| --- | --- | --- |"]
            for e in rem["overdue"]:
                out.append(f"| {e['item']} | {e['due'].isoformat()} | 已逾期 {-e['days']} 天 |")
            for e in rem["upcoming"]:
                out.append(f"| {e['item']} | {e['due'].isoformat()} | 还剩 {e['days']} 天 |")
            out.append("")
        if rem["problems"]:
            out += [f"- 台账需修正：{p}" for p in rem["problems"]] + [""]

    tasks = snap["tasks"]
    out.append("## 事项")
    if tasks:
        out += ["", "| 事项 | 状态 | 最近更新 | 下一步 |", "| --- | --- | --- | --- |"]
        for t in tasks:
            out.append(f"| [{t['name']}]({t['path']}) | {t['status']} | {t['updated']} | {t['next']} |")
        out.append("")
    else:
        out += ["", "- `事项/` 或 `工作/` 下还没有带 README.md 的事项", ""]

    todos = snap["todos"]
    if todos:
        out += ["## 待你确认", ""] + [f"- {t}" for t in todos[:10]]
        if len(todos) > 10:
            out.append(f"- 另有 {len(todos) - 10} 条，见 `全局/待确认.md`")
        out.append("")

    run = snap["run"]
    if run:
        out += ["## 最近一次定时运行", ""] + run + [""]

    return "\n".join(out).rstrip() + "\n"


def render(root: Path, today: date, lead_days: int) -> str:
    """Backward-compatible helper returning Markdown report."""
    return render_markdown(collect_snapshot(root, today, lead_days))


def _esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def _md_inline(text: str) -> str:
    """Escape HTML first, then render safe inline bold/code/link Markdown."""
    s = _esc(text)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def render_html(snap: dict) -> str:
    rem = snap["reminders"]
    overdue = rem["overdue"]
    upcoming = rem["upcoming"]
    tasks = snap["tasks"]
    todos = snap["todos"]

    rem_rows = []
    for e in overdue:
        rem_rows.append(
            f"<tr class='overdue'><td>{_esc(e['item'])}</td><td>{_esc(e['due'].isoformat())}</td>"
            f"<td><span class='badge red'>已逾期 {-e['days']} 天</span></td></tr>"
        )
    for e in upcoming:
        rem_rows.append(
            f"<tr><td>{_esc(e['item'])}</td><td>{_esc(e['due'].isoformat())}</td>"
            f"<td><span class='badge amber'>还剩 {e['days']} 天</span></td></tr>"
        )
    if rem["error"]:
        rem_html = f"<div class='empty'>提醒台账无法解析：{_esc(rem['error'])}</div>"
    elif rem_rows:
        rem_html = (
            "<table><thead><tr><th>提醒事项</th><th>到期日</th><th>状态</th></tr></thead>"
            f"<tbody>{''.join(rem_rows)}</tbody></table>"
        )
    elif rem["enabled"]:
        rem_html = "<div class='empty'>近期没有逾期或即将到期事项</div>"
    else:
        rem_html = "<div class='empty'>未启用 规范/提醒台账.md</div>"

    if tasks:
        t_rows = []
        for t in tasks:
            t_rows.append(
                "<tr>"
                f"<td><strong>{_esc(t['name'])}</strong><div class='sub'>{_esc(t['path'])}</div></td>"
                f"<td><span class='badge green'>{_esc(t['status'])}</span></td>"
                f"<td class='mono'>{_esc(t['updated'])}</td>"
                f"<td>{_md_inline(t['next'])}</td>"
                "</tr>"
            )
        task_html = (
            "<table><thead><tr><th>事项</th><th>状态</th><th>最近更新</th><th>下一步</th></tr></thead>"
            f"<tbody>{''.join(t_rows)}</tbody></table>"
        )
    else:
        task_html = "<div class='empty'>事项/ 或 工作/ 下暂无带 README.md 的记录</div>"

    if todos:
        todo_items = "".join(f"<li>{_md_inline(t)}</li>" for t in todos[:15])
        extra = f"<div class='sub' style='margin-top:8px'>另有 {len(todos) - 15} 条，见 全局/待确认.md</div>" if len(todos) > 15 else ""
        todo_html = f"<ul class='todo-list'>{todo_items}</ul>{extra}"
    else:
        todo_html = "<div class='empty'>暂无待确认项</div>"

    run_html = ""
    if snap["run"]:
        cells = [c.strip() for c in snap["run"][-1].strip("|").split("|")]
        run_html = (
            "<section class='card'><h2>最近一次定时运行</h2>"
            f"<div class='run-line'>{' · '.join(_esc(c) for c in cells if c)}</div></section>"
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{_esc(snap['title'])} · 每日看板 ({_esc(snap['today'])})</title>
<style>
  :root {{
    --bg: #f5f1e8; --card: #ffffff; --ink: #1b2421; --ink2: #4b5752; --muted: #7b8782;
    --line: #e4ddd0; --green: #1c5444; --green-bg: #ebf3ef;
    --amber: #a86416; --amber-bg: #fbf3e6; --red: #b4432c; --red-bg: #fcede9;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 28px 20px 52px; background: var(--bg); color: var(--ink);
    font-family: "HarmonyOS Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif;
    font-size: 14px; line-height: 1.6;
  }}
  .wrap {{ max-width: 1040px; margin: 0 auto; }}
  header {{
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end;
    gap: 12px; margin-bottom: 20px; padding-bottom: 14px; border-bottom: 2px solid var(--green);
  }}
  header h1 {{ margin: 0; font-size: 24px; font-family: "Noto Serif SC", "Songti SC", Georgia, serif; }}
  .meta {{ font-size: 12.5px; color: var(--muted); }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 18px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 14px 16px; }}
  .kpi .k-label {{ font-size: 12px; color: var(--muted); }}
  .kpi .k-num {{ font-size: 26px; font-weight: 700; margin-top: 4px; color: var(--ink); }}
  .kpi.alert .k-num {{ color: var(--red); }}
  .card {{
    background: var(--card); border: 1px solid var(--line); border-radius: 14px;
    padding: 18px 20px; margin-bottom: 16px; box-shadow: 0 2px 8px rgba(27,36,33,0.04);
  }}
  .card h2 {{ margin: 0 0 12px; font-size: 16.5px; font-family: "Noto Serif SC", "Songti SC", serif; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; }}
  th, td {{ border-bottom: 1px solid var(--line); padding: 9px 10px; text-align: left; vertical-align: top; }}
  th {{ font-size: 12px; color: var(--ink2); background: #faf7f0; }}
  tr.overdue td {{ background: #fff9f7; }}
  .sub {{ font-size: 11.5px; color: var(--muted); margin-top: 2px; }}
  .mono {{ font-family: Consolas, monospace; font-size: 12.5px; white-space: nowrap; }}
  code {{ background: #f0ebe0; padding: 1px 5px; border-radius: 4px; font-family: Consolas, monospace; font-size: 12.5px; }}
  .badge {{ display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
  .badge.green {{ background: var(--green-bg); color: var(--green); }}
  .badge.amber {{ background: var(--amber-bg); color: var(--amber); }}
  .badge.red {{ background: var(--red-bg); color: var(--red); }}
  .todo-list {{ margin: 0; padding-left: 18px; }}
  .todo-list li {{ margin-bottom: 6px; }}
  .empty {{ color: var(--muted); font-size: 13px; padding: 6px 0; }}
  .run-line {{ font-size: 13px; color: var(--ink2); background: #faf7f0; padding: 10px 12px; border-radius: 8px; }}
  footer {{ text-align: center; font-size: 12px; color: var(--muted); margin-top: 20px; }}
  @media (max-width: 760px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  @media print {{ body {{ background: #fff; padding: 0; }} .card {{ box-shadow: none; }} }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>{_esc(snap['title'])} · 助理看板</h1>
      <div class="meta">统计日期：{_esc(snap['today'])} · 由 scripts/build_dashboard.py 自动生成（请勿手改）</div>
    </div>
  </header>

  <section class="kpi-grid">
    <div class="kpi {'alert' if overdue else ''}"><div class="k-label">已逾期提醒</div><div class="k-num">{len(overdue)}</div></div>
    <div class="kpi"><div class="k-label">近期到期预警</div><div class="k-num">{len(upcoming)}</div></div>
    <div class="kpi"><div class="k-label">跟踪事项总数</div><div class="k-num">{len(tasks)}</div></div>
    <div class="kpi"><div class="k-label">待拍板确认</div><div class="k-num">{len(todos)}</div></div>
  </section>

  <section class="card">
    <h2>到期与逾期提醒</h2>
    {rem_html}
  </section>

  <section class="card">
    <h2>当前事项进展</h2>
    {task_html}
  </section>

  <section class="card">
    <h2>待你确认</h2>
    {todo_html}
  </section>

  {run_html}
  <footer>只读汇总视图 · 如需修改内容请更新对应工作区 Markdown 源文件后重新运行脚本</footer>
</div>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Markdown and/or HTML dashboards from an AI assistant workspace.")
    parser.add_argument("--root", default=".", help="Assistant workspace root (default: current directory)")
    parser.add_argument("--out", default="看板.md", help="Markdown output file relative to root (default: 看板.md)")
    parser.add_argument("--html-out", default="看板.html", help="HTML output file relative to root (default: 看板.html)")
    parser.add_argument("--format", choices=("markdown", "html", "both"), default="markdown", help="Output format (default: markdown)")
    parser.add_argument("--days", type=int, default=30, help="Default reminder lead days (default: 30)")
    parser.add_argument("--today", help="Override today's date as YYYY-MM-DD (for testing)")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    root = Path(args.root)
    if not root.is_dir():
        print(f"找不到助理工作区：{root}", file=sys.stderr)
        return 1
    today = date.fromisoformat(args.today) if args.today else date.today()
    snap = collect_snapshot(root, today, args.days)

    if args.format in ("markdown", "both"):
        md_report = render_markdown(snap)
        md_target = root / args.out
        md_target.write_text(md_report, encoding="utf-8")
        print(md_report)
        print(f"已写入 {md_target}")

    if args.format in ("html", "both"):
        html_report = render_html(snap)
        html_target = root / args.html_out
        html_target.write_text(html_report, encoding="utf-8")
        print(f"已写入网页看板 {html_target}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
