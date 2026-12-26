#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_print_pdf.py — 印刷版 PDF 後處理：
1. 設定 MediaBox / TrimBox / BleedBox（A5 + 出血）。
2. 末尾補空白頁至頁數為 4 的倍數（騎馬釘）。空白頁無頁眉／頁碼。

用法：
    python3 make_print_pdf.py --in <pdf> --out <pdf> [--bleed 3] [--multiple 4]
"""
from __future__ import annotations
import argparse
import os
import sys
import tempfile
from pathlib import Path

import pikepdf

MM = 72.0 / 25.4  # points per millimetre


def add_boxes(pdf: pikepdf.Pdf, bleed_mm: float) -> None:
    bleed_pt = bleed_mm * MM
    for page in pdf.pages:
        mb = page.MediaBox
        llx, lly, urx, ury = [float(x) for x in mb]
        # TrimBox = 裁切後成品（內縮 bleed）；BleedBox = MediaBox（含出血）
        page.TrimBox = pikepdf.Array([llx + bleed_pt, lly + bleed_pt,
                                      urx - bleed_pt, ury - bleed_pt])
        page.BleedBox = pikepdf.Array([llx, lly, urx, ury])


def pad_pages(pdf: pikepdf.Pdf, multiple: int) -> int:
    n = len(pdf.pages)
    need = (multiple - (n % multiple)) % multiple
    if need == 0:
        return 0
    ref = pdf.pages[0]
    mb = ref.MediaBox
    w = float(mb[2]) - float(mb[0])
    h = float(mb[3]) - float(mb[1])
    for _ in range(need):
        pdf.add_blank_page(page_size=(w, h))
    return need


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    ap.add_argument("--bleed", type=float, default=3.0)
    ap.add_argument("--multiple", type=int, default=4)
    args = ap.parse_args()

    inp, out = Path(args.inp), Path(args.out)
    pdf = pikepdf.open(str(inp))
    add_boxes(pdf, args.bleed)
    padded = pad_pages(pdf, args.multiple)
    total = len(pdf.pages)

    # 經暫檔存回，避免同檔讀寫問題
    fd, tmp = tempfile.mkstemp(suffix=".pdf", dir=str(out.parent))
    os.close(fd)
    pdf.save(tmp)
    pdf.close()
    os.replace(tmp, str(out))

    print(f"[printpdf] {out.name}: {total} 頁（補空白頁 {padded}），"
          f"MediaBox/TrimBox/BleedBox 已設定（bleed={args.bleed}mm）")


if __name__ == "__main__":
    main()
