#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze.py — 掃描 Markdown、建立章節清單、內容完整性稽核。

用法：
    python3 analyze.py            # 分析兩科，產出 reports/chapter_manifest.md 與 content_audit.md
    python3 analyze.py --check    # 僅稽核，不寫檔（CI 模式，有錯誤時 exit 1）

原始 Markdown 為唯讀來源，本腳本絕不修改來源檔。
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
CONFIG_PATH = PROJECT_DIR / "config.yaml"

# 中文數字 → 整數（第一章 … 第十六章）
_CN_NUM = {
    "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8,
    "九": 9, "十": 10, "十一": 11, "十二": 12, "十三": 13, "十四": 14,
    "十五": 15, "十六": 16, "十七": 17, "十八": 18, "十九": 19, "二十": 20,
}

_CHNum_RE = re.compile(r"第([一二三四五六七八九十]+)章")


@dataclass
class ChapterMeta:
    index: int
    chapter_number: int
    title: str
    h1_raw: str
    source_path: Path
    typst_path: Path | None = None
    heading_count: int = 0
    table_count: int = 0
    code_block_count: int = 0
    checkbox_count: int = 0
    char_count: int = 0
    line_count: int = 0
    issues: list = field(default_factory=list)


@dataclass
class AuditIssue:
    severity: str
    category: str
    chapter: str
    message: str


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def parse_chapter_number(filename: str) -> int | None:
    m = _CHNum_RE.search(filename)
    if not m:
        return None
    return _CN_NUM.get(m.group(1))


def analyze_chapter_file(path: Path, index: int, chapter_number: int) -> ChapterMeta:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    h1_raw = ""
    for ln in lines:
        if ln.startswith("# "):
            h1_raw = ln[2:].strip()
            break

    heading_count = sum(1 for ln in lines if re.match(r"^#{2,3}\s", ln))
    table_count = sum(1 for ln in lines if re.match(r"^\|[\s:-]*-[\s:|-]*\|?\s*$", ln) and "---" in ln)
    fence_count = sum(1 for ln in lines if ln.strip().startswith("```"))
    code_block_count = fence_count // 2
    checkbox_count = sum(1 for ln in lines if re.match(r"^\s*[-*]\s*\[[ xX]\]", ln))

    meta = ChapterMeta(
        index=index, chapter_number=chapter_number, title=h1_raw, h1_raw=h1_raw,
        source_path=path, heading_count=heading_count, table_count=table_count,
        code_block_count=code_block_count, checkbox_count=checkbox_count,
        char_count=len(text), line_count=len(lines),
    )

    if not h1_raw:
        meta.issues.append(AuditIssue("error", "missing_h1", path.name, "缺少 H1 章節標題"))
    if fence_count % 2 != 0:
        meta.issues.append(AuditIssue("error", "unclosed_code_fence", path.name,
                                      f"程式碼围栏未閉合（``` 出現 {fence_count} 次，非偶數）"))
    if meta.char_count < 500:
        meta.issues.append(AuditIssue("warning", "suspiciously_short", path.name,
                                      f"內容過短（{meta.char_count} 字元），可能不完整"))
    return meta


def scan_chapters(source_dir: Path, chapter_glob: str) -> list[ChapterMeta]:
    files = sorted(source_dir.glob(chapter_glob))
    pairs = []
    for f in files:
        num = parse_chapter_number(f.name)
        if num is None:
            continue
        pairs.append((num, f))
    pairs.sort(key=lambda t: t[0])
    return [analyze_chapter_file(f, i, num) for i, (num, f) in enumerate(pairs, start=1)]


def catalog_markers(text: str) -> dict:
    markers = {}
    for tag in ["<mark>延伸</mark>", "<mark>補充</mark>", "〔注意〕", "〔提醒〕", "〔辨析〕", "〔勘誤對照〕",
                "考試提醒", "題庫焦點", "考試焦點", "本章學習目標", "本章小結", "課後練習", "## 習題"]:
        # 注意：「## 習題」含標題前綴，避免誤計內文之「練習題」
        markers[tag] = text.count(tag)
    return markers


def audit_subject(book_cfg: dict, project_dir: Path) -> tuple[list[ChapterMeta], list[AuditIssue]]:
    source_dir = (project_dir / book_cfg["source_dir"]).resolve()
    issues: list[AuditIssue] = []
    metas = scan_chapters(source_dir, book_cfg["chapter_glob"])

    if len(metas) != 16:
        issues.append(AuditIssue("error", "chapter_count", book_cfg["subject_id"],
                                 f"章節數為 {len(metas)}，非 16"))
    nums = [m.chapter_number for m in metas]
    if nums != list(range(1, 17)):
        issues.append(AuditIssue("error", "chapter_numbering", book_cfg["subject_id"],
                                 f"章號不連續：{nums}"))
    for m in metas:
        for iss in m.issues:
            issues.append(AuditIssue(iss.severity, iss.category, m.source_path.name, iss.message))
    return metas, issues


