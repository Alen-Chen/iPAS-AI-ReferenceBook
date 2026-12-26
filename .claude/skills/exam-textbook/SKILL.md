---
name: exam-textbook
description: "Create or continue an exam-preparation textbook (參考書) project from an official study guide, syllabus, and/or past-exam questions — scaffolding a Linux-only Markdown + Typst/EPUB pipeline and writing chapters one at a time. Use when the user wants to generate a new exam textbook, add a subject or chapter to one, insert past-exam questions, or build/validate the book."
argument-hint: "[exam-title] [--language zh-Hant|zh-Hans|en] [--subjects N] [--chapters N] [--config <path>]"
allowed-tools: Read, Glob, Grep, Write, Edit, Bash, AskUserQuestion
shell: bash
---

# Exam Textbook

Generate a new exam-preparation textbook project — or continue an existing one — from
this repository's proven pattern (80 chapters, 5 subjects, Markdown → Typst PDF +
EPUB 3). **Linux only.** If the host is not Linux, stop and tell the user this skill
requires Linux; do not attempt Windows/PowerShell workarounds.

## Invoking

Parse `$ARGUMENTS` freely: a positional exam title, plus `--language`, `--subjects`,
`--chapters`, `--config`. Defaults: language `zh-Hant`, 1 subject, 16 chapters,
2 hours/week. Never guess the exam title or language when it is ambiguous — ask
first (Gate 0).

Examples:

```
/exam-textbook 數位行銷師 --language zh-Hant --subjects 2 --chapters 16
/exam-textbook --config ./exam-textbook.config.yaml
/exam-textbook continue
```

## Hard rules (never violate)

1. **Source priority:** official study guide (as corrected by official errata) >
   official past-exam questions (answers follow the examining authority's
   announcements; explanations are your own synthesis) > author/public knowledge,
   which must be tagged with the extended marker (see `references/05-diagrams-math-markers.md`).
   Never fabricate official definitions, classifications, or exam answers.
2. **Copyright:** official guide/errata PDFs belong to the publisher. Keep them in a
   gitignored private folder (`official_references/`), never publish, quote, or
   commit them. State non-affiliation with the exam body in every generated front matter.
3. **One chapter at a time, gated.** Do not bulk-write a subject. After each chapter,
   run `analyze.py --check` and show the user the chapter for approval before
   continuing.
4. **Source Markdown is read-only** for the publishing pipeline; generated `.typ`,
   PDFs, EPUBs, reports, and Mermaid assets are rebuildable and gitignored.
5. **Honest preflight:** PDF/X-4, ICC, K100 CMYK, bleed and saddle-stitch thickness
   stay `PENDING` until a printer confirms. Never mark unverified items `PASS`.
6. **Canonical exam-question format** is the standard Markdown blockquote card
   (see `references/04-exercises-and-past-exams.md`). The legacy `:::exam` container
   is read-compatible only; flag any occurrence in audit.
7. Diagrams are ```mermaid only. Math is GitHub LaTeX `$…$` / `$$…$$` by default.

## Workflow gates

### Gate 0 — Intake

Confirm: exam name, language, number of subjects, chapters per subject, hours per
week, whether an official guide / errata / past-exam sets are available and where
they live. Read `references/01-intake-and-config.md` and
`references/02-source-priority-and-copyright.md`. Write
`exam-textbook.config.yaml` (schema in reference 01) and show it to the user for
approval. Do not scaffold before approval.

### Gate 1 — Scaffold

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/check_env.py"
python3 "${CLAUDE_SKILL_DIR}/scripts/scaffold_project.py" \
  --config "${CLAUDE_PROJECT_DIR}/exam-textbook.config.yaml" \
  --target "${CLAUDE_PROJECT_DIR}" --dry-run
```

Review the dry run, then re-run without `--dry-run`. This creates subject folders
with chapter stubs, course outlines, reference-book TOCs, Appendix A, root README,
`memory-bank/` skeletons, and `book_project/` from
`${CLAUDE_SKILL_DIR}/assets/pipeline-template/`. Install dependencies per
`references/08-linux-setup.md` (`pip install -r book_project/requirements.txt`,
`cd book_project/tools/mermaid && npm install`).

