#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_epub.py — 將各科目 Markdown 彙整為 EPUB 3（重排 reflowable）。

管線：
  1. 以 analyze.scan_chapters 取得章節順序（與 build.py 一致）。
  2. 每章 Markdown 前處理：
     - ```mermaid 塊 → 渲染之 SVG 圖（向量，§6／§9）。
     - :::exam／標準 Markdown 習題引用區塊 → 樣式 div.exam-box。
  3. 前置頁（書名頁＋版權聲明）＋ 章節 ＋ 附錄 串接為單一 Markdown。
  4. 以 pypandoc（Pandoc 3.x）轉為 EPUB 3，嵌入 templates/epub.css。

輸出：subjects/<id>/output/book.epub

用法：
    python3 build_epub.py                 # 建置全部五科目
    python3 build_epub.py --subject subject1
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

from analyze import scan_chapters
from md2typst import mermaid_hash, parse_exam_blockquote
from render_mermaid import render_subject
from version_info import get_version_info

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
CONFIG_PATH = PROJECT_DIR / "config.yaml"
CSS_PATH = PROJECT_DIR / "templates" / "epub.css"

# 題目卡容器（與 md2typst 之 :::exam <seq> [<source>] 對應；出處含於方括號內）
_EXAM_OPEN = re.compile(r"^\s*:::\s*exam\s+(\d+)\s+\[(.+)\]\s*$")
_EXAM_CLOSE = re.compile(r"^\s*:::\s*$")
_EXAM_OPTION = re.compile(r"^（[A-D]）")

# 前置頁版權聲明（與 build.py 一致；僅使用既有內容）
def get_disclaimer(config: dict) -> str:
    return config.get("disclaimer") or (
        "重要聲明：本書為獨立編撰的學習資源，與考試主辦單位均無隸屬、授權或背書關係。"
        "本書僅供學習與複習參考，非正式教材或題庫；實際考試內容與範圍以當年度考試簡章公告為準。"
    )


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _preprocess(md: str, assets_dir: Path) -> str:
    """章節 Markdown 前處理：mermaid → SVG 圖、習題卡 → 樣式 div。"""
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        # 標準 Markdown 習題引用區塊 → 樣式 div.exam-box。
        # 原稿只使用 GitHub 支援的 >、粗體、斜體與硬換行，不依賴自訂容器。
        if re.match(r"^\s*>\s*\*\*\d+\.\*\*\s+", line):
            start = i
            qlines = []
            while i < n and lines[i].strip().startswith(">"):
                qlines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            exam = parse_exam_blockquote(qlines)
            if exam is None:
                out.extend(lines[start:i])
                continue
            seq, source, question, options = exam
            src_html = f' <span class="exam-src">{source}</span>' if source else ""
            out.append("::: {.exam-box}")
            out.append(f"**{seq}.** {question}{src_html}")
            out.append("")
            for option in options:
                out.append(option)
                out.append("")
            out.append(":::")
            continue
        # 章節前置引用塊：Pandoc 會把連續的 > 行合併成一段；
        # 在各行之間加入空的引用行，使每項資訊成為獨立段落。
        if re.match(r"^\s*>\s*對應課程：", line):
            qlines = []
            while i < n and lines[i].strip().startswith(">"):
                qlines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            for index, qline in enumerate(qlines):
                if index:
                    out.append(">")
                out.append("> " + qline)
            continue
        # ── mermaid 塊 → SVG 圖（向量）──
        if line.strip().startswith("```mermaid"):
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # 跳過結尾 ```
            block = "\n".join(buf)
            h = mermaid_hash(block)
            svg = assets_dir / f"{h}.svg"
            if svg.exists():
                out.append(f"![流程圖]({svg.name}){{ width=100% }}")
            else:
                # SVG 未渲染（理論上不發生，build_epub 會先渲染）：保留程式碼塊
                out.append("```mermaid")
                out.extend(buf)
                out.append("```")
            continue
        # ── :::exam <seq> [<source>] 題目卡 → Pandoc fenced div（樣式見 epub.css .exam-box）──
        # 與 md2typst.py 解析一致：出處含於方括號內（顯示時不含括號、小字灰色）；
        # 題目＝首個選項前的非選項行，選項＝（A）～（D）起首之行。用 fenced div 讓
        # 題目／選項內的行內 Markdown 仍由 Pandoc 處理（raw HTML div 會跳過 Markdown 解析）。
        m = _EXAM_OPEN.match(line)
        if m:
            seq, source = m.group(1), m.group(2).strip()
            i += 1
            content = []
            while i < n and not _EXAM_CLOSE.match(lines[i]):
                content.append(lines[i])
                i += 1
            i += 1  # 跳過結尾 :::
            question_lines, option_lines = [], []
            seen_option = False
            for cl in content:
                cs = cl.strip()
                if not cs:
                    continue
                if _EXAM_OPTION.match(cs):
                    option_lines.append(cs)
                    seen_option = True
                elif not seen_option:
                    question_lines.append(cs)
                # 選項後的非選項行：忽略（與 md2typst.py 一致）
            question = "".join(question_lines)
            src_html = f' <span class="exam-src">{source}</span>' if source else ""
            out.append("::: {.exam-box}")
            out.append(f"**{seq}.** {question}{src_html}")
            out.append("")
            for opt in option_lines:
                out.append(opt)
                out.append("")
            out.append(":::")
            continue
        out.append(line)
        i += 1
    return "\n".join(out)


