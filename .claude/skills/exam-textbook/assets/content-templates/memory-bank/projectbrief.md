# Project Brief

## Project Name

${exam_title} — Open Reference Book

## Core Goal

Write an open reference book for the **${exam_title}** certification exam so readers
can complete the full knowledge layout in ${chapters} weeks × ${hours_per_week} hours
per subject (${total_hours} hours per subject).

## Copyright Holder

${author}, Copyright (c) ${copyright_year}.

## Content Structure

${subject_list}

Each subject also has a course outline and a reference-book table of contents.
Chapters are Markdown under per-subject folders; publishing uses
`book_project/` (Typst → A5 print + preview PDF, EPUB 3), Linux only.

## Source Material Priority

1. Official study guide (as corrected by official errata).
2. Official past-exam questions — answers follow the examining authority's
   announcements; explanations are the author's synthesis.
3. Author's professional knowledge and public online materials — tagged with the
   extended marker.

## Key Constraints

1. Official PDFs are copyrighted by the publisher: never publish them; keep them
   gitignored in `official_references/` for private cross-checking only.
2. No affiliation, endorsement, or licensing relationship with the exam body.
3. This book is not official teaching material and not a question bank.
4. Official-guide terminology takes precedence; extended content never alters
   exam points.
