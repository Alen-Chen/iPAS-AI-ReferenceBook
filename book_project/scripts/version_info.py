#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""version_info.py — 每本書獨立版本號：依內容雜湊決定是否遞增。

供 build.py 與 build_epub.py 共用，於 PDF/EPUB 版權頁注入版本資訊。

規則：
  - 內容雜湊涵蓋章節 + 附錄 Markdown 與 title/subtitle/short_title；
    管線程式碼與樣板不計入（工具變更 ≠ 內容變更）。
  - 檔案清單（章節/附錄）新增、刪除或改名 → minor +1（patch 歸零）。
  - 檔案清單相同但雜湊不同（內容編輯）→ patch +1。
  - 皆相同 → 沿用，不變。major 升級請手動編輯 versions.yaml 的 version 欄位。
  - 首次建置（無狀態）以現行內容為 baseline（1.0.0），不遞增。
  - 候選版本僅在記憶體決定；建置成功後才由 commit_version() 寫回
    versions.yaml，建置失敗不污染狀態。
"""
from __future__ import annotations

import hashlib
import subprocess
from datetime import date
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
VERSIONS_PATH = PROJECT_DIR / "versions.yaml"

_VERSIONS_HEADER = (
    "# 每本書的版本狀態，由 build.py / build_epub.py 自動維護。\n"
    "# major 升級請手動編輯 version 欄位；content_hash / files 請勿手改。\n"
)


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


def _collect_inputs(book_cfg: dict) -> list[tuple[str, Path]]:
    """章節 + 附錄輸入檔案，依相對路徑排序，回傳 [(相對路徑, Path), ...]。"""
    source_dir = (PROJECT_DIR / book_cfg["source_dir"]).resolve()
    files: list[tuple[str, Path]] = []
    for glob in (book_cfg.get("chapter_glob"), book_cfg.get("appendix_glob")):
        if glob:
            for f in sorted(source_dir.glob(glob)):
                files.append((f.relative_to(source_dir).as_posix(), f))
    files.sort(key=lambda item: item[0])
    return files


def _content_hash(book_cfg: dict, files: list[tuple[str, Path]]) -> str:
    """章節/附錄位元組 + 書籍 metadata 的 SHA-256。"""
    h = hashlib.sha256()
    for rel, path in files:
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(path.read_bytes())
        h.update(b"\0")
    for key in ("title", "subtitle", "short_title"):
        h.update(str(book_cfg.get(key, "")).encode("utf-8"))
        h.update(b"\0")
    return f"sha256:{h.hexdigest()}"


def _load_versions() -> dict:
    if not VERSIONS_PATH.exists():
        return {}
    with open(VERSIONS_PATH, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, dict) else {}


def _save_versions(data: dict) -> None:
    with open(VERSIONS_PATH, "w", encoding="utf-8") as f:
        f.write(_VERSIONS_HEADER)
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)


def _parse_version(version: str) -> tuple[int, int, int]:
    try:
        parts = str(version).split(".")
        if len(parts) != 3:
            raise ValueError
        return tuple(int(p) for p in parts)  # type: ignore[return-value]
    except (ValueError, TypeError) as e:
        raise ValueError(
            f"versions.yaml 中版本號格式錯誤：{version!r}（應為 MAJOR.MINOR.PATCH）"
        ) from e


def _bump(version: str, kind: str) -> str:
    major, minor, patch = _parse_version(version)
    if kind == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def resolve_version(subject_id: str, book_cfg: dict) -> dict:
    """依內容雜湊決定本書版本（僅在記憶體決定，不寫檔）。

    回傳：
        {
            "version": str,        # 候選版本號
            "content_hash": str,   # 本次內容雜湊
            "files": list[str],    # 本次輸入檔案清單
            "bump_kind": str,      # "baseline" | "minor" | "patch" | "none"
            "needs_commit": bool,  # 建置成功後是否需寫回 versions.yaml
            "git_hash": str, "dirty": bool, "build_date": str,
            "version_line": str,   # 格式化版本行（中文）
        }
    """
    files = _collect_inputs(book_cfg)
    file_list = [rel for rel, _ in files]
    content_hash = _content_hash(book_cfg, files)
    state = _load_versions().get(subject_id)

    if state is None:
        version, bump_kind = "1.0.0", "baseline"
    elif not state.get("content_hash") or not state.get("files"):
        # 狀態不完整（如僅手動改過 version）：保留現有版本，只補記雜湊與清單。
        version, bump_kind = str(state.get("version", "1.0.0")), "baseline"
        _parse_version(version)  # 格式錯誤時直接報錯，不靜默重置
    elif state["files"] != file_list:
        version, bump_kind = _bump(str(state["version"]), "minor"), "minor"
    elif state["content_hash"] != content_hash:
        version, bump_kind = _bump(str(state["version"]), "patch"), "patch"
    else:
        version, bump_kind = str(state["version"]), "none"

    git_hash, dirty = _git_info()
    build_date = date.today().isoformat()
    version_line = f"版本 {version} · 建置 {build_date} · 原始碼 {git_hash}"
    if dirty:
        version_line += "-dirty"

    return {
        "version": version,
        "content_hash": content_hash,
        "files": file_list,
        "bump_kind": bump_kind,
        "needs_commit": bump_kind != "none",
        "git_hash": git_hash,
        "dirty": dirty,
        "build_date": build_date,
        "version_line": version_line,
    }


def commit_version(subject_id: str, info: dict) -> None:
    """建置成功後將候選版本寫回 versions.yaml。"""
    data = _load_versions()
    data[subject_id] = {
        "version": info["version"],
        "content_hash": info["content_hash"],
        "files": info["files"],
    }
    _save_versions(data)
