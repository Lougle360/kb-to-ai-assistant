#!/usr/bin/env python3
"""Reminder ledger checker for project-level AI assistants.

Copy this file into the target project's `scripts/` folder. It reads the first
Markdown table in a reminder ledger (default: 规范/提醒台账.md) and lists items
that are overdue or due soon. It only reads the ledger; with --write it also
writes the report to the given file.

Expected columns (aliases accepted):
| 事项 | 到期日 | 提前天数 | 周期 | 状态 | 来源 |
周期: 无 / 每周 / 每月 / 每季度 / 每年
状态: rows marked 已完成 / 已关闭 / done are skipped
"""

from __future__ import annotations

import argparse
import calendar
import re
import sys
from datetime import date, timedelta
from pathlib import Path

DATE_RE = re.compile(r"(\d{4})[-/.年](\d{1,2})[-/.月](\d{1,2})")
COLUMN_ALIASES = {
    "item": ("事项", "名称", "提醒事项", "item"),
    "due": ("到期日", "截止日", "日期", "due"),
    "lead": ("提前天数", "提前提醒天数", "lead"),
    "cycle": ("周期", "重复", "cycle"),
    "status": ("状态", "status"),
    "source": ("来源", "source"),
}
CLOSED_STATUS = {"已完成", "已关闭", "完成", "关闭", "done", "closed"}
CYCLE_MONTHS = {"每月": 1, "每季度": 3, "每半年": 6, "每年": 12, "monthly": 1, "quarterly": 3, "yearly": 12}


def add_months(d: date, months: int) -> date:
    month_index = d.month - 1 + months
    year = d.year + month_index // 12
    month = month_index % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def next_occurrence(due: date, cycle: str, today: date) -> date | None:
    cycle = cycle.strip()
    if cycle in ("每周", "weekly"):
        step_days = 7
        missed = (today - due).days // step_days + 1
        return due + timedelta(days=missed * step_days)
    months = CYCLE_MONTHS.get(cycle)
    if not months:
        return None
    nxt = due
    while nxt < today:
        nxt = add_months(nxt, months)
    return nxt


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_ledger(path: Path) -> list[dict[str, str]]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    rows: list[dict[str, str]] = []
    header: dict[str, int] | None = None
    for line in lines:
        if not line.strip().startswith("|"):
            if header is not None and rows:
                break
            continue
        cells = split_row(line)
        if header is None:
            mapping = {}
            for key, aliases in COLUMN_ALIASES.items():
                for idx, cell in enumerate(cells):
                    if cell.lower() in {a.lower() for a in aliases}:
                        mapping[key] = idx
                        break
            if "item" in mapping and "due" in mapping:
                header = mapping
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        rows.append({key: (cells[idx] if idx < len(cells) else "") for key, idx in header.items()})
    if header is None:
        raise ValueError(f"No table with 事项 and 到期日 columns found in {path}")
    return rows


def check(rows: list[dict[str, str]], today: date, default_lead: int) -> tuple[list[dict], list[dict], list[str]]:
    overdue, upcoming, problems = [], [], []
    for row in rows:
        item = row.get("item", "").strip()
        if not item or row.get("status", "").strip().lower() in CLOSED_STATUS:
            continue
        m = DATE_RE.search(row.get("due", ""))
        if not m:
            problems.append(f"{item}: 到期日无法识别（{row.get('due', '')}）")
            continue
        try:
            due = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            problems.append(f"{item}: 到期日无效（{row.get('due', '')}）")
            continue
        lead_text = row.get("lead", "").strip()
        lead = int(lead_text) if lead_text.isdigit() else default_lead
        entry = {
            "item": item,
            "due": due,
            "days": (due - today).days,
            "cycle": row.get("cycle", "").strip(),
            "source": row.get("source", "").strip(),
        }
        if due < today:
            entry["next"] = next_occurrence(due, entry["cycle"], today)
            overdue.append(entry)
        elif entry["days"] <= lead:
            upcoming.append(entry)
    overdue.sort(key=lambda e: e["due"])
    upcoming.sort(key=lambda e: e["due"])
    return overdue, upcoming, problems


def render(today: date, overdue: list[dict], upcoming: list[dict], problems: list[str]) -> str:
    out = [f"# 提醒检查（{today.isoformat()}）", ""]
    out.append("## 已逾期")
    if overdue:
        out += ["", "| 事项 | 原到期日 | 逾期天数 | 周期 | 下次日期 | 来源 |", "| --- | --- | ---: | --- | --- | --- |"]
        for e in overdue:
            nxt = e["next"].isoformat() if e.get("next") else "—"
            out.append(f"| {e['item']} | {e['due'].isoformat()} | {-e['days']} | {e['cycle'] or '—'} | {nxt} | {e['source'] or '—'} |")
        out += ["", "逾期的周期性事项办完后，把台账里的到期日改成“下次日期”。"]
    else:
        out.append("\n无")
    out += ["", "## 即将到期"]
    if upcoming:
        out += ["", "| 事项 | 到期日 | 剩余天数 | 周期 | 来源 |", "| --- | --- | ---: | --- | --- |"]
        for e in upcoming:
            out.append(f"| {e['item']} | {e['due'].isoformat()} | {e['days']} | {e['cycle'] or '—'} | {e['source'] or '—'} |")
    else:
        out.append("\n无")
    if problems:
        out += ["", "## 需要修正的台账行", ""] + [f"- {p}" for p in problems]
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="List overdue and upcoming items from a Markdown reminder ledger.")
    parser.add_argument("--ledger", default="规范/提醒台账.md", help="Path to the reminder ledger (default: 规范/提醒台账.md)")
    parser.add_argument("--days", type=int, default=30, help="Default lead days when a row has none (default: 30)")
    parser.add_argument("--today", help="Override today's date as YYYY-MM-DD (for testing)")
    parser.add_argument("--write", help="Also write the report to this file")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ledger = Path(args.ledger)
    if not ledger.exists():
        print(f"找不到提醒台账：{ledger}。请先创建，或用 --ledger 指定路径。", file=sys.stderr)
        return 1
    today = date.fromisoformat(args.today) if args.today else date.today()
    try:
        rows = parse_ledger(ledger)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    report = render(today, *check(rows, today, args.days))
    print(report)
    if args.write:
        target = Path(args.write)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(report, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
