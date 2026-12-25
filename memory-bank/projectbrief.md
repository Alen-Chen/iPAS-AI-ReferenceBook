# Project Brief

## Project Name

iPAS AI Application Planner — Open Reference Book (Junior + Intermediate)
(iPAS AI 應用規劃師開放式參考書：初級＋中級)

## Core Goal

Write a Traditional Chinese open reference book for the **iPAS "AI Application
Planner" certification exam** (Junior Subjects 1-2 + Intermediate Subjects 3-5),
so readers can complete the full knowledge layout in one semester (16 weeks x
2 hours per subject) or 32 hours of self-study per subject, and be able to
complete a real AI adoption planning project.

## Copyright Holder

Alen Chen <alenchen@outlook.com>, Copyright (c) 2026.

## Content Structure

Junior level (2 subjects, 32 chapters):

- **Subject 1: AI Fundamentals (科目一：人工智慧基礎概論)** — 16 chapters:
  AI concepts, data processing & analysis, machine learning, discriminative vs
  generative AI.
- **Subject 2: Generative AI Application & Planning (科目二：生成式 AI 應用與規劃)**
  — 16 chapters: No Code/Low Code, generative AI applications & tools, adoption
  evaluation & planning.

Intermediate level (3 subjects, 48 chapters, added 2026-12-08 in `3c0b5aa`):

- **Subject 3: AI Technology Application Planning (科目三：人工智慧技術應用規劃)**
  — 16 chapters: NLP, computer vision, generative AI, multimodal AI; AI adoption
  evaluation, planning & risk management; data preparation & system deployment.
- **Subject 4: Big Data Processing, Analysis & Application (科目四：大數據處理分析與應用)**
  — 16 chapters: probability & statistics basics, big data processing techniques,
  analysis methods & tools, big data applications in AI.
- **Subject 5: Machine Learning Technology & Application (科目五：機器學習技術與應用)**
  — 16 chapters: ML foundational math, ML & deep learning, ML modeling &
  parameter tuning, ML governance.

- Each subject also has a course outline (16-week teaching plan) and a
  reference-book table of contents (chapter plan).

## Publishing

All five subjects' chapters are typeset into A5 saddle-stitch reference books
via the `book_project/` Typst pipeline (commit `9b725bd`; extended to all 5
subjects + Mermaid diagram rendering; typography aligned to the Chinese
technical-book spec and an EPUB 3 pipeline added in `7ad43f5`; version metadata added in `3269192`): Subject 1
《人工智慧基礎概論：從原理到企業應用》, Subject 2《生成式 AI 應用與規劃》,
Subject 3《人工智慧技術應用規劃》, Subject 4《大數據處理分析與應用》,
Subject 5《機器學習技術與應用》. Each book ships a print PDF (A5 + 3 mm bleed,
page count a multiple of 4, fonts embedded), a reading preview PDF, and a
reflowable EPUB 3, produced from the same Markdown source. Flowcharts are
authored as ```mermaid blocks and pre-rendered to PNG via mermaid-cli. The
on-disk preflight reports (2026-12-20) list print
528/456/484/484 pp and preview 525/455/484/483 pp for Subjects 2–5; all 5
subjects have 0 text overflows, fonts embedded, CJK TC-only. Subject 1 was
rebuilt on 2026-12-26 after its GitHub LaTeX math conversion and is now
500 pp print / 500 pp preview + EPUB (decision #23). PDF metadata records build
source `5578d8c`, whose tree is identical to HEAD `6849c85`. PDF/X-4, ICC profile, and
CMYK finalization await printer confirmation (see
`book_project/subjects/*/reports/print_preflight.md`; reports are regenerable,
gitignored artifacts).

## Source Material Priority

1. Official "AI Application Planner Study Guide" — Junior Subjects 1/2
   (114年12月版) and Intermediate edition (115年12月版, incl. 115年04月 errata).
2. Official errata sheets (114年04月版 / 115年04月版) — all corrections
   are already incorporated into the text.
3. Official past-exam questions (考古題) — the external tracker records 19 sets
   × 50 questions, while the current Markdown audit finds 949 `:::exam` cards
   in 73 `## 習題` sections; `115年第一次, 第17題` is missing from Subject 1
   ch.6 and needs reconciliation (2026-12-10 insertion; heading renamed from
   `## 考古題例題`; decisions #15/#17/#18). Answers follow the examining
   authority's announcements, 解講 are the author's synthesis.
4. Author's professional knowledge and public online materials — marked with
   the extended tag (`<mark>延伸</mark>`; junior Subject 2 chapters still use
   〔延伸〕 in places) or `<mark>補充</mark>` inside 考古題解講.

## Licensing

| Target | License |
| --- | --- |
| All content (text, examples, exercises, and code samples) | CC BY-NC-SA 4.0 (`LICENSE`) |

The former MIT dual-licensing for code (`LICENSE-CODE`) was dropped on
2026-12-06 — see `decisionLog.md` decision #9.

## Key Constraints (Must Not Be Violated)

1. The official PDFs in `official_references/` are copyrighted by the original
   publisher (ITRI/iPAS). They **must never be published with this project**;
   they are excluded via `.gitignore` and are for the author's private
   cross-checking only.
2. This project has **no affiliation, endorsement, or licensing relationship**
   with ITRI or the iPAS program.
3. This book is not official teaching material and not a question bank; actual
   exam scope is defined by the annual exam syllabus (iPAS@itri.org.tw).
4. Official-guide terminology takes precedence: wherever the official guide has
   an explicit statement (definitions, classifications, processes, terms), the
   guide (as corrected by the errata) is authoritative; extended content only
   supplements and never alters exam points.

## Repository Layout

```
IPAS_AI/
├── 科目一_人工智慧基礎概論/      # Junior: 16 chapters + course outline + TOC + 附錄 A
├── 科目二_生成式AI應用與規劃/    # Junior: 16 chapters + course outline + TOC + 附錄 A
├── 科目三_人工智慧技術應用規劃/  # Intermediate: 16 chapters + course outline + TOC + 附錄 A
├── 科目四_大數據處理分析與應用/  # Intermediate: 16 chapters + course outline + TOC + 附錄 A
├── 科目五_機器學習技術與應用/    # Intermediate: 16 chapters + course outline + TOC + 附錄 A
├── book_project/                  # Typst A5 saddle-stitch publishing pipeline
│   ├── config.yaml                # single source of truth (titles, pages, fonts; subject1-5)
│   ├── scripts/                   # analyze / md2typst / build / build_epub / version_info / render_mermaid / print / validate / render / clean
│   ├── templates/                 # styles.typ, chapter.typ, epub.css (hand-written sources)
│   ├── tools/mermaid/             # mermaid-cli npm toolchain (configs versioned; node_modules gitignored)
│   └── subjects/subject{1..5}/    # reports/ + assets/ + chapters/ + output/ (all generated, gitignored)
├── official_references/           # Official PDFs (gitignored, private use)
├── memory-bank/                   # This memory bank (AI collaboration)
├── LICENSE                        # CC BY-NC-SA 4.0 (all content)
└── README.md                      # Project entry point (with progress table)
```

Note: `tools/` (sync_progress.py) was removed in commit `f97851c` — the
README progress table is maintained manually. `LICENSE-CODE` has been dropped
(MIT dual-licensing discontinued — decision #9). `implementation_plan.md`
(book-project working document) is gitignored. See `activeContext.md` for the
current state.
