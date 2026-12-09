#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md2typst.py — Markdown → Typst 轉換器。

將章節 Markdown 轉為 Typst markup（純內文，不含章標題；章標題由 book.typ
的 chapter() 以真標題渲染，以進入目錄）。處理：標題、粗體／斜體、行內程式碼、
表格、程式碼區塊、引用、清單、核取方塊、水平線。純文字中的 Typst 特殊字元
（# $ @ * _ `）會跳脫。原始 Markdown 為唯讀。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

_INLINE_RE = re.compile(
    r"(?P<code>`[^`]+`)"
    r"|(?P<bold>\*\*.+?\*\*)"
    r"|(?P<bold2>__.+?__)"
    r"|(?P<italic>\*[^*\n]+?\*)"
    r"|(?P<italic2>(?<![\w])_[^_\n]+?(?![\w]))"
    r"|(?P<mark><mark>.*?</mark>)"
)

_SPECIAL = {"#": r"\#", "$": r"\$", "@": r"\@", "*": r"\*", "_": r"\_", "`": r"\`",
            "<": r"\<"}

_CN_NUM = {
    "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8,
    "九": 9, "十": 10, "十一": 11, "十二": 12, "十三": 13, "十四": 14,
    "十五": 15, "十六": 16,
}
_CHNum_RE = re.compile(r"第([一二三四五六七八九十]+)章")
# 橫排鏈分隔符：──▶／──→／────▶，可帶箭頭標籤（如 ────抽樣────▶、──No Code──→）
_HSEP_RE = re.compile(r"\s*──+\s*(?:([^─\n▶→]+?)\s*──+\s*)?(?:▶|→)\s*")


