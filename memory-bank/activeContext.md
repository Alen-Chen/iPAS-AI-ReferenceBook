# Active Context

> Last updated: 2026-12-20 (synced after all 19 past-exam sets landed,
> 附錄 A for all 5 subjects, typography-spec alignment + EPUB 3 pipeline,
> and a full 5-subject PDF + EPUB rebuild; decisions #19–21)

## Current State

- **All 5 subjects' reference books are complete and built** (PDF + EPUB):
  - Subject 1: 16 chapters + 附錄 A + 250 習題 (5 sets) → 500 pp print / 499 pp preview / EPUB
  - Subject 2: 16 chapters + 附錄 A + 250 習題 (5 sets) → 528 pp print / 525 pp preview / EPUB
  - Subject 3: 16 chapters + 附錄 A + 150 習題 (3 sets) → 456 pp print / 454 pp preview / EPUB
  - Subject 4: 16 chapters + 附錄 A + 150 習題 (3 sets) → 484 pp print / 484 pp preview / EPUB
  - Subject 5: 16 chapters + 附錄 A + 150 習題 (3 sets) → 484 pp print / 483 pp preview / EPUB
- **All 19 past-exam sets (950 questions) embedded** in 73 chapters (decision #15);
  the tracker `/mnt/sdcard/IPAS_AI_考古題/_pipeline/RESUME.md` shows 19/19 complete
- **附錄 A「課後練習參考答案」exists for all 5 subjects** (decision #13); each TOC's
  ## 附錄 lists only 附錄 A
- **Typography aligned to the Chinese technical-book spec + EPUB 3 pipeline added**
  (decisions #19–21): PDF/X-3 candidate generation removed; `build_epub.py` +
  `epub.css` produce valid EPUB 3 for all 5 subjects; full 5-subject PDF + EPUB
  rebuild 2026-12-20 — all 5 subjects 0 text overflows, fonts embedded, CJK TC-only
- **Mermaid diagrams standardized** (decision #14): all flowcharts rewritten; the
  interim ```flow mechanism was removed from `md2typst.py`
- **Git**: HEAD = `eebed01` ("Align typography to Chinese technical book spec and
  add EPUB 3 pipeline", 2026-12-20), **1 commit ahead of `origin/main` (`af911ee`)**
  — not yet pushed. Working tree clean.
- **Working directory**: `/mnt/sdcard/IPAS_AI` (the repo root; the memory bank
  lives in `memory-bank/`)

## Active Decisions

- **Decision #19**: PDF/X-3 candidate generation removed from the pipeline
- **Decision #20**: Typography aligned to the Chinese technical-book spec
  (fonts/sizes); `FONTS.md` + `QA_CHECKLIST.md` added
- **Decision #21**: EPUB 3 pipeline added (`build_epub.py` + `templates/epub.css`)

## Open Issues

1. **Subject 5 overflow WARNs — RESOLVED**: the 2026-12-20 typography-spec
   alignment fixed the two `layout_audit.md` WARNs (ch.13 13.2.2 table, ch.15
   15.2.2 table); the current `print_preflight.md` reports **0 text overflows**
   for all 5 subjects.
2. **Unpushed commit**: `eebed01` is 1 commit ahead of `origin/main` — push when
   ready.
3. **Printer confirmations pending** (PENDING in `print_preflight.md`): PDF/X
   version, ICC profile, K100 CMYK, bleed, saddle-stitch thickness.
4. **Legacy ```flow block**: 1 file still contains a ```flow block (Subject 2
   ch.3) — convert to ```mermaid or leave as-is (the flow mechanism was removed
   from `md2typst.py`, so it now renders as a plain code block).
5. **`book_project/README.md` is stale**: still describes a 2-subject scope and
   pre-EPUB pipeline; `requirements.txt` Python-version comment needs fixing.
6. **Optional**: rewrite 習題 解講/補充知識點 to full high-school-graduate level
   (the 2026-12-10 pass updated section intros/framing only).

## Recently Modified Files

- `book_project/scripts/build_epub.py` (new, EPUB 3 pipeline)
- `book_project/scripts/md2typst.py` (typography-spec alignment; flow mechanism removed)
- `book_project/scripts/render_mermaid.py` (Mermaid rendering)
- `book_project/templates/epub.css` (new, EPUB styling)
- `book_project/FONTS.md`, `book_project/QA_CHECKLIST.md` (new)
- `book_project/subjects/subject{1..5}/output/book_print.pdf` + `book_preview.pdf` + `book.epub` (rebuilt 2026-12-20)
- `科目一_人工智慧基礎概論/科目一_附錄_課後練習參考答案.md` (2026-12-12)
- `科目二_生成式AI應用與規劃/科目二_附錄_課後練習參考答案.md` (2026-12-13)
- `科目三_巨資資料分析與應用/科目三_附錄_課後練習參考答案.md` (2026-12-13)
- `科目四_大數據處理分析與應用/科目四_附錄_課後練習參考答案.md` (2026-12-13)
- `科目五_機器學習技術與應用/科目五_附錄_課後練習參考答案.md` (2026-12-13)
- `科目一_人工智慧基礎概論/科目一_參考書_第{一..十六}章_*.md` (2026-12-12, 習題 + 附錄 A pointer notes)
- `科目二_生成式AI應用與規劃/科目二_參考書_第{一..十六}章_*.md` (2026-12-13, 習題 + 附錄 A pointer notes)
- `科目三_巨資資料分析與應用/科目三_參考書_第{一..十六}章_*.md` (2026-12-13, 習題 + 附錄 A pointer notes)
- `科目四_大數據處理分析與應用/科目四_參考書_第{一..十六}章_*.md` (2026-12-13, 習題 + 附錄 A pointer notes)
- `科目五_機器學習技術與應用/科目五_參考書_第{一..十六}章_*.md` (2026-12-13, 習題 + 附錄 A pointer notes)
- `memory-bank/progress.md`, `memory-bank/activeContext.md`, `memory-bank/projectbrief.md`,
  `memory-bank/productContext.md`, `memory-bank/README.md`, `memory-bank/systemPatterns.md`,
  `memory-bank/techContext.md` (2026-12-20, memory-bank sync)

## Current Session

- **Task**: Update the memory bank to reflect the current project state
- **Status**: In progress — syncing all memory-bank files to the verified
  2026-12-20 state (19 exam sets, EPUB pipeline, typography alignment,
  current page counts, git HEAD `eebed01`)
- **Next steps**: Finish syncing `projectbrief.md`, `productContext.md`,
  `README.md`, `systemPatterns.md`, `techContext.md`; then commit the
  memory-bank update
