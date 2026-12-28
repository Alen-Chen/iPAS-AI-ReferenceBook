#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md2typst.py — Markdown → Typst 轉換器。

將章節 Markdown 轉為 Typst markup（純內文，不含章標題；章標題由 book.typ
的 chapter() 以真標題渲染，以進入目錄）。處理：標題、粗體／斜體、行內程式碼、
表格、程式碼區塊、引用、清單、核取方塊、水平線。習題可使用 GitHub 原生支援的
標準 Markdown 引用區塊（`> **1.** 題幹`＋斜體出處＋四個選項），轉換時保留題目卡樣式。
純文字中的 Typst 特殊字元
（# $ @ * _ `）會跳脫。原始 Markdown 為唯讀。
"""
from __future__ import annotations

import hashlib
import re
import struct
import sys
from functools import lru_cache
from pathlib import Path

_INLINE_RE = re.compile(
    r"(?P<math_inline>(?<!\$)\$[^$\n]+\$(?!\$))"
    r"|(?P<code>`[^`]+`)"
    r"|(?P<bold>\*\*.+?\*\*)"
    r"|(?P<bold2>__.+?__)"
    # 斜體：星號不得緊鄰拉丁／數字（否則為乘法 * 而非斜體標記，如 4*num_epochs；
    # 誤判會轉出 _..._ 且底線落在詞內，違反 Typst 強調規則導致未閉合錯誤）。
    # CJK 相鄰之斜體（如 *引用聲明：…*）仍正常匹配。
    r"|(?P<italic>(?<![0-9A-Za-z])\*[^*\n]+?\*(?![0-9A-Za-z]))"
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


@lru_cache(maxsize=None)
def _math_to_typst(latex: str, inline: bool = False) -> str:
    """Convert GitHub/LaTeX math to Typst; compact inline delimiters."""
    import pypandoc

    converted = pypandoc.convert_text(
        f"$${latex}$$", "typst", format="markdown+tex_math_dollars"
    ).strip()
    # Pandoc 3.9 的 Typst 寫出器有兩處與 Typst 0.15.1 不相容的對應：
    #   \cap -> sect（Typst 數學模式無 sect 符號，交集為 inter，編譯報錯）
    #   \mid -> divides（會誤排成除號 ÷；條件機率應為 mid 的垂直線）
    # \div 對應為 div（不同詞），故 divides 只可能來自 \mid，安全改寫。
    converted = re.sub(r"\bsect\b", "inter", converted)
    converted = re.sub(r"\bdivides\b", "mid", converted)
    if inline and converted.startswith("$") and converted.endswith("$"):
        # Typst 將 `$ ... $` 與 `$...$` 視為不同排版；行內公式須壓縮。
        converted = "$" + converted[1:-1].strip() + "$"
    return converted


def _is_inline_math(text: str) -> bool:
    """Avoid treating currency pairs such as `$5 ... $15` as math."""
    if re.fullmatch(r"[A-Za-z]+(?:_[A-Za-z0-9]+)?", text):
        return True
    if re.search(r"[\u4e00-\u9fff]", text) and "\\" not in text:
        return False
    return bool(re.search(r"[\\_^=()+\-*/<>(),\[\]]", text))
# 橫排鏈分隔符：──▶／──→／────▶，可帶箭頭標籤（如 ────抽樣────▶、──No Code──→）
_HSEP_RE = re.compile(r"\s*──+\s*(?:([^─\n▶→]+?)\s*──+\s*)?(?:▶|→)\s*")

# ── Mermaid 流程圖渲染（與 scripts/render_mermaid.py 共用哈希，確保引用路徑一致）──
# 圖片尺寸上限：A5 頁面內容區 116mm×177mm（config.yaml page 幾何），高度預留头部空間。
_MERMAID_MAX_W_CM = 11.6
_MERMAID_MAX_H_CM = 15.0


def mermaid_hash(content: str) -> str:
    """Mermaid 塊內容哈希（渲染腳本與 md2typst 共用；內容相同→引用路徑相同）。"""
    return hashlib.sha256(content.strip().encode("utf-8")).hexdigest()[:16]


_EXAM_BLOCKQUOTE_QUESTION = re.compile(r"^\*\*(\d+)\.\*\*\s+(.+?)\s*$")
_EXAM_BLOCKQUOTE_SOURCE = re.compile(r"^\*(.+?)\*$")
_EXAM_BLOCKQUOTE_OPTION = re.compile(r"^（([A-D])）")


def parse_exam_blockquote(lines: list[str]) -> tuple[str, str, str, list[str]] | None:
    r"""解析標準 Markdown 習題引用區塊。

    可辨識的格式（行尾的反斜線是 Markdown 硬換行）：
        > **1.** 題幹\
        > *考試出處*
        >
        > （A）選項一\
        > （B）選項二\
        > （C）選項三\
        > （D）選項四

    原題選項見附圖時，可省略四個文字選項，只保留題幹、出處與空的 `>`。
    回傳 `(題號, 出處, 題幹, 選項)`；不是習題引用區塊時回傳 `None`。
    """
    cleaned = [line.strip() for line in lines]
    cleaned = [line[:-1] if line.endswith("\\") else line for line in cleaned]
    if len(cleaned) < 3 or cleaned[2] != "":
        return None
    question_match = _EXAM_BLOCKQUOTE_QUESTION.fullmatch(cleaned[0])
    source_match = _EXAM_BLOCKQUOTE_SOURCE.fullmatch(cleaned[1])
    if not question_match or not source_match:
        return None
    options = [line for line in cleaned[3:] if line]
    if options:
        if len(options) != 4:
            return None
        letters = []
        for option in options:
            match = _EXAM_BLOCKQUOTE_OPTION.match(option)
            if not match:
                return None
            letters.append(match.group(1))
        if letters != list("ABCD"):
            return None
    return question_match.group(1), source_match.group(1), question_match.group(2), options


def extract_mermaid_blocks(md: str) -> list:
    """擷取所有 ```mermaid 塊內容（圍欄間原始行，以 \n 連接）。供 render_mermaid.py 复用。"""
    blocks = []
    lines = md.splitlines()
    i, n = 0, len(lines)
    while i < n:
        if lines[i].strip().startswith("```mermaid"):
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            blocks.append("\n".join(buf))
            i += 1
        else:
            i += 1
    return blocks


