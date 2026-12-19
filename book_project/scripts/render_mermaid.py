#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""render_mermaid.py — 將各科目章節 Markdown 中的 ```mermaid 塊渲染為 PNG（增量快取）。

輸出：book_project/subjects/<id>/assets/mermaid/<內容哈希>.png
快取：以內容哈希命名；已存在則跳過（只渲染變動塊）。快取不隨 clean.py 清除
      （clean 的 _SUBJECT_ARTIFACTS 不含 assets），以省下重複渲染時間。
工具鏈：book_project/tools/mermaid/（@mermaid-js/mermaid-cli + Chromium）。
哈希與 extract_mermaid_blocks 與 md2typst.py 共用，確保 .typ 內引用路徑一致。

用法：
    python3 render_mermaid.py                  # 渲染全部科目
    python3 render_mermaid.py --subject subject1
    python3 render_mermaid.py --force          # 忽略快取全部重渲染
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

from analyze import scan_chapters
from md2typst import extract_mermaid_blocks, mermaid_hash

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
CONFIG_PATH = PROJECT_DIR / "config.yaml"
TOOLS_DIR = PROJECT_DIR / "tools" / "mermaid"
MMDC = TOOLS_DIR / "node_modules" / ".bin" / "mmdc"
MMDC_CONFIG = TOOLS_DIR / "mermaid-config.json"
PUPPETEER_CONFIG = TOOLS_DIR / "puppeteer-config.json"
SCALE = "6"  # 渲染倍率：scale 6 → 約 300+ DPI（打印清晰度）


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def render_subject(subject_id: str, book_cfg: dict, force: bool = False,
                   svg: bool = False) -> bool:
    """渲染單一科目所有章節的 mermaid 塊；回傳是否成功。

    svg=False：輸出 PNG（PDF 用，高解析）；svg=True：輸出 SVG（EPUB 用，向量）。
    兩者是不同檔案（<hash>.png / <hash>.svg），各自增量快取。
    """
    if not MMDC.exists():
        print(f"[render_mermaid] 找不到 mmdc：{MMDC}\n"
              f"  請先執行：cd book_project/tools/mermaid && npm install", file=sys.stderr)
        return False
    source_dir = (PROJECT_DIR / book_cfg["source_dir"]).resolve()
    metas = scan_chapters(source_dir, book_cfg["chapter_glob"])
    assets_dir = PROJECT_DIR / "subjects" / subject_id / "assets" / "mermaid"
    assets_dir.mkdir(parents=True, exist_ok=True)

    ext = "svg" if svg else "png"
    rendered = skipped = 0
    for m in metas:
        md = m.source_path.read_text(encoding="utf-8")
        for block in extract_mermaid_blocks(md):
            h = mermaid_hash(block)
            out = assets_dir / f"{h}.{ext}"
            if out.exists() and not force:
                skipped += 1
                continue
            with tempfile.NamedTemporaryFile("w", suffix=".mmd", delete=False,
                                             encoding="utf-8") as tf:
                tf.write(block)
                tmp = tf.name
            # SVG 輸出為向量（EPUB 用）；PNG 輸出為高解析點陣（PDF 用）。
            cmd = [str(MMDC), "-i", tmp, "-o", str(out),
                   "-b", "white", "-C", str(MMDC_CONFIG),
                   "-p", str(PUPPETEER_CONFIG)]
            if not svg:
                cmd += ["-s", SCALE]
            # Chromium 連接偶發中斷（ConnectionClosedError）：重試 + 間隔，避免連續啟動 contention
            r = None
            for attempt in range(4):
                r = subprocess.run(cmd, capture_output=True, text=True)
                if r.returncode == 0 and out.exists():
                    break
                if attempt < 3:
                    time.sleep(1.5)
            Path(tmp).unlink(missing_ok=True)
            if r is None or r.returncode != 0 or not out.exists():
                err = (r.stderr or r.stdout)[:600] if r else ""
                print(f"[render_mermaid] 渲染失敗（已重試 4 次）：{m.source_path.name} 塊 {h}\n{err}",
                      file=sys.stderr)
                return False
            rendered += 1
            time.sleep(0.4)  # 塊間间隔，讓 Chromium 完全結束再啟動下一塊
    kind = "SVG" if svg else "PNG"
    print(f"[render_mermaid] {subject_id}：渲染 {rendered} 塊{kind}、快取跳過 {skipped} 塊")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", help="僅渲染指定科目；未指定則全部")
    ap.add_argument("--force", action="store_true", help="忽略快取，全部重渲染")
    ap.add_argument("--svg", action="store_true", help="輸出 SVG（EPUB 用）；預設輸出 PNG（PDF 用）")
    args = ap.parse_args()

    config = load_config()
    books = config["books"]
    if args.subject:
        if args.subject not in books:
            print(f"[render_mermaid] 未知科目：{args.subject}", file=sys.stderr)
            sys.exit(1)
        subjects = [args.subject]
    else:
        subjects = list(books.keys())

    ok = True
    for sid in subjects:
        if not render_subject(sid, books[sid], force=args.force, svg=args.svg):
            ok = False
    if not ok:
        sys.exit(1)
    print("[render_mermaid] 完成。")


if __name__ == "__main__":
    main()