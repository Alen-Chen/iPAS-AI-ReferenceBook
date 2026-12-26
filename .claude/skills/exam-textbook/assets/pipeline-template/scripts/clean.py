#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""clean.py — 清除建置生成產物；來源／腳本／設定一律不動。

清除範圍（皆可由 build.py／analyze.py／validate.py 自 Markdown 重產，
與根目錄 .gitignore「生成之中間產物不入版控」邊界一致）：
    subjects/<id>/chapters/         Markdown→Typst 章節檔
    subjects/<id>/book_print.typ    組裝檔（印刷版）
    subjects/<id>/book_preview.typ  組裝檔（預覽版）
    subjects/<id>/output/           book_print.pdf／book_preview.pdf／book.epub
    subjects/<id>/reports/          analyze.py／validate.py 報告（可重產）
    preview_renders/                視覺檢查 PNG（僅「全部」模式清除）

未觸及：原始 Markdown、templates/、config.yaml、scripts/。

用法：
    python3 clean.py                     # 清除全部科目＋預覽渲染
    python3 clean.py --subject subject1  # 僅清除科目一
    python3 clean.py --dry-run           # 僅列出將清除的產物，不實際刪除
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
CONFIG_PATH = PROJECT_DIR / "config.yaml"

# 每科目清除的生成產物（相對於 subjects/<id>/）
_SUBJECT_ARTIFACTS = ["chapters", "book_print.typ", "book_preview.typ", "output", "reports"]


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def collect_subject_targets(subject_id: str) -> list[Path]:
    subj = PROJECT_DIR / "subjects" / subject_id
    return [subj / rel for rel in _SUBJECT_ARTIFACTS]


def remove_path(path: Path, dry_run: bool) -> bool:
    """刪除檔案或目錄；不存在回傳 False。dry_run 只回報不刪除。"""
    if not (path.is_dir() or path.is_file()):
        return False
    if not dry_run:
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", help="僅清除指定科目；未指定則清除全部科目")
    ap.add_argument("--dry-run", action="store_true",
                    help="僅列出將清除的產物，不實際刪除")
    args = ap.parse_args()

    config = load_config()
    if args.subject and args.subject not in config["books"]:
        print(f"未知科目：{args.subject}（可用：{', '.join(config['books'])}）", file=sys.stderr)
        sys.exit(1)
    subjects = [args.subject] if args.subject else list(config["books"].keys())

    targets: list[Path] = []
    for sid in subjects:
        targets.extend(collect_subject_targets(sid))
    # preview_renders 為跨科目共用，僅在清除全部科目時一併清除
    if not args.subject:
        targets.append(PROJECT_DIR / "preview_renders")

    verb = "將清除" if args.dry_run else "已清除"
    removed = [p for p in targets if remove_path(p, args.dry_run)]

    if removed:
        print(f"[clean] {verb} {len(removed)} 項生成產物：")
        for p in removed:
            print(f"  - {p.relative_to(PROJECT_DIR)}")
    else:
        print("[clean] 無生成產物需清除。")
    print("[clean] 未觸及：原始 Markdown、templates/、config.yaml、scripts/。")


if __name__ == "__main__":
    main()