def build_manifest(books_data: list[tuple[dict, list[ChapterMeta]]]) -> str:
    out = ["# Chapter Manifest（章節清單）", "",
           "> 由 `scripts/analyze.py` 自動產生。原始 Markdown 為唯讀來源。", ""]
    for book_cfg, metas in books_data:
        out.append(f"## {book_cfg['title']}（{book_cfg['subject_id']}）")
        out.append("")
        out.append("| # | 章號 | 章名 | 檔案 | 標題數 | 表格數 | 程式碼塊 | 核取方塊 | 字元數 |")
        out.append("|---:|---:|---|---|---:|---:|---:|---:|---:|")
        for m in metas:
            title = re.sub(r"^第[一二三四五六七八九十]+章\s*", "", m.h1_raw)
            out.append(f"| {m.index} | {m.chapter_number} | {title} | `{m.source_path.name}` "
                       f"| {m.heading_count} | {m.table_count} | {m.code_block_count} "
                       f"| {m.checkbox_count} | {m.char_count} |")
        out.append("")
    return "\n".join(out)


def build_content_audit(books_data: list[tuple[dict, list[ChapterMeta], list[AuditIssue], dict]]) -> str:
    out = ["# Content Audit（內容完整性稽核）", "",
           "> 由 `scripts/analyze.py` 自動產生。", ""]
    for book_cfg, metas, issues, marker_summary in books_data:
        out.append(f"## {book_cfg['title']}（{book_cfg['subject_id']}）")
        out.append("")
        errs = [i for i in issues if i.severity == "error"]
        warns = [i for i in issues if i.severity == "warning"]
        out.append(f"- 章節數：**{len(metas)} / 16**")
        out.append(f"- 錯誤（error）：**{len(errs)}**")
        out.append(f"- 警告（warning）：**{len(warns)}**")
        out.append("")
        if errs:
            out.append("### 錯誤")
            out.append("")
            for i in errs:
                out.append(f"- ❌ `{i.chapter}`：{i.message}")
            out.append("")
        if warns:
            out.append("### 警告")
            out.append("")
            for i in warns:
                out.append(f"- ⚠️ `{i.chapter}`：{i.message}")
            out.append("")
        if not errs and not warns:
            out.append("✅ 未發現錯誤或警告。")
            out.append("")
        out.append("### 標記型錄（供資訊框映射）")
        out.append("")
        out.append("| 標記 | 出现次數（全章合計） |")
        out.append("|---|---:|")
        for tag, cnt in marker_summary.items():
            if cnt > 0:
                out.append(f"| {tag} | {cnt} |")
        out.append("")
    out.append("---")
    out.append("")
    out.append("## 處置說明")
    out.append("")
    out.append("- **附錄**：科目一目錄列「附錄（規劃中）A–E」、科目二目錄列「附錄 A–C」，但皆無實際內容檔。依出版規格「不得憑空新增內容」，本次出版**省略附錄**，僅於本報告記錄。")
    out.append("- **課程大綱／參考書目錄**：不列入正文，僅作為前置頁「本書介紹／本書使用指南」之素材來源（使用既有內容，不編造）。")
    out.append("- **原始 Markdown**：全程唯讀，未修改、未覆寫。")
    out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="僅稽核，不寫檔")
    args = ap.parse_args()

    config = load_config()
    project_dir = PROJECT_DIR
    books_data = []
    all_issues: list[AuditIssue] = []

    for subject_id, book_cfg in config["books"].items():
        metas, issues = audit_subject(book_cfg, project_dir)
        marker_total: dict = {}
        for m in metas:
            text = m.source_path.read_text(encoding="utf-8")
            for k, v in catalog_markers(text).items():
                marker_total[k] = marker_total.get(k, 0) + v
        books_data.append((book_cfg, metas, issues, marker_total))
        all_issues.extend(issues)

    errors = [i for i in all_issues if i.severity == "error"]

    if not args.check:
        for book_cfg, metas, issues, marker_summary in books_data:
            reports_dir = project_dir / "subjects" / book_cfg["subject_id"] / "reports"
            reports_dir.mkdir(parents=True, exist_ok=True)
            (reports_dir / "chapter_manifest.md").write_text(
                build_manifest([(book_cfg, metas)]), encoding="utf-8")
            (reports_dir / "content_audit.md").write_text(
                build_content_audit([(book_cfg, metas, issues, marker_summary)]), encoding="utf-8")
        print(f"[analyze] 已寫入 chapter_manifest.md 與 content_audit.md（{len(books_data)} 科）")

    n_warn = len([i for i in all_issues if i.severity == "warning"])
    print(f"[analyze] 錯誤數：{len(errors)}，警告數：{n_warn}")
    if errors:
        for i in errors:
            print(f"  ERROR [{i.category}] {i.chapter}: {i.message}", file=sys.stderr)
        sys.exit(1)
    print(f"[analyze] OK：{sum(len(m) for _, m, _, _ in books_data)} 章完整，無錯誤。")


if __name__ == "__main__":
    main()