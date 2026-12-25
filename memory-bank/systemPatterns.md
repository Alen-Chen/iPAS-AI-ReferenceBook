# System Patterns & Authoring Conventions

## File Naming Conventions

- Chapter files: `科目X_參考書_第Y章_標題.md` (Y is a Chinese numeral:
  一, 二, ... 十六). Subject 1 ch.6 is `科目一_參考書_第六章_數據分析.md`;
  ch.7/8 are `科目一_參考書_第七章_統計基礎.md` and
  `科目一_參考書_第八章_統計方法.md` (renamed in commit `3269192`); keep
  TOC, course-outline, and README links aligned.
- Course outline: `科目X_科目名稱_課程大綱.md`.
- Reference-book TOC: `科目X_科目名稱_參考書目錄.md`.
- All live inside their subject folder: `科目一_人工智慧基礎概論/`,
  `科目二_生成式AI應用與規劃/`, `科目三_人工智慧技術應用規劃/`,
  `科目四_大數據處理分析與應用/`, or `科目五_機器學習技術與應用/`.

## Standard Chapter Anatomy

1. `# 第Y章 標題` (chapter title)
2. Intro blockquote: corresponding course week, corresponding official-guide
   section, version note.
3. `## 本章學習目標` (learning objectives; extended objectives carry the
   extended marker — `<mark>延伸</mark>` in current chapters, 〔延伸〕 in
   older Subject 2 files).
4. Body sections numbered `## Y.Z 節名` with subsections `### Y.Z.W`.
5. Chapter-end `## 課後練習` exercises (renamed from `## 複習題` on
   2026-12-10) and, in the 73 chapters that carry past-exam questions,
   `## 習題` (renamed from `## 考古題例題`); case discussions per the TOC plan.

## Content Marking Conventions

- **Extended marker**: any content beyond the official study guide is tagged
  so readers can weigh exam priority. Junior chapters originally used
  〔延伸〕; all Subject 3-5 chapters and most Subject 1 chapters now use
  `<mark>延伸</mark>` (HTML mark tag, renders highlighted in Typst/HTML).
  Subject 2 still has 11 files using 〔延伸〕 — match the marker style
  already used in the subject folder you are editing.
- **Supplementary marker (2026-12-10)**: `<mark>補充</mark>` tags the
  `**補充知識點**` blocks inside 習題 (past-exam) 解講 (supplementary
  knowledge beyond the exam question itself); used in 71 current chapter files.
  Revised passages may omit the tag, so it is not a completeness check.
