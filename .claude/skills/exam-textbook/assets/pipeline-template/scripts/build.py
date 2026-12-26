#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build.py — 編排：Markdown 轉換 → 生成 book.typ → Typst 編譯（印刷／預覽兩變體）。

用法：
    python3 build.py                 # 建置全部五科目（印刷版 + 預覽版）
    python3 build.py --subject subject1
    python3 build.py --variant preview
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml

from md2typst import convert_chapter_file, MarkdownToTypst
from version_info import get_version_info

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
CONFIG_PATH = PROJECT_DIR / "config.yaml"


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def convert_chapters(book_cfg: dict, config: dict, subject_dir: Path) -> list:
    """轉換全部章節回 chapters/chapterNN.typ，回傳 [(num, h1, filename), ...]。"""
    from analyze import scan_chapters
    source_dir = (PROJECT_DIR / book_cfg["source_dir"]).resolve()
    metas = scan_chapters(source_dir, book_cfg["chapter_glob"])
    chapters_dir = subject_dir / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    result = []
    assets_dir = subject_dir / "assets" / "mermaid"
    for m in metas:
        fn = f"chapter{m.chapter_number:02d}.typ"
        convert_chapter_file(m.source_path, chapters_dir / fn, assets_dir=assets_dir)
        result.append((m.chapter_number, m.h1_raw, fn))
    return result


def convert_appendices(book_cfg: dict, config: dict, subject_dir: Path) -> list:
    """轉換附錄檔回 chapters/appendixNN.typ，回傳 [(h1, filename), ...]。

    附錄檔由 config 的 appendix_glob 指定（如「科目一_附錄_*.md」）；
    未設定 appendix_glob 或無相符檔案時回傳空清單（不影響既有章節建置）。
    """
    appendix_glob = book_cfg.get("appendix_glob")
    if not appendix_glob:
        return []
    source_dir = (PROJECT_DIR / book_cfg["source_dir"]).resolve()
    files = sorted(source_dir.glob(appendix_glob))
    if not files:
        return []
    chapters_dir = subject_dir / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = subject_dir / "assets" / "mermaid"
    result = []
    for i, f in enumerate(files, start=1):
        fn = f"appendix{i:02d}.typ"
        _, h1 = convert_chapter_file(f, chapters_dir / fn, assets_dir=assets_dir)
        result.append((h1, fn))
    return result


def esc(s: str) -> str:
    """Typst 字串跳脫（雙引號、反斜線）。"""
    return s.replace("\\", "\\\\").replace('"', '\\"')


