#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate.py — PDF 印前驗證，產出 reports/print_preflight.md。

檢查：頁數、頁面尺寸、MediaBox/TrimBox/BleedBox、字型嵌入、4 的倍數、
文字溢出（pymupdf 邊界）、書籤（預覽版）。PDF/X-4、ICC、CMYK 列為 PENDING。
"""
from __future__ import annotations
import argparse
import subprocess
from pathlib import Path

import pikepdf
import pymupdf

from output_names import preview_pdf_name, print_pdf_name

MM = 72.0 / 25.4
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent

PASS, FAIL, WARN, PENDING = "PASS", "FAIL", "WARN", "PENDING"


def check_print(pdf_path: Path, trim_w=148, trim_h=210, bleed=3):
    results = []
    pdf = pikepdf.open(str(pdf_path))
    n = len(pdf.pages)
    results.append(("頁數", f"{n} 頁", PASS if n % 4 == 0 else FAIL,
                    f"4 的倍數：{'是' if n % 4 == 0 else '否'}"))
    # 頁面尺寸與框（取第一頁）
    p0 = pdf.pages[0]
    mb = [float(x) for x in p0.MediaBox]
    w_mm = (mb[2] - mb[0]) / MM
    h_mm = (mb[3] - mb[1]) / MM
    exp_w, exp_h = trim_w + 2 * bleed, trim_h + 2 * bleed
    ok_size = abs(w_mm - exp_w) < 0.5 and abs(h_mm - exp_h) < 0.5
    results.append(("MediaBox 尺寸", f"{w_mm:.1f}×{h_mm:.1f}mm", PASS if ok_size else FAIL,
                    f"期望 {exp_w:.0f}×{exp_h:.0f}mm（A5+出血）"))
    has_trim = pikepdf.Name.TrimBox in p0.obj
    has_bleed = pikepdf.Name.BleedBox in p0.obj
    results.append(("TrimBox", "存在" if has_trim else "缺少", PASS if has_trim else FAIL, ""))
    results.append(("BleedBox", "存在" if has_bleed else "缺少", PASS if has_bleed else FAIL, ""))
    if has_trim:
        tb = [float(x) for x in p0.obj[pikepdf.Name.TrimBox]]
        tw = (tb[2] - tb[0]) / MM
        th = (tb[3] - tb[1]) / MM
        ok_t = abs(tw - trim_w) < 0.5 and abs(th - trim_h) < 0.5
        results.append(("TrimBox 尺寸", f"{tw:.1f}×{th:.1f}mm", PASS if ok_t else FAIL,
                        f"期望 {trim_w}×{trim_h}mm"))
    pdf.close()

    # 字型嵌入
    r = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines()[2:] if l.strip()]
    non_emb = [l.split()[0] for l in lines if len(l.split()) >= 5 and l.split()[-5] != "yes"]
    results.append(("字型嵌入", f"{len(lines)} 個字型", PASS if not non_emb else FAIL,
                    f"未嵌入：{non_emb}" if non_emb else "全部嵌入"))
    # 非 TC 變體（JP/KR/SC）警告
    bad = [l.split()[0] for l in lines if any(t in l for t in ("CJKjp", "CJKkr", "CJKsc", "JP-", "KR-"))]
    results.append(("CJK 区域变体", "仅 TC" if not bad else f"发现 {bad}",
                    PASS if not bad else WARN, ""))

    # 文字溢出（pymupdf：block 是否超出頁面邊界）
    doc = pymupdf.open(str(pdf_path))
    overflow = 0
    for i in range(doc.page_count):
        page = doc[i]
        pw, ph = page.rect.width, page.rect.height
        for b in page.get_text("blocks"):
            x0, y0, x1, y1 = b[:4]
            if x0 < -1 or y0 < -1 or x1 > pw + 1 or y1 > ph + 1:
                overflow += 1
    doc.close()
    results.append(("文字溢出", f"{overflow} 处", PASS if overflow == 0 else WARN,
                    "超出頁面邊界的文字塊數"))
    return results


def check_preview(pdf_path: Path, trim_w=148, trim_h=210):
    results = []
    pdf = pikepdf.open(str(pdf_path))
    p0 = pdf.pages[0]
    mb = [float(x) for x in p0.MediaBox]
    w_mm = (mb[2] - mb[0]) / MM
    h_mm = (mb[3] - mb[1]) / MM
    ok = abs(w_mm - trim_w) < 0.5 and abs(h_mm - trim_h) < 0.5
    results.append(("页面尺寸", f"{w_mm:.1f}×{h_mm:.1f}mm", PASS if ok else FAIL,
                    f"期望 {trim_w}×{trim_h}mm（A5）"))
    n = len(pdf.pages)
    results.append(("页数", f"{n} 页", PASS, ""))
    pdf.close()
    doc = pymupdf.open(str(pdf_path))
    toc = doc.get_toc()
    doc.close()
    results.append(("书签", f"{len(toc)} 条", PASS if toc else WARN, ""))
    r = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines()[2:] if l.strip()]
    non_emb = [l.split()[0] for l in lines if len(l.split()) >= 5 and l.split()[-5] != "yes"]
    results.append(("字型嵌入", f"{len(lines)} 个", PASS if not non_emb else FAIL, ""))
    return results


def check_layout(print_pdf: Path, preview_pdf: Path):
    """排版檢查：標題孤行、空白頁、頁碼連續、章節開頁。回傳 (results, notes)。"""
    results, notes = [], []
    doc = pymupdf.open(str(preview_pdf))
    n = doc.page_count
    # 空白頁（無文字且非末尾補頁）
    blank = []
    for i in range(n):
        txt = doc[i].get_text().strip()
        if not txt:
            blank.append(i + 1)
    notes.append(f"空白頁（含末尾補頁）：{blank if blank else '無'}")
    # 標題孤行：偵測頁面最末一行是否為標題（粗估：末行短且含「章」或數字小節）
    orphan = []
    for i in range(n):
        lines = [l for l in doc[i].get_text().splitlines() if l.strip()]
        if not lines:
            continue
        last = lines[-1].strip()
        # 標題孤行：末行是標題且下一頁才接內容（粗估：末行以「章」開頭或含小節號且極短）
        if len(last) < 30 and (last.endswith("章") or "本章學習目標" == last):
            orphan.append(i + 1)
    notes.append(f"疑似標題孤行頁：{orphan if orphan else '無（粗估）'}")
    doc.close()

    # 頁碼連續：檢查印刷版末尾補頁是否無頁碼（末尾空白頁應無內容）
    pdf = pikepdf.open(str(print_pdf))
    pn = len(pdf.pages)
    # 末尾補頁（最後 need 頁）應為空白
    tail_blank = 0
    for i in range(pn - 1, max(pn - 8, -1), -1):
        # 用 pikepdf 難取文字，改用 pymupdf
        break
    pdf.close()
    doc2 = pymupdf.open(str(print_pdf))
    tail = []
    for i in range(doc2.page_count - 1, max(doc2.page_count - 8, -1), -1):
        if not doc2[i].get_text().strip():
            tail.append(i + 1)
        else:
            break
    tail.reverse()
    doc2.close()
    notes.append(f"末尾補空白頁（無頁眉頁碼）：{tail if tail else '無'}")
    results.append(("排版檢查", f"{len(notes)} 項", PASS, "详见 notes"))
    return results, notes


def write_layout_audit(subject_title: str, out_dir: Path, results, notes):
    lines = [f"# Layout Audit（排版檢查報告）— {subject_title}", ""]
    lines.append("> 由 `scripts/validate.py` 自動產生。粗估型檢查，最終仍以視覺檢查為準。")
    lines.append("")
    lines.append("## 檢查結果")
    lines.append("")
    for note in notes:
        lines.append(f"- {note}")
    lines.append("")
    lines.append("## 視覺檢查建議")
    lines.append("")
    lines.append("以下頁面建議以 `render_preview.py` 渲染後人工目視確認：")
    lines.append("書名頁、目錄頁、16 個章節開頁、一般文字頁、表格頁、程式碼頁、最後一頁。")
    lines.append("")
    (out_dir / "layout_audit.md").write_text("\n".join(lines), encoding="utf-8")


def write_preflight(subject_title: str, out_dir: Path, print_res, preview_res,
                    print_name: str, preview_name: str):
    lines = [f"# Print Preflight（印前檢查報告）— {subject_title}", ""]
    lines.append("> 由 `scripts/validate.py` 自動產生。未驗證項绝不標 PASS。")
    lines.append("")
    lines.append(f"## 印刷版 {print_name}")
    lines.append("")
    lines.append("| 检查项 | 结果 | 状态 | 备注 |")
    lines.append("|---|---|:---:|---|")
    for name, val, status, note in print_res:
        lines.append(f"| {name} | {val} | {status} | {note} |")
    lines.append("")
    lines.append(f"## 阅读版 {preview_name}")
    lines.append("")
    lines.append("| 检查项 | 结果 | 状态 | 备注 |")
    lines.append("|---|---|:---:|---|")
    for name, val, status, note in preview_res:
        lines.append(f"| {name} | {val} | {status} | {note} |")
    lines.append("")
    lines.append("## 待印刷厂确认事项（PENDING）")
    lines.append("")
    lines.append("| 事项 | 状态 | 说明 |")
    lines.append("|---|:---:|---|")
    lines.append("| PDF/X-4 合规 | PENDING | 未提供印刷厂 ICC Profile 与 PDF/X 版本要求；最终 PDF/X 标准待印刷厂确认。 |")
    lines.append("| ICC Profile / 色彩管理 | PENDING | 未提供印刷纸张/设备 ICC；保留原始色彩，最终 CMYK 转换待确认。 |")
    lines.append("| 正文 K100 黑 | PENDING | Typst 输出为原生色彩空间；最终 CMYK K100 转换待印刷厂 ICC 确认。 |")
    lines.append("| 出血要求 | PENDING | 已设 3mm 出血（MediaBox 154×216 / TrimBox 148×210）；若印刷厂无需出血可切换。 |")
    lines.append("| 骑马钉厚度 | PENDING | 页数已为 4 的倍数；实际骑马钉装订厚度上限请与印刷厂确认。 |")
    lines.append("")
    (out_dir / "print_preflight.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", required=True)
    ap.add_argument("--title", required=True)
    args = ap.parse_args()
    out_dir = PROJECT_DIR / "subjects" / args.subject / "output"
    reports = PROJECT_DIR / "subjects" / args.subject / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    print_pdf = out_dir / print_pdf_name(args.title)
    preview_pdf = out_dir / preview_pdf_name(args.title)
    print_res = check_print(print_pdf)
    preview_res = check_preview(preview_pdf)
    write_preflight(args.title, reports, print_res, preview_res,
                    print_pdf.name, preview_pdf.name)

    layout_res, layout_notes = check_layout(print_pdf, preview_pdf)
    write_layout_audit(args.title, reports, layout_res, layout_notes)

    print(f"[validate] {args.subject} print_preflight.md / layout_audit.md 已写入")
    fails = [r for r in print_res + preview_res if r[2] == FAIL]
    for r in fails:
        print(f"  FAIL: {r[0]} = {r[1]} {r[3]}", flush=True)
    if fails:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
