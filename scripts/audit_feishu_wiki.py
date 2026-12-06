#!/usr/bin/env python3
"""Read-only auditor for Feishu Wiki spaces via local lark-cli.

Complements `audit_kb.py` when a client's knowledge base lives primarily in
Feishu Wiki rather than local folders. Strictly read-only: lists authorized
spaces or walks one chosen space's node tree (bounded by --max-nodes and
--max-depth) without bulk-downloading document bodies.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from collections import Counter
from datetime import datetime


def run_lark(exe: str, profile: str, extra_args: list[str]) -> dict:
    cmd = [exe]
    if profile:
        cmd += ["--profile", profile]
    cmd += extra_args + ["--format", "json"]
    proc = subprocess.run(cmd, capture_output=True)
    out = proc.stdout.decode("utf-8", errors="replace")
    err = proc.stderr.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(err.strip() or out.strip() or f"lark-cli exit {proc.returncode}")
    jstart = out.find("{")
    if jstart < 0:
        raise RuntimeError(f"Unexpected lark-cli output: {out[:200]}")
    return json.loads(out[jstart:])


def list_spaces(exe: str, profile: str, identity: str) -> list[dict]:
    data = run_lark(exe, profile, ["wiki", "spaces", "list", "--as", identity])
    d = data.get("data", {})
    return d.get("items") or d.get("spaces") or []


def list_nodes(exe: str, profile: str, identity: str, space_id: str, parent_token: str = "") -> list[dict]:
    args = [
        "wiki", "+node-list",
        "--as", identity,
        "--space-id", space_id,
        "--page-size", "50",
    ]
    if parent_token:
        args += ["--parent-node-token", parent_token]
    data = run_lark(exe, profile, args)
    d = data.get("data", {})
    return d.get("nodes") or d.get("items") or []


def audit_space(exe: str, profile: str, identity: str, space_id: str, max_nodes: int, max_depth: int) -> dict:
    nodes: list[dict] = []
    type_counts: Counter[str] = Counter()
    top_branches: Counter[str] = Counter()
    truncated = False

    def walk(parent_token: str, depth: int, top_title: str):
        nonlocal truncated
        if depth > max_depth or len(nodes) >= max_nodes:
            truncated = True
            return
        items = list_nodes(exe, profile, identity, space_id, parent_token)
        for item in items:
            if len(nodes) >= max_nodes:
                truncated = True
                return
            title = item.get("title") or "(无标题)"
            obj_type = item.get("obj_type") or "unknown"
            branch = title if depth == 1 else top_title
            type_counts[obj_type] += 1
            top_branches[branch] += 1
            nodes.append({
                "depth": depth,
                "title": title,
                "obj_type": obj_type,
                "node_token": item.get("node_token", ""),
                "has_child": bool(item.get("has_child")),
            })
            if item.get("has_child") and depth < max_depth:
                walk(item.get("node_token", ""), depth + 1, branch)

    walk("", 1, "")
    return {
        "audited_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "space_id": space_id,
        "profile": profile or "(default)",
        "total_nodes_scanned": len(nodes),
        "truncated": truncated,
        "obj_type_counts": dict(type_counts.most_common()),
        "top_branches": dict(top_branches.most_common(12)),
        "sample_tree": nodes[:40],
    }


def format_markdown(report: dict) -> str:
    out = [
        "# 飞书云端知识库只读体检画像",
        "",
        f"- **Space ID**：`{report['space_id']}`（Profile：`{report['profile']}`）",
        f"- **扫描时间**：{report['audited_at']}",
        f"- **已扫描节点数**：{report['total_nodes_scanned']}" + ("（已达上限截断）" if report["truncated"] else ""),
        "",
        "## 文档类型分布",
        "",
        "| 类型 | 数量 |",
        "| --- | --- |",
    ]
    for k, v in report["obj_type_counts"].items():
        out.append(f"| `{k}` | {v} |")
    out += ["", "## 一级目录体量排行", "", "| 一级节点 | 节点总数 |", "| --- | --- |"]
    for k, v in report["top_branches"].items():
        out.append(f"| {k} | {v} |")
    out += ["", "## 节点结构抽样（前 40 项）", ""]
    for n in report["sample_tree"]:
        indent = "  " * (n["depth"] - 1)
        out.append(f"{indent}- [{n['obj_type']}] {n['title']} (`{n['node_token']}`)")
    out.append("")
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only Feishu Wiki structure auditor via lark-cli.")
    parser.add_argument("--profile", default="", help="lark-cli profile (e.g. personal)")
    parser.add_argument("--as", dest="identity", default="user", choices=("user", "bot"))
    parser.add_argument("--list-spaces", action="store_true", help="List accessible Wiki spaces and exit")
    parser.add_argument("--space-id", default="", help="Specific Wiki space_id to audit (never scans all automatically)")
    parser.add_argument("--max-nodes", type=int, default=200, help="Maximum nodes to inspect (default: 200)")
    parser.add_argument("--max-depth", type=int, default=3, help="Maximum tree depth (default: 3)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    exe = shutil.which("lark-cli")
    if not exe:
        print("未检测到 lark-cli，请先安装并由本人扫码完成授权。", file=sys.stderr)
        return 1

    if args.list_spaces:
        spaces = list_spaces(exe, args.profile, args.identity)
        if args.format == "json":
            print(json.dumps(spaces, ensure_ascii=False, indent=2))
        else:
            print("# 可访问的飞书知识库空间（请选择一个 --space-id 再扫描）\n")
            print("| 空间名称 | space_id | 可见性 | 对外分享 |")
            print("| --- | --- | --- | --- |")
            for s in spaces:
                print(f"| {s.get('name','')} | `{s.get('space_id','')}` | {s.get('visibility','')} | {s.get('open_sharing','')} |")
        return 0

    if not args.space_id:
        print("请指定 --list-spaces 查看可选空间，或传入具体 --space-id 进行单空间只读体检。", file=sys.stderr)
        return 2

    report = audit_space(exe, args.profile, args.identity, args.space_id, args.max_nodes, args.max_depth)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