def generate_book_typ(book_cfg: dict, config: dict, bleed: bool, chapters: list, appendices: list) -> str:
    page = config["page"]
    fs = config["font_sizes"]
    fonts = config["fonts"]
    colors = config["colors"]
    para = config["paragraph"]
    toc = config["toc"]
    version_line = get_version_info(config)["version_line"]

    if bleed:
        pw, ph, add = page["trim_width_mm"] + 2 * page["bleed_mm"], page["trim_height_mm"] + 2 * page["bleed_mm"], page["bleed_mm"]
    else:
        pw, ph, add = page["trim_width_mm"], page["trim_height_mm"], 0
    mt = page["margin_top_mm"] + add
    mb = page["margin_bottom_mm"] + add
    mi = page["margin_inside_mm"] + add
    mo = page["margin_outside_mm"] + add

    title = esc(book_cfg["title"])
    subtitle = esc(book_cfg["subtitle"])
    short = esc(book_cfg["short_title"])
    author = esc(config.get("author", "Author"))
    copyright_year = esc(str(config.get("copyright_year", "2026")))
    license_line = esc(config.get("license_line", "Released under CC BY-NC-SA 4.0."))
    disclaimer = esc(config.get("disclaimer") or
                     "本書為獨立編撰的學習資源，與考試主辦單位均無隸屬、授權或背書關係。本書僅供學習與複習參考，非正式教材或題庫；實際考試內容與範圍以當年度考試簡章公告為準。")
    exam_title = esc(config.get("exam_title", ""))
    subject_name = esc(book_cfg["title"])
    chapter_count = len(chapters)
    hours_per_week = book_cfg.get("hours_per_week", 2)

    body_font = ", ".join(f'"{f}"' for f in fonts["body"])
    head_font = ", ".join(f'"{f}"' for f in fonts["heading"])
    code_font = ", ".join(f'"{f}"' for f in fonts["code"])

    # ── 章呼叫 ──
    chap_lines = []
    for i, (num, h1, fn) in enumerate(chapters):
        first = "true" if i == 0 else "false"
        chap_lines.append(
            f'#chapter("{esc(h1)}", "{short}", first: {first})[\n'
            f'  #include "chapters/{fn}"\n'
            f']'
        )
    chapters_code = "\n".join(chap_lines)

    # ── 附錄呼叫（接於正文之後，沿用正文阿拉伯頁碼；first 預設 false 會自動換頁）──
    appendix_lines = []
    for h1, fn in appendices:
        appendix_lines.append(
            f'#chapter("{esc(h1)}", "{short}")[\n'
            f'  #include "chapters/{fn}"\n'
            f']'
        )
    appendix_code = "\n".join(appendix_lines)
    body_code = chapters_code + (("\n\n" + appendix_code) if appendix_code else "")

    typst = f'''// book.typ — 由 build.py 自動產生（{"印刷版 bleed=true" if bleed else "預覽版 bleed=false"}）。勿手改。
#import "../../templates/styles.typ": chapter-accent, body-color, secondary-color, info-bg, exam-accent, rule-color, code-bg, quote-box, info-box, mark-extend, mark-supplement
#import "../../templates/chapter.typ": chapter

// ── 頁面幾何 ──
#set page(
  width: {pw}mm, height: {ph}mm,
  margin: (top: {mt}mm, bottom: {mb}mm, inside: {mi}mm, outside: {mo}mm),
  header: none,
  numbering: none,
)

// ── 文字與段落 ──
#set text(font: ({body_font}), size: {fs["body"]}pt, lang: "zh")
#set par(leading: {para["leading"]}em, justify: {str(para["justify"]).lower()})

// ── 樣式規則 ──
#show raw.where(block: false): set text(font: ({code_font}), size: {fs["code_inline"]}pt)
#show raw.where(block: true): it => block(
  above: 8pt, below: 8pt, inset: 6pt,
  fill: code-bg, radius: 3pt, width: 100%
)[
  #set text(font: ({code_font}), size: {fs["code_block"]}pt)
  #it
]
#show table: set text(size: {fs["table"]}pt)
#show heading.where(level: 1): it => block(above: 0pt, below: 20pt)[
  #set text(font: ({head_font}), size: {fs["chapter_title"]}pt, fill: chapter-accent, weight: "bold")
  #it.body
]
#show heading.where(level: 2): it => block(above: 15pt, below: 8pt)[
  #set text(font: ({head_font}), size: {fs["h1"]}pt, fill: chapter-accent, weight: "bold")
  #it.body
]
#show heading.where(level: 3): it => block(above: 12pt, below: 6pt)[
  #set text(font: ({head_font}), size: {fs["h2"]}pt, weight: "bold")
  #it.body
]
#show heading.where(level: 4): it => block(above: 10pt, below: 5pt)[
  #set text(font: ({head_font}), size: {fs["h3"]}pt, weight: "bold")
  #it.body
]

// 前置頁小標（非標題，不進目錄）
#let fm-title(t) = block(above: 0pt, below: 14pt)[
  #text(font: ({head_font}), size: {fs["h1"]}pt, fill: chapter-accent, weight: "bold")[#t]
]

// ── 書名頁（無頁碼）──
#align(center + horizon)[
  #text(font: ({head_font}), size: 28pt, fill: chapter-accent, weight: "bold")[{title}]
  #v(12pt)
  #text(size: 13pt)[{subtitle}]
  #v(40pt)
  #text(size: 12pt)[{author} 編撰]
]
#pagebreak()

// ── 前置頁（羅馬頁碼）──
#set page(footer: context [ #align(center)[#counter(page).display("i")] ])

#align(center + horizon)[
  #text(size: 10.5pt)[Copyright © {copyright_year} {author}]
  #v(8pt)
  #text(size: 9pt, fill: secondary-color)[{version_line}]
  #v(8pt)
  #text(size: 10pt)[{license_line}]
  #v(20pt)
  #text(size: 9pt, fill: secondary-color)[
    重要聲明：{disclaimer}
  ]
]
#pagebreak()

#fm-title[本書介紹]

本書為{exam_title}能力鑑定考試參考用書，對應科目「{subject_name}」，依 {chapter_count} 週課程安排編撰，共 {chapter_count} 章、每週 {hours_per_week} 小時。

內容以官方《{exam_title}學習指引》為核心依據，並納入編撰者之專業知識與公開資料作為延伸補充。凡超出指引範圍的內容，均以#mark-extend[延伸]高亮標示，以便讀者辨析考試準備之輕重緩急。

核心內容依據官方指引及勘誤表更正後之敘述；正式考試準備應以考試簡章公告之評鑑主題為準。

#pagebreak()

#fm-title[本書使用指南]

每章結構：本章學習目標 → 內文（分節）→ 本章小結 → 課後練習 → 習題（部分章節收錄歷屆試題）。

#quote-box[
- #mark-extend[延伸]：超出官方指引範圍的補充內容，供讀者自行斟酌考試優先度。
- #mark-supplement[補充]：編撰者整理之補充說明。
]

本書僅供學習與複習參考，非正式教材或題庫。實際考試內容以當年度考試簡章公告為準。

#pagebreak()

// ── 目錄 ──
#outline(title: [{toc["title"]}], depth: {toc["depth"]})

// ── 正文（阿拉伯頁碼，自 1 起）──
#pagebreak()
#counter(page).update(1)
#set page(footer: context [
  #if calc.even(here().page()) [#align(left)[#counter(page).display("1")]] else [#align(right)[#counter(page).display("1")]]
])

{body_code}
'''
    # @ 是 Typst 參考字元：將所有未跳脫的 @ 跳脫為 \@（例如聲明中的 email）
    typst = re.sub(r"(?<!\\)@", chr(92) + "@", typst)
    return typst