### Gate 2 — Outline

Fill each subject's course outline (one chapter = one week) and reference-book TOC
from the official guide's assessment topics, splitting each week into numbered
`Y.Z` / `Y.Z.W` sections. Read `references/03-chapter-authoring.md`. Get user
approval before writing chapters.
### Gate 3 — Chapters (one at a time)

For each chapter: read the guide section it maps to, write the chapter skeleton
(head blockquote → `## 本章學習目標` → numbered sections → `## 本章小結` →
`## 課後練習`), then expand with definitions, tables for classifications, and
```mermaid diagrams where a process needs one. Tag out-of-guide content with
`<mark>延伸</mark>` (or the language equivalent). Run:

```bash
cd "${CLAUDE_PROJECT_DIR}/book_project" && python3 scripts/analyze.py --check
```

Stop and present the chapter. Commit after approval with an English imperative
message (e.g. `Add subject1 chapter 3 textbook content`).

### Gate 4 — Past-exam questions (only if sets are available)

Insert questions into the chapter that teaches the topic, using the blockquote card
format, sequential numbering, source annotation, and high-school-graduate-level
`解講` with `<mark>補充</mark>` supplementary points. Read
`references/04-exercises-and-past-exams.md`. Reconcile counts (cards found vs. sets
× questions per set) before claiming completeness.

### Gate 5 — Appendix A

Move `課後練習` answers and 解析 from chapters into
`<subject>_附錄_課後練習參考答案.md`; chapters keep a pointer note
「收錄於附錄 A」. Keep `## 習題` answers in-chapter.

### Gate 6 — Audit

Run `analyze.py`, then the checklist in `references/07-audit-qa-and-release.md`
(chapter count/numbering, H1, unclosed fences, legacy `:::exam`, missing answers,
math guards, mermaid renderability, TOC/outline/README link alignment).

### Gate 7 — Publish (Linux)

```bash
cd "${CLAUDE_PROJECT_DIR}/book_project"
python3 scripts/analyze.py
python3 scripts/build.py --subject subject1        # auto-renders mermaid PNG
python3 scripts/make_print_pdf.py --in subjects/subject1/output/book_print.pdf \
  --out subjects/subject1/output/book_print.pdf
python3 scripts/validate.py --subject subject1 --title "<book title>"
python3 scripts/build_epub.py --subject subject1   # SVG diagrams, MathML
python3 scripts/render_preview.py --pdf subjects/subject1/output/book_preview.pdf \
  --out preview_renders/s1 --pages 1,14,16,46
```

Report page counts, overflow/font-embedding results, and every `PENDING` item
honestly. Read `references/06-publishing-pipeline.md` first.

### Gate 8 — Deliver

Summarise what was generated, what is still `PENDING`, and the exact commands to
rebuild. Do not claim the book is print-ready.

## References (load on demand)

| File | When |
|---|---|
| `references/01-intake-and-config.md` | Intake, config schema, degraded modes |
| `references/02-source-priority-and-copyright.md` | Any source/errata/copyright decision |
| `references/03-chapter-authoring.md` | Writing or reviewing a chapter |
| `references/04-exercises-and-past-exams.md` | 課後練習, 附錄 A, 習題 cards |
| `references/05-diagrams-math-markers.md` | Mermaid, LaTeX math, 延伸/補充 markers |
| `references/06-publishing-pipeline.md` | Any build/validate step |
| `references/07-audit-qa-and-release.md` | Audit, evals, release checklist |
| `references/08-linux-setup.md` | Environment setup (Linux only) |
| `references/09-language-localization.md` | zh-Hans or en projects |

## Reusing this skill

Copy this whole `.claude/skills/exam-textbook/` folder into a new project's
`.claude/skills/`, restart Claude Code, then run `/exam-textbook`. The skill's
`assets/pipeline-template/` is a self-contained snapshot of this repository's
`book_project/` at HEAD `51cd1cc` (parameterised; see reference 06).

