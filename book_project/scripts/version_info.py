#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""version_info.py — 版本資訊：從 config 讀取版本號，並結合 git 來源與建置日期。

供 build.py 與 build_epub.py 共用，於 PDF/EPUB 版權頁注入版本資訊。
"""
from __future__ import annotations

import subprocess
from datetime import date


def _git_info() -> tuple[str, bool]:
    """取得 git 短 hash 與 working tree 是否 dirty。git 不可用時回傳 ("unknown", False)。"""
    try:
        hash_result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=5,
        )
        git_hash = hash_result.stdout.strip() if hash_result.returncode == 0 else "unknown"

        dirty_result = subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True, text=True, timeout=5,
        )
        dirty = bool(dirty_result.stdout.strip()) if dirty_result.returncode == 0 else False

        return git_hash, dirty
    except Exception:
        return "unknown", False


def get_version_info(config: dict) -> dict:
    """回傳版本資訊字典，供 build.py / build_epub.py 注入版權頁。

    回傳：
        {
            "version": str,       # 版本號（來自 config，預設 "1.0.0"）
            "git_hash": str,      # git 短 hash
            "dirty": bool,        # working tree 是否有未提交變更
            "build_date": str,    # 建置日期（YYYY-MM-DD）
            "version_line": str,  # 格式化版本行（中文）
        }
    """
    version = config.get("version", "1.0.0")
    git_hash, dirty = _git_info()
    build_date = date.today().isoformat()

    # 格式化版本行
    version_line = f"版本 {version} · 建置 {build_date} · 原始碼 {git_hash}"
    if dirty:
        version_line += "-dirty"

    return {
        "version": version,
        "git_hash": git_hash,
        "dirty": dirty,
        "build_date": build_date,
        "version_line": version_line,
    }