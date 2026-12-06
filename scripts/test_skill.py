#!/usr/bin/env python3
"""Automated regression test suite for kb-to-ai-assistant skill repository.

Runs with pure Python standard library (zero external dependencies):
1. Checks all internal relative Markdown links inside the skill repo
2. Compiles every script in scripts/
3. Tests audit_kb.py on a synthetic vault (verifies AI asset audit & mcp.json secret safety)
4. Tests check_reminders.py & build_dashboard.py (--format both) on both 事项/ and 工作/ layouts
5. Tests verify_workspace.py PASS on clean workspace and FAIL (without echoing secrets) on dirty workspace
6. Tests push_feishu_digest.py --dry-run and audit_feishu_wiki.py --help
"""

from __future__ import annotations

import json
import py_compile
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def run_py(script_name: str, args: list[str], expect_ok: bool = True) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name)] + args
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if expect_ok and proc.returncode != 0:
        raise AssertionError(f"{script_name} failed (rc={proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
    return proc


def test_repo_links_and_syntax() -> None:
    for pyf in sorted(SCRIPTS_DIR.glob("*.py")):
        py_compile.compile(str(pyf), doraise=True)

    md_files = list(SKILL_ROOT.glob("*.md")) + list((SKILL_ROOT / "references").glob("*.md"))
    broken = []
    for mdf in md_files:
        cleaned = re.sub(r"```[\s\S]*?```", "", mdf.read_text(encoding="utf-8"))
        for m in LINK_RE.finditer(cleaned):
            href = m.group(1).strip()
            if not href or href.startswith(("http://", "https://", "#")) or "{{" in href or "<" in href:
                continue
            target = (mdf.parent / href.split("#", 1)[0]).resolve()
            if not target.exists():
                broken.append(f"{mdf.relative_to(SKILL_ROOT)} -> {href}")
    if broken:
        raise AssertionError("Broken links in skill repo:\n" + "\n".join(broken))
    print(f"[PASS] Repo syntax & links ({len(md_files)} docs checked, 0 broken)")


def test_audit_kb_and_secret_safety() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "notes").mkdir()
        (root / "notes" / "sop.md").write_text("# 流程\n内容\n", encoding="utf-8")
        (root / ".cursor").mkdir()
        fake_secret = "SECRET_SHOULD_NEVER_APPEAR_998877"
        (root / ".cursor" / "mcp.json").write_text(json.dumps({"token": fake_secret}), encoding="utf-8")
        proc = run_py("audit_kb.py", [str(root), "--format", "json"])
        assert fake_secret not in proc.stdout, "mcp.json secret leaked into audit_kb output!"
        data = json.loads(proc.stdout)
        assert data["summary"]["total_files"] >= 1
        assert len(data.get("existing_ai_assets", [])) >= 1
    print("[PASS] audit_kb.py AI asset discovery & mcp.json zero-leak check")


def test_dashboard_and_verifier() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        (ws / "AGENTS.md").write_text("# AGENTS\n路由见 [README](README.md)\n", encoding="utf-8")
        (ws / "CLAUDE.md").write_text("# CLAUDE\nRead AGENTS.md\n", encoding="utf-8")
        (ws / "README.md").write_text("# 测试项目工作区\n", encoding="utf-8")
        (ws / "全局").mkdir()
        (ws / "全局" / "关于我.md").write_text("# 关于我\n已确认信息\n", encoding="utf-8")
        (ws / "全局" / "待确认.md").write_text("# 待确认\n- [ ] 确认下周客户演示时间\n", encoding="utf-8")
        (ws / "规范").mkdir()
        (ws / "规范" / "上下文使用规则.md").write_text("# 规则\n", encoding="utf-8")
        (ws / "规范" / "提醒台账.md").write_text(
            "# 提醒台账\n\n| 事项 | 到期日 | 提前天数 | 周期 | 状态 | 来源 |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| 服务器续费 | 2026-12-10 | 14 | 每年 | 进行中 | 合同 |\n"
            "| 逾期测试项 | 2026-12-01 | 7 | 一次 | 进行中 | 测试 |\n",
            encoding="utf-8",
        )
        # Test compatibility with 工作/ directory (not only 事项/)
        (ws / "工作" / "客户A项目").mkdir(parents=True)
        (ws / "工作" / "客户A项目" / "README.md").write_text(
            "# 客户A\n\n**当前状态**：进行中\n\n## 下一步\n1. 完成老板交接培训\n",
            encoding="utf-8",
        )
        (ws / "工作" / "客户A项目" / "动态.md").write_text("## 2026-12-06 确认方案\n", encoding="utf-8")

        # 1. Dashboard Markdown + HTML
        run_py("build_dashboard.py", ["--root", str(ws), "--format", "both", "--today", "2026-12-06"])
        md_text = (ws / "看板.md").read_text(encoding="utf-8")
        html_text = (ws / "看板.html").read_text(encoding="utf-8")
        assert "客户A项目" in md_text and "完成老板交接培训" in md_text
        assert "服务器续费" in html_text and "已逾期 5 天" in html_text
        assert "确认下周客户演示时间" in html_text

        # 2. Clean workspace passes verify_workspace.py
        v_ok = run_py("verify_workspace.py", [str(ws), "--format", "json"])
        v_data = json.loads(v_ok.stdout)
        assert v_data["ok"] is True and v_data["summary"]["FAIL"] == 0

        # 3. Push digest dry-run
        dry = run_py("push_feishu_digest.py", [
            "--root", str(ws), "--file", "看板.md",
            "--folder-token", "fld_test_123", "--dry-run",
        ])
        dry_data = json.loads(dry.stdout)
        assert dry_data["dry_run"] is True and dry_data["payload_chars"] > 20

        # 4. Dirty workspace (broken link + fake token) must FAIL and never echo the token
        fake_tok = "ghp_1234567890ABCDEFGHIJKLMNOPQRSTUV"
        (ws / "全局" / "bad.md").write_text(
            f"[坏链接](不存在.md)\ntoken = {fake_tok}\n",
            encoding="utf-8",
        )
        v_bad = run_py("verify_workspace.py", [str(ws), "--format", "json"], expect_ok=False)
        assert v_bad.returncode == 1, "Dirty workspace should return exit code 1"
        assert fake_tok not in v_bad.stdout, "verify_workspace.py must never echo plaintext secrets!"
        bad_data = json.loads(v_bad.stdout)
        areas = {f["area"] for f in bad_data["findings"] if f["level"] == "FAIL"}
        assert "links" in areas and "secrets" in areas

    print("[PASS] build_dashboard (MD+HTML, 工作/ compat), verify_workspace (clean+dirty), push_feishu_digest --dry-run")


