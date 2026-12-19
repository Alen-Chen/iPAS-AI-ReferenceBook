# Memory Bank

This directory is the project's long-term memory. It lets AI coding assistants
(Cline, etc.) and human collaborators maintain project context across
conversation sessions. AI assistants should read these files at the start of
every work session and update the relevant files after completing significant
changes.

## File Index

| File | Contents | Update When |
| --- | --- | --- |
| `projectbrief.md` | Core project: goals, structure, licensing, key constraints | Project direction or licensing changes |
| `productContext.md` | Why this project exists, target readers, exam mapping | Product positioning changes |
| `activeContext.md` | Current work state, recent changes, next steps | **At the end of every work session** |
| `systemPatterns.md` | File naming, chapter structure, authoring conventions | New conventions are established |
| `techContext.md` | Toolchain, environment, export pipeline | Tools or environment change |
| `progress.md` | Chapter completion status and to-do items | Chapters are added or statuses change |
| `decisionLog.md` | Significant decisions and their rationale | Every significant decision is made |

## Usage Rules (for AI Assistants)

1. **At session start**: read `projectbrief.md`, `activeContext.md`, and
   `progress.md` to get the current state.
2. **During work**: follow the authoring conventions in `systemPatterns.md`;
   consult `techContext.md` for anything technical.
3. **At session end**: update `activeContext.md` (recent changes, next steps)
   and `progress.md` (status changes).
4. **On decisions**: record any decision that affects project direction in
   `decisionLog.md` (with rationale and date).
5. This directory is part of the project documentation and is version-controlled
   with Git, but it is **not part of the published book content**.

> Note: the book content itself is written in Traditional Chinese. This memory
> bank is written in English for tooling and collaborator convenience; Chinese
> filenames and titles are kept verbatim where they are identifiers.

> Last updated: 2026-12-20 (synced after all 19 past-exam sets landed,
> 附錄 A for all 5 subjects, typography-spec alignment + EPUB 3 pipeline,
> and the full 5-subject PDF + EPUB rebuild; decisions #19–21)
