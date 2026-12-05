#!/usr/bin/env python3
"""Dashboard builder for project-level AI assistants.

Copy this file together with check_reminders.py into the target project's
`scripts/` folder. It reads the workspace files and writes one Markdown
dashboard (default: 看板.md). It never edits any other file.

Sources (each one is optional):
- 事项/<任务名>/README.md   -> 当前状态, first item under "## 下一步"
- 事项/<任务名>/动态.md     -> latest "## YYYY-MM-DD" heading
- 规范/提醒台账.md          -> overdue and upcoming reminders
- 全局/待确认.md            -> open "- [ ]" items
- 资料索引/运行记录.md      -> last table row of scheduled runs
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

from check_reminders import check, parse_ledger

STATUS_RE = re.compile(r"\*\*当前状态\*\*\s*[:：]\s*(.+)")
DATE_HEADING_RE = re.compile(r"^##\s*(\d{4}-\d{2}-\d{2})", re.MULTILINE)
NEXT_ITEM_RE = re.compile(r"^\s*(?:\d+[.、]|[-*])\s*(.+)$")
OPEN_TODO_RE = re.compile(r"^\s*-\s*\[\s\]\s*(.+)$", re.MULTILINE)
INACTIVE_STATUS = ("已完成", "已关闭", "暂停", "搁置", "done", "closed")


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


def collect_tasks(root: Path) -> list[dict[str, str]]:
    tasks = []
    task_root = root / "事项"
    if not task_root.is_dir():
        return tasks
    for folder in sorted(p for p in task_root.iterdir() if p.is_dir()):
        readme = read(folder / "README.md")
        if not readme:
            continue
        status_match = STATUS_RE.search(readme)
        dates = DATE_HEADING_RE.findall(read(folder / "动态.md"))
        tasks.append({
            "name": folder.name,
            "status": status_match.group(1).strip() if status_match else "—",
            "next": first_next_step(readme),
            "updated": max(dates) if dates else "—",
            "path": f"事项/{folder.name}/README.md",
        })
    active = [t for t in tasks if not any(s in t["status"].lower() for s in INACTIVE_STATUS)]
    inactive = [t for t in tasks if t not in active]
    active.sort(key=lambda t: (t["updated"] != "—", t["updated"]), reverse=True)
    return active + inactive


def last_run(root: Path) -> list[str]:
    rows = [line.strip() for line in read(root / "资料索引" / "运行记录.md").splitlines() if line.strip().startswith("|")]
    data_rows = [r for r in rows[2:] if not set(r.replace("|", "").strip()) <= set("-: ")]
    return rows[:2] + data_rows[-1:] if data_rows else []


def render(root: Path, today: date, lead_days: int) -> str:
    out = [f"# 助理看板（{today.isoformat()}）", "", "> 由 `scripts/build_dashboard.py` 生成，请勿手改；改源文件后重新生成。", ""]

    ledger = root / "规范" / "提醒台账.md"
    if ledger.exists():
        out.append("## 提醒")
        try:
            overdue, upcoming, problems = check(parse_ledger(ledger), today, lead_days)
        except ValueError as exc:
            out += ["", f"- 提醒台账无法解析：{exc}", ""]
        else:
            if not overdue and not upcoming:
                out += ["", "- 近期没有到期或逾期事项", ""]
            else:
                out += ["", "| 事项 | 到期日 | 情况 |", "| --- | --- | --- |"]
                for e in overdue:
                    out.append(f"| {e['item']} | {e['due'].isoformat()} | 已逾期 {-e['days']} 天 |")
                for e in upcoming:
                    out.append(f"| {e['item']} | {e['due'].isoformat()} | 还剩 {e['days']} 天 |")
                out.append("")
            if problems:
                out += [f"- 台账需修正：{p}" for p in problems] + [""]

    tasks = collect_tasks(root)
    out.append("## 事项")
    if tasks:
        out += ["", "| 事项 | 状态 | 最近更新 | 下一步 |", "| --- | --- | --- | --- |"]
        for t in tasks:
            out.append(f"| [{t['name']}]({t['path']}) | {t['status']} | {t['updated']} | {t['next']} |")
        out.append("")
    else:
        out += ["", "- `事项/` 下还没有带 README.md 的事项", ""]

    todos = OPEN_TODO_RE.findall(read(root / "全局" / "待确认.md"))
    if todos:
        out += ["## 待你确认", ""] + [f"- {t.strip()}" for t in todos[:10]]
        if len(todos) > 10:
            out.append(f"- 另有 {len(todos) - 10} 条，见 `全局/待确认.md`")
        out.append("")

    run = last_run(root)
    if run:
        out += ["## 最近一次定时运行", ""] + run + [""]

    return "\n".join(out).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a Markdown dashboard from an AI assistant workspace.")
    parser.add_argument("--root", default=".", help="Assistant workspace root (default: current directory)")
    parser.add_argument("--out", default="看板.md", help="Output file relative to root (default: 看板.md)")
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
    report = render(root, today, args.days)
    target = root / args.out
    target.write_text(report, encoding="utf-8")
    print(report)
    print(f"已写入 {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
