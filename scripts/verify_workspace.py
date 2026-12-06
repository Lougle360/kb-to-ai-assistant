#!/usr/bin/env python3
"""Pre-delivery quality & security verifier for generated AI assistant workspaces.

Read-only check designed for Stage 5 (Cold-Start Verification) and FDE go-live
acceptance. Pure Python standard library, zero third-party dependencies.

Checks performed:
1. Core structure & AGENTS.md line budget (<= 150 lines)
2. Cross-tool entry parity (CLAUDE.md pointer)
3. Relative Markdown links integrity (skips read-only reference archives)
4. Accidental plaintext secret / credential scan (never echoes secret values)
5. Syntax check on bundled Python helper scripts in scripts/
"""

from __future__ import annotations

import argparse
import json
import py_compile
import re
import sys
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv",
    "anli", "markdown", "转写", "归档",
}

CORE_FILES = [
    ("AGENTS.md", True),
    ("README.md", True),
    ("CLAUDE.md", False),
    ("全局/关于我.md", True),
    ("全局/待确认.md", True),
    ("规范/上下文使用规则.md", False),
]

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

SECRET_PATTERNS = [
    ("OpenAI/Anthropic Key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{20,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Explicit Secret Assignment", re.compile(r"(?i)\b(?:app_secret|client_secret|api_secret|password|passwd|access_token)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-./+=]{12,}")),
    ("Bearer Token", re.compile(r"\bBearer\s+[A-Za-z0-9_\-\.]{24,}\b")),
]


def iter_workspace_files(root: Path, suffix: str | None = None):
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel_parts = set(p.relative_to(root).parts[:-1])
        if rel_parts & SKIP_DIRS:
            continue
        if suffix and p.suffix.lower() != suffix:
            continue
        yield p