def compile_book(subject_dir: Path, root: Path, book_typ: Path, out_pdf: Path) -> bool:
    cmd = ["typst", "compile", "--root", str(root), str(book_typ), str(out_pdf)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[build] Typst 編譯失敗：{out_pdf.name}", file=sys.stderr)
        print(r.stderr[:3000], file=sys.stderr)
        return False
    return True


def build_subject(subject_id: str, book_cfg: dict, config: dict,
                  variants: list) -> bool:
    subject_dir = PROJECT_DIR / "subjects" / subject_id
    subject_dir.mkdir(parents=True, exist_ok=True)
    out_dir = subject_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[build] === {book_cfg['title']} ===")
    # 先渲染 mermaid 流程圖為 PNG（md2typst 需讀其尺寸做自適應輸出；增量快取）
    from render_mermaid import render_subject
    if not render_subject(subject_id, book_cfg):
        print(f"[build] {subject_id}：mermaid 渲染失敗，中止", file=sys.stderr)
        return False
    chapters = convert_chapters(book_cfg, config, subject_dir)
    print(f"[build] 已轉換 {len(chapters)} 章")
    appendices = convert_appendices(book_cfg, config, subject_dir)
    if appendices:
        print(f"[build] 已轉換 {len(appendices)} 個附錄")

    ok = True
    for variant in variants:
        bleed = (variant == "print")
        typ = generate_book_typ(book_cfg, config, bleed, chapters, appendices)
        book_typ_path = subject_dir / f"book_{variant}.typ"
        book_typ_path.write_text(typ, encoding="utf-8")
        if variant == "print":
            out_pdf = out_dir / "book_print.pdf"
        else:
            out_pdf = out_dir / "book_preview.pdf"
        if compile_book(subject_dir, PROJECT_DIR, book_typ_path, out_pdf):
            print(f"[build] ✓ {out_pdf.name}")
        else:
            ok = False
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", help="僅建置指定科目（choices 由 config.yaml 動態決定）")
    ap.add_argument("--variant", choices=["print", "preview", "both"], default="both")
    args = ap.parse_args()

    config = load_config()
    if args.subject and args.subject not in config["books"]:
        print(f"未知科目：{args.subject}（可用：{', '.join(config['books'])}）", file=sys.stderr)
        sys.exit(1)
    variants = ["print", "preview"] if args.variant == "both" else [args.variant]
    subjects = args.subject and [args.subject] or list(config["books"].keys())

    all_ok = True
    for sid in subjects:
        if not build_subject(sid, config["books"][sid], config, variants):
            all_ok = False
    if not all_ok:
        sys.exit(1)
    print("[build] 完成。")


if __name__ == "__main__":
    main()