- **Chapter-end section names (2026-12-10)**: `## 課後練習` (author's
  exercises; formerly `## 複習題`) and `## 習題` (official past-exam
  questions; formerly `## 考古題例題`; decision #17). Numbered sections
  that merely contain the word 複習題 (e.g., `## 7.4 複習題強化練習`,
  Subject 2 ch.7/12) keep their original names. Body-text references to
  複習題 (引用聲明, TOC 題庫內容 descriptions, Subject 2 ch.16 mapping
  tables) **were renamed to 課後練習 on 2026-12-10** (71 replacements
  across 35 files; decision #18) — only the 6 `複習題強化練習` headings
  retain the word.
- **Errata corrections**: corrections from the official errata sheet are
  incorporated directly into the text; the outline/TOC note them where
  relevant.
- Tables are used for classifications and comparisons (e.g., Type I/II error
  table, the five adoption-evaluation criteria, the four adoption phases).

## Mathematical Expressions (2026-12-26, decision #23)

- Subject 1 (all 16 chapters, 附錄 A, TOC, and course outline) now uses
  GitHub LaTeX math: inline `$...$` and display `$$...$$` on their own lines,
  rendered by GitHub/MathJax, converted to Typst by `md2typst.py` via Pandoc,
  and to MathML by `build_epub.py`.
- Use LaTeX for Greek letters, sub/superscripts, fractions, sums, roots,
  inequalities, conditionals (`\mid`), and absolute values (`\lvert...\rvert`).
  Keep Chinese inside math only via `\text{...}` when the expression needs it.
- Do **not** convert conceptual `＝` definitions, workflow `×`, code, Mermaid
  blocks, URLs, or currency (`NT$5,000`) into math. In tables, prefer `\mid`
  / `\lvert` over a raw `|` so table-column splitting stays unambiguous.
- Subjects 2–5 still contain Unicode/plain-text math and are not yet converted
  to this convention.

## Diagram Convention (2026-12-10)

- All flowcharts/process diagrams are written as ```mermaid fenced blocks in
  the chapter Markdown (56 chapter files across the 5 subjects).
- The publishing pipeline renders them to PNG via `@mermaid-js/mermaid-cli`
  (`render_mermaid.py`, scale 6 ≈ 300+ DPI) with content-hash incremental
  caching into `subjects/<id>/assets/mermaid/<hash>.png` (gitignored);
  `build.py` auto-renders before compiling and aborts on failure;
  `md2typst.py` embeds each diagram as a Typst `image()` with a
  document-relative path (`../assets/mermaid/<hash>.png`).
- The Mermaid font is Noto Sans CJK TC (`tools/mermaid/mermaid-config.json`).
- History: ```text ASCII art → ```flow fences (commit `db243a92`, interim
  native-Typst shapes) → ```mermaid (decision #14). The ```flow converter was
  removed from `md2typst.py`; one legacy ```flow block remains (Subject 2
  ch.3) and currently degrades to a plain code block — convert it on sight.
  Unused `flow-node`/`flow-edge`/`flow-arrow` definitions still sit in
  `templates/styles.typ`.

## Past-Exam Question Sections (習題, layout redesigned 2026-12-10, decision #18)

- Official past-exam questions are embedded **inside the chapter files** they
  relate to (not separate question-bank files), as a `## 習題` section near
  the chapter end (73 chapters carry the section; heading renamed from
  `## 考古題例題` on 2026-12-10). The current source audit finds 949 cards;
  `115年第一次, 第17題` is missing from Subject 1 ch.6 and is tracked as an open
  reconciliation issue.
- **Layout**: questions are numbered **sequentially (1, 2, 3…) within each
  chapter**; the former `### <exam-session>` group headings are **removed**.
  Each question carries a **source annotation after the stem**:
  `[114年第四次, 第9題]` (exam session + original exam-question number).
- **Markdown form**: each question is a `:::exam <seq> [<source>]` fenced
  container holding the question stem, then options `（A）`–`（D）` with **no
  `- ` bullet**, closed by `:::`. `md2typst.py` renders it as
  `#exam-question(seq, source, question, options)` — a **light `#F4F6F8`
  shaded card** with inter-question padding, bold question number, and small
  gray source text (function defined in `templates/styles.typ`).
- **Outside the card** (plain paragraphs): `**答案：（X）**` → `**解講**：…`
  (author's explanation) → optional `**補充知識點**：<mark>補充</mark>…`.
- **Reader positioning**: the section-intro blockquote positions readers at
  **普通高中畢業程度** (high-school-graduate level); 解講 and 補充知識點 are
  written in plain language with proper nouns explained in context. Answers
  follow the examining authority's announcements; explanations are the
  author's synthesis.
- Exam-session numbering ≠ book-subject numbering for intermediate level:
  exam 中級第一科 = book Subject 3, 中級第二科 = Subject 4, 中級第三科 =
  Subject 5. Source sessions present: 114年第四次, 114年第二次, 115年第一次,
  115年第三次, 115年第二次, and 115年第四次. When adding a set, file questions
  under the chapter that teaches the topic.

## Authoring Principles

- **Official-guide terminology first**: wherever the official guide has an
  explicit statement (definitions, classifications, processes, terms), the
  guide and its errata-corrected version are authoritative; extended content
  only supplements and contextualizes, never altering exam points.
- Written in Traditional Chinese; proper nouns carry the English term in
  parentheses (e.g., 遺缺值（Missing Value）).
- Each chapter maps to one course-outline week (2 hours: 1 hour lecture +
  1 hour practice/discussion).

## Version-Control Conventions

- Official PDFs and export artifacts (`book/`, `_export/`, `*.pdf`, `*.epub`,
  `*.html`) are excluded via `.gitignore`.
- All changes are traceable in Git history so errata follow-ups can be
  tracked to commits.
- The README progress table was originally kept in sync automatically by
  `tools/sync_progress.py`; that tool was removed in commit `f97851c` and
  the table is maintained manually.
- In `book_project/`, only sources, scripts, templates, `config.yaml`, the
  Mermaid toolchain configs (`tools/mermaid/*.json`), and the Mermaid
  `package-lock.json` are versioned; generated intermediates (converted
  chapters, assembled book files, PDFs, renders), per-subject **reports**,
  Mermaid PNG **assets**, `node_modules/`, and `implementation_plan.md` are
  gitignored — see "Book Project Conventions" below.

## Licensing

- All content — text and code examples alike -> CC BY-NC-SA 4.0 (`LICENSE`).
- The former MIT dual-licensing (`LICENSE-CODE`) was dropped on 2026-12-06
  (decision #9); new documents must not reference `LICENSE-CODE`.

## Book Project Conventions (`book_project/`)

- **Source Markdown is read-only**: the pipeline never writes to the subject
  folders; conversions go to `subjects/*/chapters/` only.
- **Generated artifacts are not versioned**: `chapters/*.typ`, `book_*.typ`,
  output PDFs, `preview_renders/`, per-subject `reports/`, Mermaid PNG
  `assets/`, and `tools/mermaid/node_modules/` are rebuildable via
  `build.py`/`analyze.py`/`validate.py`/`render_mermaid.py` and gitignored;
  only scripts, templates, `config.yaml`, and the Mermaid toolchain configs
  are versioned. (Correction 2026-12-10: reports were never versioned — the
  `reports/` ignore entry dates back to the pipeline commit `9b725bd`.)
- **Reports are regenerable audit artifacts**: each subject keeps
  `chapter_manifest.md`, `content_audit.md`, `layout_audit.md`, and
  `print_preflight.md` under `subjects/*/reports/` on disk; regenerate with
  `analyze.py` / `validate.py` (they are not committed).
- **Honest preflight marking**: PASS only for verified checks; unverified
  items (PDF/X-4, ICC, K100 CMYK, bleed, saddle-stitch thickness) stay
  PENDING with an explanation — never claim compliance (decision #11).
- **`config.yaml` is the single source of truth** for book metadata and
  page/design specs; scripts must not hardcode these values.
- Print and preview PDFs are compiled from the same Typst source (two page
  variants), so their content can never diverge.