def verify(root: Path, max_agents_lines: int = 150) -> dict:
    findings: list[dict[str, str]] = []

    def add(level: str, area: str, message: str):
        findings.append({"level": level, "area": area, "message": message})

    # 1. Core files & AGENTS.md line count
    for rel, required in CORE_FILES:
        fp = root / rel
        if fp.exists():
            add("PASS", "structure", f"存在 `{rel}`")
        else:
            add("FAIL" if required else "WARN", "structure", f"缺少 `{rel}`")

    agents = root / "AGENTS.md"
    if agents.exists():
        lines = len(agents.read_text(encoding="utf-8-sig", errors="ignore").splitlines())
        if lines <= max_agents_lines:
            add("PASS", "agents_budget", f"`AGENTS.md` 共 {lines} 行（<= {max_agents_lines} 行上限）")
        else:
            add("WARN", "agents_budget", f"`AGENTS.md` 共 {lines} 行，超过 {max_agents_lines} 行建议上限，建议精简")

    # 2. Task directory & optional multi-agent sub-assistants check
    has_task_dir = any((root / d).is_dir() for d in ("事项", "工作"))
    if has_task_dir:
        add("PASS", "tasks", "检测到任务目录（`事项/` 或 `工作/`）")
    else:
        add("WARN", "tasks", "未检测到 `事项/` 或 `工作/` 任务目录")

    sub_root = root / "助理"
    if sub_root.is_dir():
        sub_dirs = sorted(p for p in sub_root.iterdir() if p.is_dir())
        if not sub_dirs:
            add("WARN", "multi_agent", "存在 `助理/` 目录但内部为空")
        else:
            missing_sub = []
            oversized_sub = []
            for sd in sub_dirs:
                sa = sd / "AGENTS.md"
                if not sa.exists():
                    missing_sub.append(sd.name)
                else:
                    slines = len(sa.read_text(encoding="utf-8-sig", errors="ignore").splitlines())
                    if slines > 120:
                        oversized_sub.append(f"{sd.name}({slines}行)")
            if missing_sub:
                add("FAIL", "multi_agent", f"以下专职子助理缺少独立 `AGENTS.md`：{', '.join(missing_sub)}")
            else:
                add("PASS", "multi_agent", f"检测到 {len(sub_dirs)} 个专职子助理，均具备独立 `AGENTS.md`")
            if oversized_sub:
                add("WARN", "multi_agent", f"专职子助理 `AGENTS.md` 偏长（建议 <=120 行）：{', '.join(oversized_sub)}")
            if (root / "共享总线").is_dir():
                add("PASS", "multi_agent", "已配置跨助理结论卡交接区 `共享总线/`")
            else:
                add("WARN", "multi_agent", "多助理架构建议配置 `共享总线/` 隔离原始数据并传递结论卡")

    # 3. Relative Markdown link integrity
    broken_links: list[str] = []
    md_count = 0
    for md_file in iter_workspace_files(root, ".md"):
        md_count += 1
        text = md_file.read_text(encoding="utf-8-sig", errors="ignore")
        # Strip fenced code blocks to avoid false positives in template examples
        cleaned = re.sub(r"```[\s\S]*?```", "", text)
        for m in LINK_RE.finditer(cleaned):
            href = m.group(1).strip()
            if not href or href.startswith(("http://", "https://", "mailto:", "#", "file://")):
                continue
            href_path = href.split("#", 1)[0]
            if not href_path or "{{" in href_path or "<" in href_path:
                continue
            target = (md_file.parent / href_path).resolve()
            if not target.exists():
                broken_links.append(f"`{md_file.relative_to(root)}` -> `{href}`")
    if broken_links:
        for b in broken_links[:20]:
            add("FAIL", "links", f"断链：{b}")
        if len(broken_links) > 20:
            add("FAIL", "links", f"另有 {len(broken_links) - 20} 处断链")
    else:
        add("PASS", "links", f"已检查 {md_count} 份核心 Markdown 文档，0 断链")

    # 4. Plaintext secret scan (never print matched values)
    secret_hits: list[str] = []
    for f in iter_workspace_files(root):
        if f.suffix.lower() not in (".md", ".txt", ".json", ".yaml", ".yml", ".py", ".ps1", ".sh", ".html", ".mdc", ".plist"):
            continue
        if f.name == "verify_workspace.py":
            continue
        try:
            lines = f.read_text(encoding="utf-8-sig", errors="ignore").splitlines()
        except OSError:
            continue
        for idx, line in enumerate(lines, start=1):
            for label, pat in SECRET_PATTERNS:
                if pat.search(line):
                    secret_hits.append(f"`{f.relative_to(root)}` 第 {idx} 行命中 `{label}`")
                    break
    if secret_hits:
        for hit in secret_hits[:20]:
            add("FAIL", "secrets", f"疑似明文凭据：{hit}（请立即移除，严禁入库）")
    else:
        add("PASS", "secrets", "未发现疑似明文密码、API Key、Token 或私钥")

    # 5. Python scripts syntax check
    scripts_dir = root / "scripts"
    py_files = sorted(scripts_dir.glob("*.py")) if scripts_dir.is_dir() else []
    bad_py = []
    for pyf in py_files:
        try:
            py_compile.compile(str(pyf), doraise=True)
        except py_compile.PyCompileError as exc:
            bad_py.append(f"`{pyf.relative_to(root)}`: {exc.msg}")
    if bad_py:
        for bp in bad_py:
            add("FAIL", "scripts", f"Python 语法错误：{bp}")
    elif py_files:
        add("PASS", "scripts", f"`scripts/` 下 {len(py_files)} 个 Python 脚本语法检查全部通过")

    counts = {
        "PASS": sum(1 for x in findings if x["level"] == "PASS"),
        "WARN": sum(1 for x in findings if x["level"] == "WARN"),
        "FAIL": sum(1 for x in findings if x["level"] == "FAIL"),
    }
    return {
        "root": str(root.resolve()),
        "summary": counts,
        "ok": counts["FAIL"] == 0,
        "findings": findings,
    }


def format_markdown(report: dict) -> str:
    s = report["summary"]
    verdict = "通过 (PASS)" if report["ok"] else "未通过 (FAIL)"
    out = [
        f"# 工作区交付前体检报告 — {verdict}",
        "",
        f"- **检测目录**：`{report['root']}`",
        f"- **汇总**：PASS `{s['PASS']}` | WARN `{s['WARN']}` | FAIL `{s['FAIL']}`",
        "",
        "| 级别 | 检查项 | 结果说明 |",
        "| --- | --- | --- |",
    ]
    for item in report["findings"]:
        out.append(f"| {item['level']} | {item['area']} | {item['message']} |")
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify an AI assistant workspace before delivery.")
    parser.add_argument("root", nargs="?", default=".", help="Workspace root path (default: current directory)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--max-agents-lines", type=int, default=150)
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    root = Path(args.root)
    if not root.is_dir():
        print(f"找不到工作区目录：{root}", file=sys.stderr)
        return 1

    report = verify(root, args.max_agents_lines)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
