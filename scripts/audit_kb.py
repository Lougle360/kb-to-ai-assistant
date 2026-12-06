#!/usr/bin/env python3
"""Read-only knowledge base auditor for the kb-to-ai-assistant skill.

Scans a directory without modifying anything and reports its structure,
six data modalities and the cross-cutting needs that can be detected from files:

Modalities: knowledge docs, tabular ledgers, noisy time-series logs,
high-stakes evidence, entity archives, code repositories.
Cross-cutting needs: non-text preprocessing (OCR / transcription / format
conversion), forward-looking reminders, recurring incremental imports.
Shared multi-user use cannot be detected from files; ask it in the interview.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

NOISE_DIRS = {
    ".git",
    ".svn",
    ".hg",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    ".trash",
    "_source",
    ".DS_Store",
    "dist",
    "build",
}

AI_CONFIG_DIRS = {".cursor", ".claude", ".codex", ".agents"}
AI_RULE_FILES = {"agents.md", "claude.md", "gemini.md", ".cursorrules", ".windsurfrules"}
OBSIDIAN_DIR = ".obsidian"

TEXT_EXTS = {".md", ".markdown", ".txt", ".mdx", ".org", ".rst"}
TABLE_EXTS = {".csv", ".tsv", ".xlsx", ".xls"}
OFFICE_EXTS = {".docx", ".doc", ".pptx", ".ppt"}
PDF_EXTS = {".pdf"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".heic", ".bmp", ".tif", ".tiff"}
AV_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".mp3", ".wav", ".m4a", ".aac", ".flac", ".amr", ".silk"}
CODE_EXTS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".vue", ".go", ".rs", ".java", ".kt",
    ".swift", ".cs", ".cpp", ".cc", ".c", ".h", ".php", ".rb", ".dart", ".sh", ".ps1",
}
CODE_MARKERS = {
    "package.json", "pyproject.toml", "requirements.txt", "cargo.toml", "go.mod",
    "pom.xml", "build.gradle", "composer.json", "gemfile", "makefile", "dockerfile",
}
EMBED_DIR_NAMES = {
    "assets", "asset", "images", "image", "img", "imgs", "attachments", "attachment",
    "附件", "图片", "media", "static", "public",
}

HEADING_RE = re.compile(r"^(#{1,3})\s+(.+)$")
MD_TABLE_ROW_RE = re.compile(r"^\s*\|.+\|\s*$")
TIMESTAMP_LINE_RE = re.compile(r"\b20\d{2}[-/.年]\d{1,2}[-/.月]\d{1,2}(?:[日\sT]+\d{1,2}:\d{2})?")
SPEAKER_LINE_RE = re.compile(
    r"^(?:20\d{2}[-/.年]\d{1,2}[-/.月]\d{1,2}[日\sT]+\d{1,2}:\d{2}(?::\d{2})?\s+)?[\u4e00-\u9fffA-Za-z0-9_（）()·\-]{1,18}[:：]\s*\S+"
)
FIELD_RE = re.compile(r"^(?:[-*]\s*)?\**[\u4e00-\u9fffA-Za-z][\u4e00-\u9fffA-Za-z _/（）()]{0,15}\**\s*[:：]\s*\S")
FULL_DATE_RE = re.compile(r"(20\d{2})[-/.年](\d{1,2})[-/.月](\d{1,2})")
NAME_DATE_TOKEN_RE = re.compile(r"(?:19|20)\d{2}(?:[-_.年]?(?:0[1-9]|1[0-2]|[1-9])(?=\D|$))?")

LEDGER_FILE_KEYWORDS = ("支付宝", "微信账单", "账单", "收支", "流水", "交割单", "报价单", "订单", "台账")
LEDGER_KEYWORDS = (
    "支付宝", "微信账单", "账单", "收支", "转账", "交易时间", "交易对方",
    "金额", "支出", "收入", "余额", "交割单", "报价单", "订单号", "退款", "流水",
)
TIMESERIES_KEYWORDS = (
    "聊天记录", "群聊", "妙记", "会议纪要", "会议记录",
    "逐字稿", "发言人", "邮件往来", "对话记录", "transcript",
)
HIGH_STAKES_KEYWORDS = (
    "体检报告", "体检", "病历", "用药", "过敏史", "检验报告",
    "保单", "理赔", "免责条款", "被保险人",
    "合同", "甲方", "乙方", "违约责任", "身份证", "银行卡",
)
REMINDER_KEYWORDS = (
    "到期", "有效期", "过期", "续费", "续保", "年检", "年审", "保养", "复诊", "复查",
    "还款", "缴费", "截止", "deadline", "生日", "纪念日", "保修",
)

LIGHT_SCAN_LIMIT = 800


def human_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.1f} GB"


def inspect_text_file(path: Path, max_lines: int = 250) -> dict[str, Any]:
    headings: list[str] = []
    table_rows = 0
    timestamp_hits = 0
    speaker_hits = 0
    ledger_hits = 0
    ts_hits = 0
    hs_hits = 0

    path_lower = path.as_posix().lower()
    ledger_file_hit = any(kw in path_lower for kw in LEDGER_FILE_KEYWORDS)
    if ledger_file_hit:
        ledger_hits += 3
    for kw in TIMESERIES_KEYWORDS:
        if kw in path_lower:
            ts_hits += 2
    for kw in HIGH_STAKES_KEYWORDS:
        if kw in path_lower:
            hs_hits += 2

    try:
        with path.open("r", encoding="utf-8-sig", errors="ignore") as f:
            in_code = False
            for idx, line in enumerate(f):
                if idx >= max_lines:
                    break
                stripped = line.strip()
                if stripped.startswith("```"):
                    in_code = not in_code
                    continue
                if in_code:
                    continue
                if len(headings) < 8:
                    m = HEADING_RE.match(stripped)
                    if m:
                        headings.append(f"{m.group(1)} {m.group(2).strip()[:80]}")
                if MD_TABLE_ROW_RE.match(stripped):
                    table_rows += 1
                else:
                    if TIMESTAMP_LINE_RE.search(stripped):
                        timestamp_hits += 1
                    if SPEAKER_LINE_RE.match(stripped):
                        speaker_hits += 1
                low = stripped.lower()
                ledger_hits += sum(1 for kw in LEDGER_KEYWORDS if kw in low)
                ts_hits += sum(1 for kw in TIMESERIES_KEYWORDS if kw in low)
                hs_hits += sum(1 for kw in HIGH_STAKES_KEYWORDS if kw in low)
    except OSError:
        pass

    return {
        "headings": headings,
        "table_rows": table_rows,
        "ledger_file_hit": ledger_file_hit,
        "timestamp_hits": timestamp_hits,
        "speaker_hits": speaker_hits,
        "ledger_hits": ledger_hits,
        "timeseries_hits": ts_hits,
        "high_stakes_hits": hs_hits,
    }


def light_scan(path: Path, today: date, max_lines: int = 60) -> dict[str, int]:
    field_lines = 0
    reminder_hits = 0
    future_dates = 0
    horizon = today + timedelta(days=3650)
    try:
        with path.open("r", encoding="utf-8-sig", errors="ignore") as f:
            for idx, line in enumerate(f):
                if idx >= max_lines:
                    break
                s = line.strip()
                if not s:
                    continue
                if "://" not in s and FIELD_RE.match(s):
                    field_lines += 1
                low = s.lower()
                reminder_hits += sum(1 for kw in REMINDER_KEYWORDS if kw in low)
                for m in FULL_DATE_RE.finditer(s):
                    try:
                        d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                    except ValueError:
                        continue
                    if today < d <= horizon:
                        future_dates += 1
    except OSError:
        pass
    return {"field_lines": field_lines, "reminder_hits": reminder_hits, "future_dates": future_dates}


def inspect_csv_headers(path: Path) -> dict[str, Any] | None:
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            with path.open("r", encoding=enc, newline="") as f:
                reader = csv.reader(f)
                header: list[str] = []
                total_rows = 0
                for row in reader:
                    total_rows += 1
                    if not header and len([c for c in row if c.strip()]) >= 3:
                        header = [c.strip()[:30] for c in row[:12]]
                    if total_rows > 50000:
                        break
                return {"encoding": enc, "approx_rows": total_rows, "columns_sample": header}
        except (UnicodeDecodeError, OSError, csv.Error):
            continue
    return None


def inspect_ai_config_dir(config_dir: Path, root: Path, assets: dict[str, list[str]]) -> None:
    """Lightly inventory existing AI rules, skills, and MCP config paths without reading secrets."""
    try:
        for dirpath, dirnames, filenames in os.walk(config_dir):
            dirnames[:] = sorted(d for d in dirnames if d not in NOISE_DIRS)
            cur = Path(dirpath)
            rel_parts = {p.lower() for p in cur.relative_to(config_dir).parts}
            for fname in sorted(filenames):
                fpath = cur / fname
                rel_path = fpath.relative_to(root).as_posix()
                low = fname.lower()
                if low == "skill.md" and "skills" in rel_parts:
                    assets["skills"].append(rel_path)
                elif low == "mcp.json":
                    assets["mcp_configs"].append(rel_path)
                elif low.endswith((".md", ".mdc")) and ({"rules", "commands", "agents"} & rel_parts):
                    assets["rules"].append(rel_path)
    except OSError:
        pass


def scan_knowledge_base(root: Path, max_samples: int = 12, large_kb_threshold: int = 100) -> dict[str, Any]:
    if not root.exists():
        raise FileNotFoundError(f"Path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {root}")

    today = date.today()
    ext_counts: Counter[str] = Counter()
    top_bucket_stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "files": 0,
            "md_files": 0,
            "tabular_files": 0,
            "media_files": 0,
            "code_files": 0,
            "bytes": 0,
            "exts": Counter(),
            "domain_signals": Counter(),
        }
    )
    skipped_noise: Counter[str] = Counter()
    all_files: list[dict[str, Any]] = []
    md_files: list[dict[str, Any]] = []
    csv_files: list[dict[str, Any]] = []
    large_text_files: list[dict[str, Any]] = []
    md_by_dir: dict[str, list[dict[str, Any]]] = defaultdict(list)
    dated_tokens_by_dir: dict[str, set[str]] = defaultdict(set)
    standalone_image_samples: list[str] = []
    av_samples: list[str] = []
    pdf_samples: list[str] = []
    office_samples: list[str] = []
    code_markers: list[str] = []
    media_counts = Counter()
    code_file_count = 0
    git_dirs = 0
    total_files = 0
    total_bytes = 0
    max_depth = 0
    existing_assistant_files: list[str] = []
    assistant_markers = {"agents.md", "claude.md", "gemini.md", "readme.md"}
    existing_ai_assets: dict[str, list[str]] = {
        "instructions": [],
        "rules": [],
        "skills": [],
        "mcp_configs": [],
        "obsidian_vaults": [],
    }

    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root)
        depth = 0 if rel_dir == Path(".") else len(rel_dir.parts)
        max_depth = max(max_depth, depth)

        if ".git" in dirnames:
            git_dirs += 1
        kept_dirs = []
        for d in sorted(dirnames):
            if d in AI_CONFIG_DIRS:
                inspect_ai_config_dir(Path(dirpath) / d, root, existing_ai_assets)
                skipped_noise[d] += 1
            elif d == OBSIDIAN_DIR:
                vault_rel = (Path(dirpath) / d).relative_to(root).as_posix()
                existing_ai_assets["obsidian_vaults"].append(vault_rel)
                skipped_noise[d] += 1
            elif d in NOISE_DIRS or d.startswith("."):
                skipped_noise[d] += 1
            else:
                kept_dirs.append(d)
        dirnames[:] = kept_dirs

        bucket = "(root)" if rel_dir == Path(".") else rel_dir.parts[0]
        rel_dir_key = rel_dir.as_posix()
        embedded_dir = bool({p.lower() for p in rel_dir.parts} & EMBED_DIR_NAMES)

        for fname in filenames:
            lower_name = fname.lower()
            if lower_name in {".cursorrules", ".windsurfrules"}:
                rel_rule = (Path(dirpath) / fname).relative_to(root).as_posix()
                existing_ai_assets["instructions"].append(rel_rule)
                continue
            if fname.startswith(".") or fname.endswith(".tmp"):
                continue
            fpath = Path(dirpath) / fname
            rel_path = fpath.relative_to(root).as_posix()
            try:
                st = fpath.stat()
            except OSError:
                continue

            ext = fpath.suffix.lower() or "(no_ext)"
            size = st.st_size
            mtime = st.st_mtime

            total_files += 1
            total_bytes += size
            ext_counts[ext] += 1
            bstat = top_bucket_stats[bucket]
            bstat["files"] += 1
            bstat["bytes"] += size
            bstat["exts"][ext] += 1
            if ext in TABLE_EXTS:
                bstat["tabular_files"] += 1
            elif ext in IMAGE_EXTS or ext in PDF_EXTS or ext in OFFICE_EXTS or ext in AV_EXTS:
                bstat["media_files"] += 1
            if ext in CODE_EXTS:
                bstat["code_files"] += 1
            lower_rel = rel_path.lower()
            if any(k in lower_rel for k in ("财务", "账单", "流水", "发票", "报销", "成本", "毛利", "finance", "ledger", "billing")):
                bstat["domain_signals"]["财务/数值流水"] += 1
            if any(k in lower_rel for k in ("产品", "规格", "参数", "功能", "手册", "faq", "prd", "product", "spec")):
                bstat["domain_signals"]["产品/知识库"] += 1
            if any(k in lower_rel for k in ("营销", "文案", "推广", "小红书", "公众号", "脚本", "内容", "marketing", "copy")):
                bstat["domain_signals"]["营销/内容创作"] += 1
            if any(k in lower_rel for k in ("客户", "crm", "销售", "商机", "跟进", "client", "customer")):
                bstat["domain_signals"]["客户/实体档案"] += 1
            if any(k in lower_rel for k in ("聊天", "会议", "纪要", "群聊", "chat", "meeting")):
                bstat["domain_signals"]["聊天/会议时序"] += 1
            if any(k in lower_rel for k in ("合同", "法务", "合规", "体检", "保单", "contract", "legal")):
                bstat["domain_signals"]["合同/高严谨证据"] += 1
            if any(k in lower_rel for k in ("公共", "通用", "制度", "归档", "历史", "备份", "archive", "common", "misc", "杂项", "待整理")):
                bstat["domain_signals"]["公共/杂项/归档"] += 1

            if depth == 0 and lower_name in assistant_markers:
                existing_assistant_files.append(rel_path)
            if lower_name in AI_RULE_FILES:
                existing_ai_assets["instructions"].append(rel_path)
            if lower_name in CODE_MARKERS or lower_name.endswith((".sln", ".csproj")):
                code_markers.append(rel_path)
            if ext in CODE_EXTS:
                code_file_count += 1

            if ext in IMAGE_EXTS:
                if embedded_dir:
                    media_counts["embedded_images"] += 1
                else:
                    media_counts["standalone_images"] += 1
                    if len(standalone_image_samples) < 5:
                        standalone_image_samples.append(rel_path)
            elif ext in AV_EXTS:
                media_counts["embedded_av" if embedded_dir else "standalone_av"] += 1
                if not embedded_dir and len(av_samples) < 5:
                    av_samples.append(rel_path)
            elif ext in PDF_EXTS:
                media_counts["pdf"] += 1
                if len(pdf_samples) < 5:
                    pdf_samples.append(rel_path)
            elif ext in OFFICE_EXTS:
                media_counts["office"] += 1
                if len(office_samples) < 5:
                    office_samples.append(rel_path)

            if ext in TEXT_EXTS | TABLE_EXTS | PDF_EXTS | OFFICE_EXTS | IMAGE_EXTS:
                for token in NAME_DATE_TOKEN_RE.findall(fpath.stem):
                    dated_tokens_by_dir[rel_dir_key].add(token)

            record = {
                "path": rel_path,
                "size": size,
                "mtime": mtime,
                "mtime_iso": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M"),
                "ext": ext,
            }
            all_files.append(record)

            if ext in TEXT_EXTS:
                top_bucket_stats[bucket]["md_files"] += 1
                md_files.append(record)
                md_by_dir[rel_dir_key].append(record)
                if size >= large_kb_threshold * 1024:
                    large_text_files.append(record)
            elif ext == ".csv":
                csv_files.append(record)

    recent_files = sorted(all_files, key=lambda x: x["mtime"], reverse=True)[:10]
    priority_md = sorted(
        md_files,
        key=lambda x: (
            0 if "readme" in x["path"].lower() or "index" in x["path"].lower() else 1,
            -x["mtime"],
            -x["size"],
        ),
    )

    evidence = {
        "tabular_ledger": {"score": 0, "signals": []},
        "timeseries_logs": {"score": 0, "signals": []},
        "high_stakes_evidence": {"score": 0, "signals": []},
    }

    def add_signal(key: str, points: int, text: str) -> None:
        evidence[key]["score"] += points
        if len(evidence[key]["signals"]) < 5:
            evidence[key]["signals"].append(text)

    sampled_md = []
    for idx, item in enumerate(priority_md[: max(max_samples, 30)]):
        sig = inspect_text_file(root / item["path"])
        if (sig["table_rows"] >= 10 and sig["ledger_hits"] >= 3) or (sig["ledger_file_hit"] and sig["table_rows"] >= 5):
            add_signal("tabular_ledger", 3, f"`{item['path']}` (table_rows={sig['table_rows']}, ledger_kw={sig['ledger_hits']})")
        if (
            (sig["timestamp_hits"] >= 6 and sig["speaker_hits"] >= 4)
            or sig["timestamp_hits"] >= 12
            or (sig["speaker_hits"] >= 15 and sig["timeseries_hits"] >= 3)
        ):
            add_signal("timeseries_logs", 3, f"`{item['path']}` (timestamps={sig['timestamp_hits']}, speakers={sig['speaker_hits']})")
        if sig["high_stakes_hits"] >= 8:
            add_signal("high_stakes_evidence", 2, f"`{item['path']}` (sensitive_kw={sig['high_stakes_hits']})")
        if idx < max_samples:
            sampled_md.append(
                {"path": item["path"], "size": human_size(item["size"]), "mtime": item["mtime_iso"], "headings": sig["headings"]}
            )

    light: dict[str, dict[str, int]] = {}
    for item in sorted(md_files, key=lambda x: x["path"])[:LIGHT_SCAN_LIMIT]:
        light[item["path"]] = light_scan(root / item["path"], today)

    entity_dirs = []
    for dir_key, recs in md_by_dir.items():
        cards = [r for r in recs if r["size"] < 12 * 1024 and light.get(r["path"], {}).get("field_lines", 0) >= 4]
        if len(cards) >= 6:
            entity_dirs.append({"dir": dir_key or "(root)", "card_like_files": len(cards), "md_files": len(recs)})
    entity_dirs.sort(key=lambda x: x["card_like_files"], reverse=True)

    reminder_files = [
        {"path": p, "reminder_kw": v["reminder_hits"], "future_dates": v["future_dates"]}
        for p, v in light.items()
        if v["reminder_hits"] >= 2 or (v["reminder_hits"] >= 1 and v["future_dates"] >= 1)
    ]
    reminder_files.sort(key=lambda x: (x["future_dates"], x["reminder_kw"]), reverse=True)

    periodic_dirs = [
        {"dir": d or "(root)", "date_tokens": sorted(tokens)[:8], "count": len(tokens)}
        for d, tokens in dated_tokens_by_dir.items()
        if len(tokens) >= 3
    ]
    periodic_dirs.sort(key=lambda x: x["count"], reverse=True)

    csv_profiles = []
    for item in csv_files[:8]:
        info = inspect_csv_headers(root / item["path"])
        if info:
            evidence["tabular_ledger"]["score"] += 3
            csv_profiles.append({"path": item["path"], **info})

    def confidence(score: int, high_at: int) -> str:
        return "high" if score >= high_at else "medium"

    detected_modalities = []
    if md_files:
        detected_modalities.append({
            "modality": "知识文档型 (Knowledge Docs)",
            "confidence": "high",
            "recommended_mechanism": "AGENTS.md 路由地图 + 确认/待确认分离 + 标准沉淀",
        })
    if evidence["tabular_ledger"]["score"] >= 2 or ext_counts[".xlsx"] + ext_counts[".xls"] > 0:
        detected_modalities.append({
            "modality": "数值流水型 (Tabular & Ledgers)",
            "confidence": confidence(evidence["tabular_ledger"]["score"], 4),
            "recommended_mechanism": "必配本地 Python 计算脚本 + 分类与计算口径.md，严禁 AI 心算",
            "signals": evidence["tabular_ledger"]["signals"],
        })
    if evidence["timeseries_logs"]["score"] >= 2:
        detected_modalities.append({
            "modality": "高噪音时序流型 (Noisy Time-Series Logs)",
            "confidence": confidence(evidence["timeseries_logs"]["score"], 4),
            "recommended_mechanism": "切片索引 + 预过滤脚本 + 权威口径与最新覆盖规则",
            "signals": evidence["timeseries_logs"]["signals"],
        })
    if evidence["high_stakes_evidence"]["score"] >= 2:
        detected_modalities.append({
            "modality": "高严谨证据与红线型 (High-Stakes Evidence)",
            "confidence": confidence(evidence["high_stakes_evidence"]["score"], 4),
            "recommended_mechanism": "强制原件出处/条款引用 + 缺据拒答 + 隐私隔离与非专业诊断红线",
            "signals": evidence["high_stakes_evidence"]["signals"],
        })
    if entity_dirs:
        detected_modalities.append({
            "modality": "实体档案型 (Entity Archives)",
            "confidence": "high" if entity_dirs[0]["card_like_files"] >= 12 else "medium",
            "recommended_mechanism": "一个对象一张卡 + 类型索引 + 关系与最近互动字段",
            "signals": [f"`{e['dir']}` ({e['card_like_files']}/{e['md_files']} card-like files)" for e in entity_dirs[:3]],
        })
    is_code = git_dirs > 0 or bool(code_markers) or code_file_count >= 15
    if is_code:
        code_signals = []
        if git_dirs:
            code_signals.append(f"git repositories: {git_dirs}")
        if code_markers:
            code_signals.append("markers: " + ", ".join(f"`{m}`" for m in code_markers[:5]))
        code_signals.append(f"code files: {code_file_count}")
        detected_modalities.append({
            "modality": "代码工程型 (Code Repository)",
            "confidence": "high" if code_markers and code_file_count >= 5 else "medium",
            "recommended_mechanism": "沿用仓库已有约定，追加而非覆盖 AGENTS.md + 决策记录 + 开发进度接续",
            "signals": code_signals,
        })

    cross_cutting = []
    pre_items = []
    if media_counts["standalone_images"]:
        pre_items.append(f"standalone images: {media_counts['standalone_images']} (e.g. " + ", ".join(f"`{p}`" for p in standalone_image_samples[:3]) + ")")
    if media_counts["pdf"]:
        pre_items.append(f"PDF: {media_counts['pdf']} (check whether scanned) e.g. " + ", ".join(f"`{p}`" for p in pdf_samples[:3]))
    if media_counts["office"]:
        pre_items.append(f"Office docs: {media_counts['office']} e.g. " + ", ".join(f"`{p}`" for p in office_samples[:3]))
    if media_counts["standalone_av"]:
        pre_items.append(f"audio/video: {media_counts['standalone_av']} e.g. " + ", ".join(f"`{p}`" for p in av_samples[:3]))
    if pre_items:
        cross_cutting.append({
            "need": "非文本预处理 (OCR / Transcription / Conversion)",
            "recommended_mechanism": "先抽样识别，再批量转写到独立的 转写/ 目录并登记 预处理记录.md；低置信数字标记人工核对",
            "evidence": pre_items,
        })
    if reminder_files:
        cross_cutting.append({
            "need": "前瞻提醒 (Deadlines & Renewals)",
            "recommended_mechanism": "提醒台账.md + scripts/check_reminders.py；新会话开场自动检查，可选系统定时任务",
            "evidence": [f"`{r['path']}` (reminder_kw={r['reminder_kw']}, future_dates={r['future_dates']})" for r in reminder_files[:5]],
        })
    if periodic_dirs:
        cross_cutting.append({
            "need": "持续增量导入 (Recurring Exports)",
            "recommended_mechanism": "增量导入流程.md + 导入记录.md；只处理新文件，去重后更新索引与口径",
            "evidence": [f"`{p['dir']}` ({p['count']} dated names: {', '.join(p['date_tokens'][:5])})" for p in periodic_dirs[:5]],
        })

    area_profiles: list[dict[str, Any]] = []
    distinct_specialist_domains: set[str] = set()
    mixed_areas: list[str] = []
    for area_name, v in sorted(top_bucket_stats.items(), key=lambda kv: kv[1]["files"], reverse=True):
        if area_name == "(root)":
            continue
        f_cnt = v["files"]
        dominant_types = []
        if v["tabular_files"] > 0:
            dominant_types.append(f"表格({v['tabular_files']})")
        if v["md_files"] > 0:
            dominant_types.append(f"文本/MD({v['md_files']})")
        if v["media_files"] > 0:
            dominant_types.append(f"PDF/Office/媒体({v['media_files']})")
        if v["code_files"] > 0:
            dominant_types.append(f"代码({v['code_files']})")

        type_kinds = sum(1 for c in (v["tabular_files"], v["md_files"], v["media_files"], v["code_files"]) if c > 0)
        signals = [k for k, _ in v["domain_signals"].most_common(3)]
        non_misc_signals = [s for s in signals if s != "公共/杂项/归档"]

        is_misc_named = any(k in area_name.lower() for k in ("杂项", "待整理", "未分类", "inbox", "misc", "temp", "临时"))
        is_common_named = any(k in area_name.lower() for k in ("公共", "通用", "制度", "参考", "归档", "历史", "archive", "common", "shared"))

        if is_misc_named or (type_kinds >= 3 and len(non_misc_signals) != 1):
            hint = "建议先分类整理（形态或内容混杂，不直接单设助理）"
            mixed_areas.append(area_name)
        elif is_common_named or f_cnt <= 2:
            hint = "候选共享只读底料或合并归入其他领域（通常不单设助理）"
        elif v["tabular_files"] >= max(1, f_cnt // 3) or "财务/数值流水" in non_misc_signals or "合同/高严谨证据" in non_misc_signals:
            hint = "候选独立专职子助理（数值/高严谨红线独立，建议与创作区隔离）"
            distinct_specialist_domains.add(non_misc_signals[0] if non_misc_signals else f"tabular:{area_name}")
        elif non_misc_signals:
            hint = f"候选业务域（{non_misc_signals[0]}；按业务需要决定单设子助理或合并）"
            distinct_specialist_domains.add(non_misc_signals[0])
        else:
            hint = "待结合抽样内容判定去向（单设子助理 / 合并 / 共享底料 / 归档）"

        area_profiles.append({
            "area": area_name,
            "files": f_cnt,
            "size": human_size(v["bytes"]),
            "composition": ", ".join(dominant_types) or "其他",
            "ext_variety": len(v["exts"]),
            "signals": signals or ["待抽样判定"],
            "planning_hint": hint,
        })

    multi_agent_candidate = len(distinct_specialist_domains) >= 2
    orchestration_hint = {
        "multi_agent_candidate": multi_agent_candidate,
        "distinct_domain_count": len(distinct_specialist_domains),
        "distinct_domains": sorted(distinct_specialist_domains),
        "mixed_areas_needing_triage": mixed_areas,
        "recommendation": (
            "检测到多个不同职能/数据形态的业务目录：切勿逼用户多选一，也不要机械按目录数量 1:1 建助理；"
            "请先做「目录分类整理与去向策划」（单设子助理 / 合并 / 共享底料 / 分类整理或跳过），"
            "再优先推荐「1 超级总控 + N 专职子助理联动」架构。"
            if multi_agent_candidate
            else "当前未检测到明显的多职能异构分域，默认优先轻量单体助理（若业务上确需多角色协作再升级总控联动）。"
        ),
    }

    return {
        "root": str(root.resolve()),
        "summary": {
            "total_files": total_files,
            "total_size": human_size(total_bytes),
            "max_depth": max_depth,
            "text_markdown_files": sum(ext_counts[e] for e in TEXT_EXTS),
            "tabular_files": sum(ext_counts[e] for e in TABLE_EXTS),
            "pdf_files": media_counts["pdf"],
            "office_files": media_counts["office"],
            "standalone_images": media_counts["standalone_images"],
            "embedded_images": media_counts["embedded_images"],
            "standalone_audio_video": media_counts["standalone_av"],
            "embedded_audio_video": media_counts["embedded_av"],
            "code_files": code_file_count,
            "existing_root_markers": existing_assistant_files,
        },
        "detected_modalities": detected_modalities,
        "cross_cutting_needs": cross_cutting,
        "existing_ai_assets": {k: sorted(set(v)) for k, v in existing_ai_assets.items()},
        "orchestration_hint": orchestration_hint,
        "area_profiles": area_profiles,
        "top_level_areas": [
            {"area": k, "files": v["files"], "text_files": v["md_files"], "size": human_size(v["bytes"])}
            for k, v in sorted(top_bucket_stats.items(), key=lambda kv: kv[1]["files"], reverse=True)
        ],
        "extensions_top15": ext_counts.most_common(15),
        "skipped_noise_dirs": dict(skipped_noise),
        "large_text_warnings": [
            {"path": x["path"], "size": human_size(x["size"])}
            for x in sorted(large_text_files, key=lambda i: i["size"], reverse=True)[:10]
        ],
        "csv_profiles": csv_profiles,
        "recent_files": [
            {"path": x["path"], "mtime": x["mtime_iso"], "size": human_size(x["size"])} for x in recent_files
        ],
        "sampled_markdown_outlines": sampled_md,
    }


def render_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# Knowledge Base Audit Report",
        "",
        f"- **Target**: `{report['root']}`",
        f"- **Total Files**: {s['total_files']} ({s['total_size']}) | **Max Depth**: {s['max_depth']}",
        f"- **Text**: Markdown/Text={s['text_markdown_files']}, CSV/Excel={s['tabular_files']}, Code={s['code_files']}",
        f"- **Non-text**: PDF={s['pdf_files']}, Office={s['office_files']}, "
        f"Images standalone/embedded={s['standalone_images']}/{s['embedded_images']}, "
        f"Audio-Video standalone/embedded={s['standalone_audio_video']}/{s['embedded_audio_video']}",
        f"- **Existing Root Markers**: {', '.join(s['existing_root_markers']) or 'None'}",
        "",
        "## Detected Data Modalities",
        "",
    ]
    for m in report["detected_modalities"]:
        lines.append(f"- **{m['modality']}** (`{m['confidence']}`): {m['recommended_mechanism']}")
        for sig in m.get("signals", [])[:3]:
            lines.append(f"  - signal: {sig}")

    lines.extend(["", "## Cross-Cutting Needs", ""])
    if report["cross_cutting_needs"]:
        for n in report["cross_cutting_needs"]:
            lines.append(f"- **{n['need']}**: {n['recommended_mechanism']}")
            for ev in n["evidence"][:4]:
                lines.append(f"  - evidence: {ev}")
    else:
        lines.append("- None detected from files (still ask about shared multi-user use in the interview)")

    ai_assets = report.get("existing_ai_assets") or {}
    if any(ai_assets.values()):
        lines.extend(["", "## Existing AI Configs & Skills (Audit for Conflicts)", ""])
        for label, key in (
            ("Instruction files", "instructions"),
            ("Rules / Commands / Agents", "rules"),
            ("Skills", "skills"),
            ("MCP config paths (contents not read)", "mcp_configs"),
            ("Obsidian vaults", "obsidian_vaults"),
        ):
            items = ai_assets.get(key) or []
            if items:
                shown = ", ".join(f"`{p}`" for p in items[:15])
                extra = f" (+{len(items) - 15} more)" if len(items) > 15 else ""
                lines.append(f"- **{label}** ({len(items)}): {shown}{extra}")
        lines.append(
            "- *Action*: Review with the user which existing assets to keep, merge, or archive as do-not-read before writing new rules."
        )

    lines.extend(["", "## Top-Level Areas", "", "| Area | Files | Text/MD | Size |", "| --- | ---: | ---: | ---: |"])
    for area in report["top_level_areas"][:25]:
        lines.append(f"| `{area['area']}` | {area['files']} | {area['text_files']} | {area['size']} |")

    orch = report.get("orchestration_hint") or {}
    area_profiles = report.get("area_profiles") or []
    if area_profiles:
        lines.extend([
            "",
            "## Per-Directory Profiles & Orchestration Hints",
            "",
            f"- **Orchestration Suggestion**: {orch.get('recommendation', '')}",
            "",
            "| Directory | Files | Composition | Signals | Planning Hint (Non-Mechanical) |",
            "| --- | ---: | --- | --- | --- |",
        ])
        for ap in area_profiles[:20]:
            sigs = ", ".join(ap["signals"])
            lines.append(f"| `{ap['area']}` | {ap['files']} | {ap['composition']} | {sigs} | {ap['planning_hint']} |")

    lines.extend(["", "## Top Extensions", ""])
    lines.append(", ".join(f"`{ext}` ({cnt})" for ext, cnt in report["extensions_top15"]) or "None")

    if report["skipped_noise_dirs"]:
        lines.extend(["", "## Skipped Noise / Hidden Directories", ""])
        lines.append(", ".join(f"`{name}` (x{cnt})" for name, cnt in sorted(report["skipped_noise_dirs"].items())))

    if report["large_text_warnings"]:
        lines.extend(["", "## Large Text File Warnings (>=100KB, avoid full-read)", ""])
        for w in report["large_text_warnings"]:
            lines.append(f"- `{w['path']}` ({w['size']})")

    if report["csv_profiles"]:
        lines.extend(["", "## Tabular CSV Profiles (Schema Only, No Raw Rows)", ""])
        for c in report["csv_profiles"]:
            cols = ", ".join(c["columns_sample"]) or "(none)"
            lines.append(f"- `{c['path']}` — ~{c['approx_rows']} rows ({c['encoding']}) | cols: {cols}")

    lines.extend(["", "## Recently Modified Files", ""])
    for r in report["recent_files"]:
        lines.append(f"- `{r['path']}` — {r['mtime']} ({r['size']})")

    lines.extend(["", "## Sampled Markdown Outlines", ""])
    for item in report["sampled_markdown_outlines"]:
        lines.append(f"### `{item['path']}` ({item['size']}, {item['mtime']})")
        if item["headings"]:
            lines.extend(f"- {h}" for h in item["headings"])
        else:
            lines.append("- *(no markdown headings detected in first 250 lines)*")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only audit and modality detector for a knowledge base directory.")
    parser.add_argument("path", help="Path to the knowledge base folder")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Output format (default: markdown)")
    parser.add_argument("--samples", type=int, default=12, help="Max number of Markdown files to sample headings from (default: 12)")
    args = parser.parse_args()

    try:
        report = scan_knowledge_base(Path(args.path), max_samples=args.samples)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
