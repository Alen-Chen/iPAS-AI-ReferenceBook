# Active Context

> Last updated: 2026-12-26 (HEAD `4970110`, working tree uncommitted;
> Subject 1 GitHub LaTeX math conversion complete and rebuilt — 500 pp print /
> 500 pp preview + EPUB; decisions #19–23)

## Current State

- **All 5 subjects have 80 chapters, course outlines, TOCs, and 附錄 A; current
  PDF + EPUB artifacts exist:**
  - Subject 1: 16 chapters + 附錄 A + 249 習題 cards (5 sets tracked) → 500 pp print / 500 pp preview / EPUB
  - Subject 2: 16 chapters + 附錄 A + 250 習題 cards (5 sets) → 528 pp print / 525 pp preview / EPUB
  - Subject 3: 16 chapters + 附錄 A + 150 習題 cards (3 sets) → 456 pp print / 455 pp preview / EPUB
  - Subject 4: 16 chapters + 附錄 A + 150 習題 cards (3 sets) → 484 pp print / 484 pp preview / EPUB
  - Subject 5: 16 chapters + 附錄 A + 150 習題 cards (3 sets) → 484 pp print / 483 pp preview / EPUB
- **Exam tracker vs. source audit:** `/mnt/sdcard/IPAS_AI_考古題/_pipeline/RESUME.md`
  records 19/19 sets (950 questions), but current Markdown contains **949
  `:::exam` cards in 73 chapters** (S1 249; S2 250; S3/S4/S5 150 each).
  `115年第一次, 第17題` is absent from Subject 1 ch.6 after the revision;
  reconcile before claiming 950 questions are embedded.
- **Subject 1 editorial revision** (commits `3269192`, `6849c85`): chapters 1–9,
  the TOC, and course outline were revised; ch.7/8 are now `統計基礎` and
  `統計方法`.
- **附錄 A「課後練習參考答案」exists for all 5 subjects** (decision #13); each TOC's
  ## 附錄 lists only 附錄 A
- **Typography aligned to the Chinese technical-book spec + EPUB 3 pipeline added**
  (decisions #19–21): PDF/X-3 candidate generation removed; `build_epub.py` +
  `epub.css` produce EPUB 3 for all 5 subjects; current preflight reports show
  0 text overflows, fonts embedded, CJK TC-only.
- **Versioned publishing metadata** (decision #22): `config.yaml` has version
  1.0.0; `version_info.py` adds version/build date/Git hash/dirty marker to
  PDF/EPUB outputs. PDFs record build source `5578d8c`, whose tree is identical
  to HEAD `6849c85`.
- **Mermaid diagrams standardized** (decision #14): 56 chapter files use
  ```mermaid; one legacy ```flow block remains in Subject 2 ch.3.
- **Subject 1 math conversion** (decision #23, 2026-12-26): all 16 chapters,
  附錄 A, TOC, and course outline now use GitHub LaTeX math (`$...$` /
  `$$...$$`); `md2typst.py` converts via Pandoc to Typst and `build_epub.py`
  enables `tex_math_dollars` + MathML. Subject 1 rebuilt and validated
  (`analyze.py --check` 0 errors; Typst/PDF/EPUB residual-math checks clean;
  only `NT\$5,000` currency escapes remain). Subjects 2–5 still use
  Unicode/plain-text math.
- **Git**: HEAD = `4970110` ("Change ch6 title"); the working tree contains
  88 uncommitted modified files (including this memory-bank update and prior
  uncommitted edits across subjects), so do not treat HEAD as the current
  source state.
- **Working directory**: `/mnt/sdcard/IPAS_AI` (the repo root; the memory bank
  lives in `memory-bank/`)

## Active Decisions

- **Decision #19**: PDF/X-3 candidate generation removed from the pipeline
- **Decision #20**: Typography aligned to the Chinese technical-book spec
  (fonts/sizes); `FONTS.md` + `QA_CHECKLIST.md` added
- **Decision #21**: EPUB 3 pipeline added (`build_epub.py` + `templates/epub.css`)
- **Decision #22**: Subject 1 editorial revision and versioned PDF/EPUB metadata
- **Decision #23**: Subject 1 math expressions converted to GitHub LaTeX
  (`$...$` / `$$...$$`) with Pandoc Typst + MathML EPUB support

## Open Issues

1. **Exam-card count mismatch**: the tracker records 19 sets/950 questions, but
   the current source has 949 cards; `115年第一次, 第17題` is missing from
   Subject 1 ch.6. Reconcile the source and tracker before marking the question
   bank complete.
2. **Printer confirmations pending** (PENDING in `print_preflight.md`): PDF/X
   version, ICC profile, K100 CMYK, bleed, saddle-stitch thickness.
3. **Legacy ```flow block**: Subject 2 ch.3 still contains a ```flow block;
   convert to ```mermaid or leave as-is (it renders as a plain code block).
4. **Stale documentation**: `book_project/README.md` still describes a
   2-subject/pre-EPUB pipeline and `requirements.txt` has a Python-version
   comment mismatch. The root `README.md` also still links the pre-rename
   Subject 1 ch.7/8 filenames/titles.
5. **Optional**: rewrite 習題 解講/補充知識點 to full high-school-graduate level
   (the 2026-12-10 pass updated section intros/framing only).
6. **Optional**: extend the GitHub LaTeX math convention (decision #23) to
   Subjects 2–5, which still use Unicode/plain-text math; rebuild and validate
   each subject after conversion.

## Recently Modified Files

- `book_project/config.yaml`, `scripts/build.py`, `scripts/build_epub.py`,
  `scripts/md2typst.py`, and new `scripts/version_info.py` (2026-12-20:
  version metadata and chapter-preamble quote handling; decision #22)
- Subject 1 TOC, course outline, chapters 1–9, and 附錄 A (commits `3269192`,
  `6849c85`; chapters 7/8 renamed to `統計基礎` / `統計方法`)
- `book_project/subjects/subject{1..5}/output/book_print.pdf` + `book_preview.pdf`
  + `book.epub` (rebuilt 2026-12-20; PDF metadata source `5578d8c`, tree matches HEAD)
- Earlier EPUB/typography files: `build_epub.py`, `render_mermaid.py`,
  `templates/epub.css`, `FONTS.md`, and `QA_CHECKLIST.md`
- All five `科目X_附錄_課後練習參考答案.md` files (2026-12-12/13)
- Subject 1: all 16 chapters, 附錄 A, TOC, and course outline (GitHub LaTeX
  math conversion, 2026-12-26); `book_project/scripts/md2typst.py` and
  `scripts/build_epub.py` (Pandoc Typst / `tex_math_dollars` + MathML math
  support); Subject 1 outputs rebuilt at 500 pp print / 500 pp preview + EPUB
- `memory-bank/*.md` (2026-12-26 memory-bank sync)

## Current Session

- **Task**: Update the memory bank to reflect the current project state
- **Status**: Synchronization complete — HEAD `4970110`, Subject 1 GitHub
  LaTeX math conversion, 500 pp print / 500 pp preview + EPUB rebuild, and
  decision #23 recorded. The working tree remains uncommitted (88 modified
  files at sync time); this memory-bank edit is part of that uncommitted state.
- **Next steps**: Reconcile the missing exam card, refresh the stale README
  links/documentation, optionally extend GitHub LaTeX math to Subjects 2–5,
  and review/commit the working tree if desired.
