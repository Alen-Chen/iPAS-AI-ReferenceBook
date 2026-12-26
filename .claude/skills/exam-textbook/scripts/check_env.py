#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_env.py — Linux environment check for the exam-textbook skill.

Linux only by design. Reports PASS / FAIL / PENDING for each tool the
publishing pipeline needs and exits 1 if any check FAILs. PENDING items
(e.g. mmdc before `npm install`) do not fail the run.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

PASS, FAIL, PENDING = "PASS", "FAIL", "PENDING"


def _which(name: str):
    return shutil.which(name)


def _run(cmd: list[str]) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    except Exception:
        return ""
    return (r.stdout or "") + (r.stderr or "")


def check_python() -> tuple[str, str]:
    v = sys.version_info
    return (PASS if v >= (3, 12) else FAIL, f"python {v.major}.{v.minor}.{v.micro}")


def check_tool(name: str) -> tuple[str, str]:
    path = _which(name)
    return (PASS if path else FAIL, path or f"{name} not found on PATH")


def check_font() -> tuple[str, str]:
    if not _which("fc-list"):
        return (FAIL, "fc-list (fontconfig) not found")
    out = _run(["fc-list", ":", "family"])
    ok = any("Noto Sans CJK" in line for line in out.splitlines())
    if ok:
        return (PASS, "Noto Sans CJK present")
    return (PENDING, "Noto Sans CJK not found — install Noto CJK fonts (see references/08-linux-setup.md)")


def check_mmdc() -> tuple[str, str]:
    path = _which("mmdc")
    if path:
        return (PASS, path)
    return (PENDING, "mmdc not on PATH — run `npm install` in book_project/tools/mermaid")


def check_pypi() -> tuple[str, str]:
    try:
        import yaml  # noqa: F401
    except ImportError:
        return (PENDING, "PyYAML not importable — pip install -r book_project/requirements.txt")
    return (PASS, "PyYAML importable")


def main() -> int:
    if os.name != "posix":
        print(f"{FAIL}  platform: this skill is Linux only (os.name={os.name!r})")
        return 1
    checks = [
        ("platform", lambda: (PASS, sys.platform)),
        ("python3 >= 3.12", check_python),
        ("git", lambda: check_tool("git")),
        ("typst", lambda: check_tool("typst")),
        ("node", lambda: check_tool("node")),
        ("npm", lambda: check_tool("npm")),
        ("pdffonts (poppler-utils)", lambda: check_tool("pdffonts")),
        ("pdftoppm (poppler-utils)", lambda: check_tool("pdftoppm")),
        ("Noto CJK font", check_font),
        ("PyYAML", check_pypi),
        ("mmdc", check_mmdc),
    ]
    failures = 0
    for name, fn in checks:
        try:
            status, detail = fn()
        except Exception as exc:  # noqa: BLE001
            status, detail = FAIL, str(exc)
        if status == FAIL:
            failures += 1
        print(f"{status:7}  {name}: {detail}")
    if failures:
        print(f"[check_env] {failures} FAIL — fix before scaffolding/building.")
        return 1
    print("[check_env] OK (PENDING items are informational).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