def test_feishu_auditor_cli() -> None:
    run_py("audit_feishu_wiki.py", ["--help"])
    print("[PASS] audit_feishu_wiki.py CLI interface")


def test_multi_domain_triage_and_orchestration() -> None:
    with tempfile.TemporaryDirectory() as td:
        kb = Path(td) / "company_kb"
        # 1. Finance domain (CSV ledgers)
        (kb / "财务数据").mkdir(parents=True)
        for m in ("2026-09", "2026-10", "2026-11"):
            (kb / "财务数据" / f"成本流水_{m}.csv").write_text("日期,项目,金额\n2026-11-01,A,1200\n", encoding="utf-8")
        # 2. Product domain (Markdown specs)
        (kb / "产品知识").mkdir(parents=True)
        for p in ("A系列规格.md", "B系列规格.md", "产品FAQ.md"):
            (kb / "产品知识" / p).write_text(f"# {p}\n核心参数与卖点说明\n", encoding="utf-8")
        # 3. Marketing domain (Copywriting library)
        (kb / "营销文案库").mkdir(parents=True)
        for c in ("小红书爆款1.md", "公众号推文2.md", "活动话术3.md"):
            (kb / "营销文案库" / c).write_text(f"# {c}\n品牌推广文案示例\n", encoding="utf-8")
        # 4. Messy mixed folder needing triage
        (kb / "杂项待整理").mkdir(parents=True)
        (kb / "杂项待整理" / "随手记.md").write_text("零散想法\n", encoding="utf-8")
        (kb / "杂项待整理" / "临时表.csv").write_text("a,b\n1,2\n", encoding="utf-8")
        (kb / "杂项待整理" / "截图.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        # 5. Small shared reference folder (should NOT get its own assistant)
        (kb / "公司公共制度").mkdir(parents=True)
        (kb / "公司公共制度" / "公司简介.md").write_text("# 公司简介\n", encoding="utf-8")

        proc = run_py("audit_kb.py", [str(kb), "--format", "json"])
        data = json.loads(proc.stdout)
        orch = data["orchestration_hint"]
        assert orch["multi_agent_candidate"] is True, f"Expected multi_agent_candidate=True, got {orch}"
        assert "杂项待整理" in orch["mixed_areas_needing_triage"], f"Expected 杂项待整理 flagged: {orch}"
        by_area = {a["area"]: a for a in data["area_profiles"]}
        assert "共享只读" in by_area["公司公共制度"]["planning_hint"]
        assert "分类整理" in by_area["杂项待整理"]["planning_hint"]

        # Verify a generated 1-supervisor + 3-specialist workspace passes verify_workspace.py
        ws = Path(td) / "ws"
        ws.mkdir()
        (ws / "AGENTS.md").write_text("# 超级总控\n", encoding="utf-8")
        (ws / "CLAUDE.md").write_text("# CLAUDE\n", encoding="utf-8")
        (ws / "README.md").write_text("# 总工作区\n", encoding="utf-8")
        (ws / "全局").mkdir(parents=True)
        (ws / "全局" / "关于我.md").write_text("# 关于我\n", encoding="utf-8")
        (ws / "全局" / "待确认.md").write_text("# 待确认\n", encoding="utf-8")
        (ws / "规范").mkdir()
        (ws / "规范" / "上下文使用规则.md").write_text("# 规则\n", encoding="utf-8")
        (ws / "事项").mkdir()
        (ws / "共享总线").mkdir()
        for role in ("财务助理", "产品助理", "营销助理"):
            (ws / "助理" / role).mkdir(parents=True)
            (ws / "助理" / role / "AGENTS.md").write_text(f"# {role}\n", encoding="utf-8")
        v_ok = run_py("verify_workspace.py", [str(ws), "--format", "json"])
        v_data = json.loads(v_ok.stdout)
        assert v_data["ok"] is True
        ma_msgs = [f["message"] for f in v_data["findings"] if f["area"] == "multi_agent"]
        assert any("3 个专职子助理" in m for m in ma_msgs)

    print("[PASS] Multi-domain 5-folder triage (finance/product/marketing/mixed/common) & supervisor verification")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    test_repo_links_and_syntax()
    test_audit_kb_and_secret_safety()
    test_dashboard_and_verifier()
    test_feishu_auditor_cli()
    test_multi_domain_triage_and_orchestration()
    print("\nALL SKILL TESTS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
