#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""output_names.py — 輸出檔名：以書名識別各科目產物。

    印刷版：{書名}_印刷版.pdf
    閱讀版：{書名}_預覽版.pdf
    EPUB：  {書名}.epub

書名中的全形冒號「：」與路徑分隔符轉為底線，避免檔名問題。
供 build.py / build_epub.py / validate.py 共用，確保三者一致。
"""
from __future__ import annotations


def sanitize_title(title: str) -> str:
    return title.replace("：", "_").replace("/", "_").replace("\\", "_")


def print_pdf_name(title: str) -> str:
    return f"{sanitize_title(title)}_印刷版.pdf"


def preview_pdf_name(title: str) -> str:
    return f"{sanitize_title(title)}_預覽版.pdf"


def epub_name(title: str) -> str:
    return f"{sanitize_title(title)}.epub"