def _front_matter(book_cfg: dict, version_line: str, config: dict | None = None) -> str:
    """前置頁：書名頁＋版權聲明（Markdown，供 Pandoc 轉 EPUB 中繼資料與內容）。"""
    config = config or {}
    title = book_cfg["title"]
    subtitle = book_cfg["subtitle"]
    author = config.get("author", "Author")
    copyright_year = config.get("copyright_year", "2026")
    license_line = config.get("license_line", "Released under CC BY-NC-SA 4.0.")
    return (
        f"# {title}\n\n"
        f"## {subtitle}\n\n"
        f"{author} 編撰\n\n"
        f"---\n\n"
        f"Copyright © {copyright_year} {author}\n\n"
        f"{version_line}\n\n"
        f"{license_line}\n\n"
        f"{get_disclaimer(config)}\n"
    )


def build_subject(subject_id: str, book_cfg: dict, config: dict) -> bool:
    subject_dir = PROJECT_DIR / "subjects" / subject_id
    out_dir = subject_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = subject_dir / "assets" / "mermaid"
    version_info = get_version_info(config)

    print(f"[build_epub] === {book_cfg['title']} ===")

    # 1. 渲染 mermaid SVG（向量，供 EPUB；增量快取）
    if not render_subject(subject_id, book_cfg, svg=True):
        print(f"[build_epub] {subject_id}：mermaid SVG 渲染失敗，中止", file=sys.stderr)
        return False

    # 2. 取得章節順序（與 build.py 一致）
    source_dir = (PROJECT_DIR / book_cfg["source_dir"]).resolve()
    metas = scan_chapters(source_dir, book_cfg["chapter_glob"])
    if not metas:
        print(f"[build_epub] {subject_id}：找不到章節（{book_cfg['chapter_glob']}）", file=sys.stderr)
        return False

    # 3. 串接前置頁＋章節＋附錄
    parts = [_front_matter(book_cfg, version_info["version_line"], config)]
    for m in metas:
        md = m.source_path.read_text(encoding="utf-8")
        parts.append(_preprocess(md, assets_dir))
    appendix_glob = book_cfg.get("appendix_glob")
    if appendix_glob:
        for f in sorted(source_dir.glob(appendix_glob)):
            md = f.read_text(encoding="utf-8")
            parts.append(_preprocess(md, assets_dir))
    combined = "\n\n---\n\n".join(parts)

    # 4. Pandoc → EPUB 3（嵌入 epub.css；SVG 圖隨附）
    try:
        import pypandoc
    except ImportError:
        print("[build_epub] 找不到 pypandoc。請先安裝：pip install pypandoc_binary", file=sys.stderr)
        return False

    epub_path = out_dir / "book.epub"
    # 在 assets 目錄建立 book.md（與 SVG 同目錄），Pandoc 以輸入檔目錄解析資源，
    # 故 ![流程圖](<hash>.svg) 能正確嵌入 EPUB。
    assets_dir.mkdir(parents=True, exist_ok=True)
    md_file = assets_dir / "book_epub.md"
    md_file.write_text(combined, encoding="utf-8")

    extra_args = [
        "--mathml",
        f"--css={CSS_PATH}",
        f"--resource-path={assets_dir}",  # Pandoc 以此路徑解析圖片資源（SVG）
        # EPUB 中繼資料（OPF dc:title／dc:creator／dc:language／dc:date）— reader 書名與作者顯示
        f"--metadata=title={book_cfg['title']}",
        f"--metadata=author={config.get('author', 'Author')}",
        f"--metadata=lang={book_cfg.get('language', config.get('language', 'zh-Hant'))}",
        f"--metadata=date={version_info['build_date']}",
    ]
    try:
        pypandoc.convert_file(
            str(md_file),
            "epub3",
            outputfile=str(epub_path),
            extra_args=extra_args,
            format="markdown+pipe_tables+raw_html+tex_math_dollars",
        )
    except Exception as e:  # noqa: BLE001
        print(f"[build_epub] Pandoc 轉換失敗：{e}", file=sys.stderr)
        return False
    finally:
        md_file.unlink(missing_ok=True)  # 清除暫存 book.md（不留在 assets）

    if not epub_path.exists():
        print(f"[build_epub] EPUB 未產生：{epub_path}", file=sys.stderr)
        return False
    size_kb = epub_path.stat().st_size // 1024
    print(f"[build_epub] ✓ book.epub（{len(metas)} 章，{size_kb} KB）")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", help="僅建置指定科目（choices 由 config.yaml 動態決定）")
    args = ap.parse_args()

    config = load_config()
    if args.subject and args.subject not in config["books"]:
        print(f"未知科目：{args.subject}（可用：{', '.join(config['books'])}）", file=sys.stderr)
        sys.exit(1)
    subjects = args.subject and [args.subject] or list(config["books"].keys())

    all_ok = True
    for sid in subjects:
        if not build_subject(sid, config["books"][sid], config):
            all_ok = False
    if not all_ok:
        sys.exit(1)
    print("[build_epub] 完成。")


if __name__ == "__main__":
    main()