class MarkdownToTypst:
    def __init__(self):
        pass

    def _escape_plain(self, text: str) -> str:
        for ch, esc in _SPECIAL.items():
            text = text.replace(ch, esc)
        return text

    def _convert_inline(self, text: str) -> str:
        out = []
        pos = 0
        for m in _INLINE_RE.finditer(text):
            out.append(self._escape_plain(text[pos:m.start()]))
            kind = m.lastgroup
            val = m.group()
            if kind == "code":
                out.append(val)
            elif kind in ("bold", "bold2"):
                out.append("*" + self._convert_inline(val[2:-2]) + "*")
            elif kind in ("italic", "italic2"):
                out.append("_" + self._convert_inline(val[1:-1]) + "_")
            elif kind == "mark":
                # <mark>延伸</mark>／<mark>補充</mark> → Typst 高亮函式。
                # 用字串引數（括號）而非內容塊（方括號），避免與 _cell() 的括號跳脫衝突。
                inner = val[len("<mark>"):-len("</mark>")]
                fn = "#mark-supplement" if inner.strip() == "補充" else "#mark-extend"
                out.append(fn + '("' + inner + '")')
            pos = m.end()
        out.append(self._escape_plain(text[pos:]))
        return "".join(out)

    def _split_table_row(self, line: str) -> list:
        line = line.strip()
        if line.startswith("|"):
            line = line[1:]
        if line.endswith("|"):
            line = line[:-1]
        return [c.strip() for c in line.split("|")]

    def _is_table_sep(self, line: str) -> bool:
        s = line.strip()
        if "-" not in s:
            return False
        return re.sub(r"[\s|:-]", "", s) == ""

    def _cell(self, text: str) -> str:
        # 儲存格內容：行內轉換 + 跳脫 [ ]（避免內容塊嵌套／提前閉合）
        converted = self._convert_inline(text)
        converted = converted.replace("[", r"\[").replace("]", r"\]")
        return converted

    def _emit_table(self, rows: list) -> str:
        parsed = [self._split_table_row(r) for r in rows]
        header = parsed[0]
        body = parsed[2:]
        ncols = max(len(header), max((len(r) for r in body), default=0))
        lines = ["#table(", f"  columns: {ncols},", "  inset: 5pt,",
                 '  stroke: 0.5pt + rgb("#BBBBBB"),', "  align: left + top,"]
        hdr_cells = ", ".join("[" + self._cell(c) + "]" for c in header)
        lines.append("  table.header(" + hdr_cells + "),")
        for row in body:
            row = (row + [""] * ncols)[:ncols]
            lines.append("  " + ", ".join("[" + self._cell(c) + "]" for c in row) + ",")
        lines.append(")")
        return "\n".join(lines)

    def _emit_code(self, lines: list, lang: str) -> str:
        lang = lang or "text"
        content = "\n".join(lines)
        # 若內容含 ```，改用更長围栏（Typst 支援 >=3 反引號）
        fence = "```"
        while fence in content:
            fence += "`"
        return f"{fence}{lang}\n{content}\n{fence}"

    def _escape_flow(self, text: str) -> str:
        # 流程圖節點／邊文字：跳脫 Typst 特殊字元＋方括號（內容塊嵌套）
        return self._escape_plain(text).replace("[", r"\[").replace("]", r"\]")

    def _escape_flow_str(self, text: str) -> str:
        # 字串引數（括號呼叫）：跳脫反斜線與雙引號
        return text.replace("\\", "\\\\").replace('"', '\\"')

    def _emit_flow(self, lines: list) -> str:
        # ```flow 围栏 → 流程圖（styles.typ 的 flow-node／flow-edge）。
        # 垂直：每行一個節點；以 ↓／→／-> 起首的行為邊（轉換說明）。
        # 橫排：行內含 ──▶／──→ 分隔符（可帶箭頭標籤）→ 節點框橫向並列。
        # 純行結構、不靠空白對齊，Markdown 預覽與 PDF 皆不會變形。
        parts = ["#v(4pt)", "#align(center)["]
        for ln in lines:
            s = ln.strip()
            if not s:
                continue
            if s.startswith(("↓", "→", "->")):
                label = self._escape_flow(s.lstrip("↓→").lstrip("-").lstrip(">").strip())
                parts.append(f"#v(3pt)\n#flow-edge[{label}]\n#v(3pt)")
                continue
            seps = list(_HSEP_RE.finditer(s))
            if seps:
                cells, colspecs = [], []
                last = 0
                for m in seps:
                    head = s[last:m.start()].strip()
                    if head:
                        cells.append(f"[#flow-node([{self._escape_flow(head)}], width: 100%)]")
                        colspecs.append("1fr")
                    if m.group(1):
                        arrow = (f"[#flow-arrow(label: "
                                 f"\"{self._escape_flow_str(m.group(1))}\")]")
                    else:
                        arrow = "[#flow-arrow()]"
                    cells.append(arrow)
                    colspecs.append("auto")
                    last = m.end()
                tail = s[last:].strip()
                if tail:
                    cells.append(f"[#flow-node([{self._escape_flow(tail)}], width: 100%)]")
                    colspecs.append("1fr")
                parts.append("#v(3pt)")
                parts.append("#align(center)[#grid(")
                parts.append(f"  columns: ({', '.join(colspecs)}),")
                parts.append("  column-gutter: 5pt,")
                parts.append("  align: center + horizon,")
                parts.append("  " + ",\n  ".join(cells))
                parts.append(")]")
                parts.append("#v(3pt)")
                continue
            parts.append(f"#flow-node[{self._escape_flow(s)}]")
        parts.append("]")
        parts.append("#v(4pt)")
        return "\n".join(parts)

    def _emit_blockquote(self, qlines: list) -> str:
        content = "\n".join(qlines)
        return "#quote-box[" + self._convert_inline(content) + "]"

    def _emit_hr(self) -> str:
        return ('#v(8pt)\n'
                '#align(center)[#line(length: 22%, stroke: 0.5pt + rgb("#BBBBBB"))]\n'
                '#v(8pt)')

    def convert(self, md: str, skip_h1: bool = True) -> str:
        lines = md.splitlines()
        out = []
        i = 0
        n = len(lines)
        in_code = False
        code_lines = []
        code_lang = ""
        while i < n:
            line = lines[i]
            stripped = line.strip()
            if stripped.startswith("```"):
                if not in_code:
                    in_code = True
                    code_lang = stripped[3:].strip()
                    code_lines = []
                else:
                    in_code = False
                    if code_lang == "flow":
                        out.append(self._emit_flow(code_lines))
                    else:
                        out.append(self._emit_code(code_lines, code_lang))
                i += 1
                continue
            if in_code:
                code_lines.append(line)
                i += 1
                continue
            if stripped.startswith("|") and i + 1 < n and self._is_table_sep(lines[i + 1]):
                rows = [line, lines[i + 1]]
                j = i + 2
                while j < n and lines[j].strip().startswith("|"):
                    rows.append(lines[j])
                    j += 1
                out.append(self._emit_table(rows))
                i = j
                continue
            m = re.match(r"^(#{1,6})\s+(.*)$", line)
            if m:
                level = len(m.group(1))
                text = re.sub(r"\s+#+\s*$", "", m.group(2).strip())
                if level == 1 and skip_h1:
                    i += 1
                    continue
                out.append("=" * level + " " + self._convert_inline(text))
                i += 1
                continue
            if stripped.startswith(">"):
                q = []
                while i < n and lines[i].strip().startswith(">"):
                    q.append(re.sub(r"^\s*>\s?", "", lines[i]))
                    i += 1
                out.append(self._emit_blockquote(q))
                continue
            if re.match(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$", line):
                out.append(self._emit_hr())
                i += 1
                continue
            m = re.match(r"^(\s*)[-*]\s*\[([ xX])\]\s*(.*)$", line)
            if m:
                indent, checked, text = m.groups()
                box = "☑" if checked.strip().lower() == "x" else "☐"
                out.append(f"{indent}- {box} " + self._convert_inline(text))
                i += 1
                continue
            m = re.match(r"^(\s*)[-*]\s+(.*)$", line)
            if m:
                out.append(f"{m.group(1)}- " + self._convert_inline(m.group(2)))
                i += 1
                continue
            m = re.match(r"^(\s*)\d+[.)]\s+(.*)$", line)
            if m:
                out.append(f"{m.group(1)}+ " + self._convert_inline(m.group(2)))
                i += 1
                continue
            if not stripped:
                out.append("")
                i += 1
                continue
            out.append(self._convert_inline(line))
            i += 1
        return "\n".join(out)

    def extract_chapter_title(self, md: str):
        for ln in md.splitlines():
            if ln.startswith("# "):
                h1 = ln[2:].strip()
                m = _CHNum_RE.search(h1)
                num = _CN_NUM.get(m.group(1)) if m else None
                return num, h1
        return None, ""


def convert_chapter_file(src, dst,
                         import_prelude='#import "../../../templates/styles.typ": quote-box, info-box, mark-extend, mark-supplement, flow-node, flow-edge, flow-arrow\n'):
    md = Path(src).read_text(encoding="utf-8")
    conv = MarkdownToTypst()
    num, h1 = conv.extract_chapter_title(md)
    body = conv.convert(md, skip_h1=True)
    Path(dst).write_text(import_prelude + body + "\n", encoding="utf-8")
    return num, h1


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", help="單一 Markdown 檔")
    ap.add_argument("--dst", help="輸出 .typ 檔")
    args = ap.parse_args()
    if args.src and args.dst:
        num, h1 = convert_chapter_file(args.src, args.dst)
        print(f"[md2typst] 章 {num}: {h1} -> {args.dst}")
    else:
        print("用法：--src <md> --dst <typ>（批量轉換由 build.py 處理）")


if __name__ == "__main__":
    main()