def _read_png_size(path):
    """讀 PNG IHDR 取像素尺寸 (w, h)；檔案不存在或非 PNG 回傳 None。"""
    try:
        with open(path, "rb") as f:
            header = f.read(24)
        if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        w, h = struct.unpack(">II", header[16:24])
        return (w, h)
    except OSError:
        return None


class MarkdownToTypst:
    def __init__(self, assets_dir=None):
        # assets_dir：渲染後 PNG 目錄（subjects/<id>/assets/mermaid），供 _emit_mermaid 讀尺寸
        self.assets_dir = Path(assets_dir) if assets_dir else None

    def _escape_plain(self, text: str) -> str:
        for ch, esc in _SPECIAL.items():
            text = text.replace(ch, esc)
        # Typst 將 // 視為行註解起首：內容塊 [ ] 內會吞掉右括號（語法錯誤），
        # 純 markup 則 silently 截掉该行剩餘文字。跳脫為 \/ 保留字面斜線
        # （如 Python 地板除法 //、URL）。行內碼與程式碼塊不走此路徑，不受影響。
        text = text.replace("//", r"\/\/")
        return text

    def _convert_inline(self, text: str, math_parts: list[str] | None = None) -> str:
        out = []
        pos = 0
        for m in _INLINE_RE.finditer(text):
            out.append(self._escape_plain(text[pos:m.start()]))
            kind = m.lastgroup
            val = m.group()
            if kind == "math_inline":
                latex = val[1:-1]
                if _is_inline_math(latex):
                    converted = _math_to_typst(latex, inline=True)
                    if math_parts is not None:
                        # 表格細胞會額外跳脫方括號；先用佔位符保護數學，
                        # 避免把 Pandoc 產生的 \[ ... \] 再跳脫成字面文字。
                        marker = f"\x00{len(math_parts)}\x00"
                        math_parts.append(converted)
                        out.append(marker)
                    else:
                        out.append(converted)
                else:
                    out.append(self._escape_plain(val))
            elif kind == "code":
                out.append(val)
            elif kind in ("bold", "bold2"):
                out.append("*" + self._convert_inline(val[2:-2], math_parts) + "*")
            elif kind in ("italic", "italic2"):
                out.append("_" + self._convert_inline(val[1:-1], math_parts) + "_")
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
        # 只依「未跳脫的 |」切欄；儲存格內的 \| 為字面 pipe 字元（如 P(B\|A)）。
        return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)]

    def _is_table_sep(self, line: str) -> bool:
        s = line.strip()
        if "-" not in s:
            return False
        return re.sub(r"[\s|:-]", "", s) == ""

    def _cell(self, text: str) -> str:
        # 儲存格內容：行內轉換 + 跳脫一般文字的 [ ]。
        # 數學片段先以佔位符保護，避免重複跳脫其 Typst 括號。
        math_parts: list[str] = []
        converted = self._convert_inline(text, math_parts)
        converted = converted.replace("[", r"\[").replace("]", r"\]")
        for index, part in enumerate(math_parts):
            converted = converted.replace(f"\x00{index}\x00", part)
        return converted

    def _emit_table(self, rows: list) -> str:
        parsed = [self._split_table_row(r) for r in rows]
        header = parsed[0]
        body = parsed[2:]
        ncols = max(len(header), max((len(r) for r in body), default=0))
        lines = ["#table(", f"  columns: {ncols},", "  inset: 5pt,",
                 '  stroke: 0.5pt + rgb("#BBBBBB"),', "  align: left + top,"]
        hdr_cells = ", ".join('[#text(weight: "bold")[' + self._cell(c) + ']]' for c in header)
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

    def _emit_mermaid(self, lines: list) -> str:
        # ```mermaid 塊 → 預渲染 PNG（render_mermaid.py 產於 assets/mermaid/<hash>.png）。
        # 路徑為「文件相對」（Typst image() 規則，已實測）：章節檔在 chapters/，故 ../assets/mermaid/。
        # 尺寸：讀 PNG 長寬比，直圖限高、橫圖限寬，確保不溢出 A5 內容區；置中。
        h = mermaid_hash("\n".join(lines))
        rel = f"../assets/mermaid/{h}.png"
        dim = f"width: {_MERMAID_MAX_W_CM}cm"  # 預設；PNG 缺席時編譯报错以暴露渲染失敗
        if self.assets_dir:
            size = _read_png_size(self.assets_dir / f"{h}.png")
            if size:
                w, ht = size
                if w / ht < _MERMAID_MAX_W_CM / _MERMAID_MAX_H_CM:
                    dim = f"height: {_MERMAID_MAX_H_CM}cm"
        return f"#align(center)[#image(\"{rel}\", {dim})]"

    def _emit_blockquote(self, qlines: list) -> str:
        # 標準 Markdown 習題引用區塊 → 與舊 :::exam 容器相同的題目卡。
        exam = parse_exam_blockquote(qlines)
        if exam is not None:
            return self._emit_exam_question(*exam)
        # 引用塊內可能含表格（如「延伸」参考块内嵌激活函數表）。原本僅做行內轉換，
        # 表格会以原始 "| … |" 文本留在 quote-box 內，儲存格中的半角 [ ]（如 [0, +∞)）
        # 會破壞 Typst 內容塊解析。偵測到表格時按空行分塊、表格塊改走 _emit_table
        # （儲存格經 _cell 跳脫）；無表格的引用塊維持原行內轉換（對現有內容零影響）。
        has_table = any(
            k + 1 < len(qlines)
            and qlines[k].strip().startswith("|")
            and self._is_table_sep(qlines[k + 1])
            for k in range(len(qlines))
        )
        if not has_table:
            # 章節前置的「對應課程／官方指引／版本說明」是連續的三行引用，
            # 若直接以 \n 連接，Typst 會把它們視為同一段落。將每行獨立成段落，
            # 才能在同一 quote-box 中正確換行；其他引用塊維持原有行為。
            if qlines and qlines[0].lstrip().startswith("對應課程："):
                content = "\n\n".join(
                    self._convert_inline(line) for line in qlines if line.strip()
                )
            else:
                content = "\n".join(qlines)
                content = self._convert_inline(content)
            return "#quote-box[" + content + "]"
        blocks = []
        current = []
        for line in qlines:
            if line.strip() == "":
                if current:
                    blocks.append(current)
                    current = []
            else:
                current.append(line)
        if current:
            blocks.append(current)
        parts = []
        for block in blocks:
            if (len(block) >= 2 and block[0].strip().startswith("|")
                    and self._is_table_sep(block[1])):
                parts.append(self._emit_table(block))
            else:
                parts.append(self._convert_inline("\n".join(block)))
        return "#quote-box[" + "\n\n".join(parts) + "]"

    def _emit_exam_question(self, seq, source, question, options):
        # :::exam 容器或標準 Markdown 引用區塊 → #exam-question() 題目卡。
        # 題目／選項經 _cell（行內轉換＋跳脫 [ ]）；
        # 出處為 Typst 字串（跳脫反斜線與雙引號）。
        # 無選項題目（選項見附圖者）輸出空陣列 ()；不可留懸空逗號（Typst 語法錯誤）。
        q = self._cell(question)
        src = source.replace("\\", "\\\\").replace('"', '\\"')
        if options:
            opt_lines = ",\n".join(f"    [{self._cell(o)}]" for o in options)
            opts_block = f"  (\n{opt_lines},\n  )\n"
        else:
            opts_block = "  ()\n"
        return (
            "#exam-question(\n"
            f"  {seq},\n"
            f'  "{src}",\n'
            f"  [{q}],\n"
            f"{opts_block}"
            ")"
        )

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
                    if code_lang == "mermaid":
                        out.append(self._emit_mermaid(code_lines))
                    else:
                        out.append(self._emit_code(code_lines, code_lang))
                i += 1
                continue
            if in_code:
                code_lines.append(line)
                i += 1
                continue
            if stripped.startswith("$$"):
                first = stripped[2:]
                if first.endswith("$$"):
                    latex = first[:-2].strip()
                    i += 1
                else:
                    math_lines = [first] if first else []
                    i += 1
                    while i < n:
                        math_line = lines[i].strip()
                        if math_line.endswith("$$"):
                            math_lines.append(math_line[:-2])
                            i += 1
                            break
                        math_lines.append(lines[i])
                        i += 1
                    else:
                        raise ValueError("Unclosed GitHub math block")
                    latex = "\n".join(math_lines).strip()
                out.append(_math_to_typst(latex))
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
            if stripped.startswith(":::exam"):
                # :::exam <seq> [<source>] … ::: 容器 → 題目卡（題目＋選項淺色網底）。
                m = re.match(r"^:::exam\s+(\d+)\s+\[(.+)\]\s*$", stripped)
                if m:
                    seq, source = m.group(1), m.group(2)
                    content_lines = []
                    i += 1
                    while i < n and not lines[i].strip().startswith(":::"):
                        content_lines.append(lines[i])
                        i += 1
                    i += 1  # skip closing :::
                    question = ""
                    options = []
                    for cl in content_lines:
                        cs = cl.strip()
                        if not cs:
                            continue
                        if re.match(r"^（[A-D]）", cs):
                            options.append(cs)
                        elif not question:
                            question = cs
                    out.append(self._emit_exam_question(seq, source, question, options))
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
                         import_prelude='#import "../../../templates/styles.typ": quote-box, info-box, mark-extend, mark-supplement, exam-question\n',
                         assets_dir=None):
    md = Path(src).read_text(encoding="utf-8")
    conv = MarkdownToTypst(assets_dir=assets_dir)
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
