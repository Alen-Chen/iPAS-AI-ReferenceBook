# Product Context

## Why This Project Exists

Exam-prep resources have three long-standing problems:

1. The official study guide is a "guide", not a textbook — it lacks expanded
   teaching content.
2. Commercial textbooks are expensive and update slowly.
3. Generative AI tools and cases become outdated every few months.

The project therefore adopts an open-collaboration model:

- **Readable, modifiable, teachable**: teachers can excerpt chapters into
  handouts; students get the latest content for free.
- **Transparent errata**: every change is traceable in Git history; when the
  official errata sheet updates, the follow-up commit can be identified.
- **Content stays open**: the ShareAlike clause requires derivatives to remain
  equally open, preventing public learning assets from being absorbed into
  paid products.
- **Copyright stays with the author**: open licensing does not mean giving up
  copyright.

## Target Readers

| Reader | Suggested Use |
| --- | --- |
| Working professionals / engineers preparing for the exam | Read chapters in order; do the in-chapter quizzes and the embedded 習題 sections (past-exam questions with explanations) |
| University students in AI-related courses | Pair with the course outlines: one chapter per week, 2 hours/week |
| Teachers and instructors | Use chapters for slides and handouts (per CC BY-NC-SA 4.0, non-commercial) |
| Corporate PMs / IT leaders planning AI adoption | Focus on Subject 2 Part 3 (adoption evaluation, four-phase process, risk management) and Subject 3 (AI adoption planning & risk management) |

Prerequisites: no programming background needed. Subject 1 chapters 7-14 cover
basic statistics and ML algorithms; high-school math level is recommended.

## Exam Topic Mapping

| Subject | Official Assessment Topics |
| --- | --- |
| Subject 1: AI Fundamentals (Junior) | AI concepts; data processing & analysis concepts; machine learning concepts; discriminative & generative AI concepts |
| Subject 2: Generative AI Application & Planning (Junior) | No Code/Low Code concepts; generative AI application domains & tool usage; generative AI adoption evaluation & planning |
| Subject 3: AI Technology Application Planning (Intermediate) | NLP, computer vision, generative AI, multimodal AI; AI adoption evaluation, planning & risk management; data preparation & system deployment |
| Subject 4: Big Data Processing, Analysis & Application (Intermediate) | Probability & statistics basics; big data processing techniques; analysis methods & tools; big data applications in AI |
| Subject 5: Machine Learning Technology & Application (Intermediate) | ML foundational math; ML & deep learning; ML modeling & parameter tuning; ML governance |

Course structure: 2 credits per subject, 16 weeks x 2 hours/week, 32 hours
total per subject.

Past-exam practice: the external tracker records 19 official exam sets (950
questions with answers and explanations), inserted into relevant chapters as
`## 習題` sections (2026-12-10; renamed from `## 考古題例題`); see decisions
#15/#17/#18. The current Markdown audit finds **949 `:::exam` cards in 73
chapters** (Subject 1: 249), because `115年第一次, 第17題` is absent from
Subject 1 ch.6; see `activeContext.md` for the reconciliation issue. The 習題
are laid out as sequentially numbered, source-cited question cards
(`[114年第四次, 第N題]`), and their 解講/補充知識點 are positioned for readers at
**普通高中畢業程度** (high-school-graduate level).

## Commercial Licensing

The NC clause does not restrict the copyright holder. For commercial use
(paid courses, corporate training, print publishing, commercial platforms),
contact the copyright holder for separate licensing (commercial licensing is
not bound by NC/SA).

## Contact Channels

| Purpose | Channel |
| --- | --- |
| Content errors, chapter requests, contribution discussion | GitHub Issues / Pull Requests |
| Commercial licensing, cooperation, course adoption | Alen Chen — alenchen@outlook.com |
| Official exam questions (registration, syllabus, topics) | iPAS — iPAS@itri.org.tw |
