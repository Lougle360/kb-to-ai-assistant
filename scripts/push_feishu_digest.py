#!/usr/bin/env python3
"""Safe Feishu digest / dashboard publisher via local lark-cli.

Designed for Mac mini + Codex + Feishu (or Windows/Linux) scheduled delivery.
Strictly scoped to writing an internal Feishu doc (create inside an authorized
folder OR overwrite a designated internal digest doc) and logging the outcome
to `资料索引/运行记录.md`. Never sends external client messages.

Requires `lark-cli` installed and already authenticated by the human owner.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def append_run_log(root: Path, task_name: str, status: str, output_ref: str, error: str = "无") -> None:
    log_file = root / "资料索引" / "运行记录.md"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    if not log_file.exists():
        log_file.write_text(
            "# 运行记录\n\n| 时间 | 任务 | 结果 | 输出 | 错误 |\n| --- | --- | --- | --- | --- |\n",
            encoding="utf-8",
        )
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    safe_err = error.replace("\n", " ").replace("|", "/")[:160] or "无"
    row = f"| {now} | {task_name} | {status} | {output_ref} | {safe_err} |\n"
    with log_file.open("a", encoding="utf-8") as fh:
        fh.write(row)


def build_command(exe: str, args: argparse.Namespace) -> list[str]:
    cmd = [exe]
    if args.profile:
        cmd += ["--profile", args.profile]
    if args.doc_token:
        cmd += [
            "docs", "+update",
            "--as", args.as_identity,
            "--doc", args.doc_token,
            "--command", "overwrite",
            "--doc-format", "markdown",
            "--content", "-",
            "--format", "json",
        ]
    else:
        cmd += [
            "docs", "+create",
            "--as", args.as_identity,
            "--parent-token", args.folder_token,
            "--doc-format", "markdown",
            "--title", args.title,
            "--content", "-",
            "--format", "json",
        ]
    return cmd


def main() -> int:
    parser = argparse.ArgumentParser(description="Push a local Markdown digest/dashboard to an internal Feishu doc.")
    parser.add_argument("--root", default=".", help="Workspace root for logging to 资料索引/运行记录.md")
    parser.add_argument("--file", required=True, help="Local Markdown file to push (e.g. 看板.md or 日报/2026-12-07.md)")
    parser.add_argument("--profile", default="", help="lark-cli profile name for tenant isolation (e.g. personal)")
    parser.add_argument("--as", dest="as_identity", default="user", choices=("user", "bot"))
    target_group = parser.add_mutually_exclusive_group(required=True)
    target_group.add_argument("--doc-token", help="Existing internal Feishu doc token to overwrite")
    target_group.add_argument("--folder-token", help="Target internal Feishu Drive folder token to create a new doc in")
    parser.add_argument("--title", default="", help="Document title when creating a new doc (defaults to file stem)")
    parser.add_argument("--task-name", default="飞书内部汇报同步", help="Task name recorded in 资料索引/运行记录.md")
    parser.add_argument("--dry-run", action="store_true", help="Print command & payload size without calling Feishu")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    root = Path(args.root)
    src = Path(args.file)
    if not src.is_absolute():
        src = root / src
    if not src.is_file():
        print(f"找不到待推送的本地文件：{src}", file=sys.stderr)
        return 1

    content = src.read_text(encoding="utf-8-sig")
    if not args.title:
        args.title = src.stem

    # Strip leading H1 when creating with --title to prevent duplicated titles
    lines = content.splitlines()
    if args.folder_token and lines and lines[0].startswith("# "):
        content = "\n".join(lines[1:]).lstrip("\n")

    exe = shutil.which("lark-cli")
    if not exe:
        msg = "未找到 lark-cli，请先安装并由本人完成扫码授权"
        if not args.dry_run:
            append_run_log(root, args.task_name, "失败", str(src.name), msg)
            print(msg, file=sys.stderr)
            return 1
        exe = "lark-cli"

    cmd = build_command(exe, args)
    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "command": cmd,
            "source_file": str(src),
            "payload_chars": len(content),
            "title": args.title,
        }, ensure_ascii=False, indent=2))
        return 0

    proc = subprocess.run(cmd, input=content.encode("utf-8"), capture_output=True)
    out = proc.stdout.decode("utf-8", errors="replace")
    err = proc.stderr.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        append_run_log(root, args.task_name, "失败", src.name, err or out)
        print(f"飞书同步失败：{err or out}", file=sys.stderr)
        return proc.returncode

    ref = args.doc_token or f"folder:{args.folder_token}/{args.title}"
    try:
        jstart = out.find("{")
        if jstart >= 0:
            data = json.loads(out[jstart:])
            doc = data.get("data", {}).get("document", {}) or data.get("data", {})
            ref = doc.get("url") or doc.get("doc_url") or ref
    except json.JSONDecodeError:
        pass

    append_run_log(root, args.task_name, "成功", ref, "无")
    print(f"飞书同步成功：{ref}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
