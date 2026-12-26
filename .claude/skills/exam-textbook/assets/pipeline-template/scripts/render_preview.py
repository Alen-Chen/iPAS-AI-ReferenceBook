#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""render_preview.py — 將 PDF 頁面渲染為 PNG 供視覺檢查。

用法：
    python3 render_preview.py --pdf <path> --out <dir> --pages 1,5,7   # 指定頁
    python3 render_preview.py --pdf <path> --out <dir> --all            # 全部頁
    python3 render_preview.py --pdf <path> --out <dir> --grid           # 縮圖總覽
"""
from __future__ import annotations
import argparse
import subprocess
from pathlib import Path


def render_pages(pdf: Path, out_dir: Path, pages: list[int] | None, dpi: int = 110):
    out_dir.mkdir(parents=True, exist_ok=True)
    if pages is None:
        cmd = ["pdftoppm", "-png", "-r", str(dpi), str(pdf), str(out_dir / "page")]
    else:
        # 逐頁渲染指定頁
        rendered = []
        for p in pages:
            prefix = out_dir / f"p{p:03d}"
            cmd = ["pdftoppm", "-png", "-r", str(dpi), "-f", str(p), "-l", str(p),
                   str(pdf), str(prefix)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                print(f"[render] 頁 {p} 失敗：{r.stderr[:200]}")
            else:
                rendered.append(str(prefix))
        return rendered
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[render] 失敗：{r.stderr[:300]}")
        return []
    return sorted(str(out_dir.glob("page*.png")))


def thumbnail_grid(pdf: Path, out_png: Path, dpi: int = 40):
    """用 pymupdf 建立全頁縮圖網格。"""
    import pymupdf
    doc = pymupdf.open(str(pdf))
    n = doc.page_count
    cols = min(8, n)
    rows = (n + cols - 1) // cols
    # 渲染每頁為縮圖
    thumbs = []
    for i in range(n):
        pix = doc[i].get_pixmap(dpi=dpi)
        thumbs.append(pix)
    if not thumbs:
        return None
    tw, th = thumbs[0].width, thumbs[0].height
    from PIL import Image
    import io
    images = [Image.open(io.BytesIO(t.tobytes("png"))) for t in thumbs]
    grid = Image.new("RGB", (cols * tw, rows * th), "white")
    for idx, im in enumerate(images):
        r, c = divmod(idx, cols)
        grid.paste(im, (c * tw, r * th))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    grid.save(str(out_png))
    doc.close()
    return str(out_png)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pages", help="逗號分隔頁碼（1-based）")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--grid", action="store_true")
    ap.add_argument("--dpi", type=int, default=110)
    args = ap.parse_args()

    pdf = Path(args.pdf)
    out_dir = Path(args.out)

    if args.grid:
        grid_path = thumbnail_grid(pdf, out_dir / "thumbnail_grid.png")
        print(f"[render] 縮圖總覽：{grid_path}")
        return

    pages = None
    if args.pages:
        pages = [int(x) for x in args.pages.split(",")]
    result = render_pages(pdf, out_dir, pages, args.dpi)
    print(f"[render] 已渲染 {len(result)} 頁至 {out_dir}")


if __name__ == "__main__":
    main()
