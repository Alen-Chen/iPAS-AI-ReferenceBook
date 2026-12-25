# Progress

> Last updated: 2026-12-26 (HEAD `4970110` with an uncommitted working tree;
> Subject 1 GitHub LaTeX math conversion complete and rebuilt — 500 pp print /
> 500 pp preview + EPUB; decisions #19–23)

## Overview

- Chapters: **80 / 80 done** (Subject 1: 16/16, Subject 2: 16/16, Subject 3: 16/16, Subject 4: 16/16, Subject 5: 16/16)
- Course outlines: 5 / 5 done
- Reference-book TOCs: 5 / 5 done (Subject 1 TOC is the 2nd edition)
- Past-exam question banks (習題): the tracker records **19 sets / 950 questions**, but the current Markdown audit finds **949 `:::exam` cards in 73 chapters** (Subject 1 = 249; Subject 2 = 250; Subjects 3–5 = 150 each). `115年第一次, 第17題` is missing from Subject 1 ch.6, so reconcile before marking the bank complete. Layout per decision #18 — sequential numbering, per-question source annotations, shaded `:::exam` cards, high-school-graduate reader positioning. All 19 sets were inserted via `insert_examples_v2.py`; `/mnt/sdcard/IPAS_AI_考古題/_pipeline/RESUME.md` shows **19/19 complete**. Full 5-subject PDF + EPUB rebuild done 2026-12-20.
- Appendices: Subject 1 **附錄 A「課後練習參考答案」** (`科目一_附錄_課後練習參考答案.md`; all 16 chapters done 2026-12-12 — ch.1–9 full answers written here; ch.10–15 full 解析 moved here from the chapters, which now carry pointer notes 「收錄於附錄 A」; ch.16 notes its 16.8 綜合練習). Listed in Subject 1 TOC under ## 附錄 as 附錄 A; **Subject 1 keeps only this appendix** (planned errata/glossary/regulation/bibliography/schedule appendices removed 2026-12-12 per user instruction). Included in the PDF via `appendix_glob: 科目一_附錄_*.md` (paginated, in TOC + outline). **Subjects 2–5 same appendix done 2026-12-13** (imitating commit `a96bda3`): `科目X_附錄_課後練習參考答案.md` for each subject — all 16 chapters' 課後練習 答案與解析 moved from the chapters, which carry pointer notes 「收錄於附錄 A」; 7.4/12.4 複習題強化練習 answers (S2 ch.7/12), 16.3 綜合模擬評量 解析 (S5 ch.16) and all 習題 past-exam answers kept in-chapter. Each TOC lists only 附錄 A (planned mock-exam appendices removed, same as Subject 1); `appendix_glob` added to config.yaml for subjects 2–5
- README: updated 2026-12-08 to cover all 5 subjects (badge 80/80); committed in `e0f83a97`
- Book production (`book_project/` Typst pipeline): ✅ **all 5 subjects built**
  (full rebuild 2026-12-20); print + preview PDFs + **EPUB 3** for all five;
  PDF/X-3 candidate generation removed (decision #19); preflight reports
  regenerated — all 5 subjects 0 text overflows, fonts embedded, CJK TC-only
  (PDF/X-4, ICC, K100, bleed, thickness = PENDING printer confirmation; see
  `activeContext.md` for known caveats)
- Diagrams: all flowcharts converted to ```mermaid (56 chapter files),
  rendered to PNG via mermaid-cli with incremental caching

## Subject 1: AI Fundamentals (科目一 人工智慧基礎概論) — Junior — 16/16

| Week | Chapter | Status |
| ---: | --- | :---: |
| 1 | 第一章 人工智慧的定義、功能分類與企業應用 | done |
| 2 | 第二章 人工智慧的應用領域與場景選型 | done |
| 3 | 第三章 人工智慧的技術架構與技術選型 | done |
| 4 | 第四章 數據蒐集與數據結構 | done |
| 5 | 第五章 數據清洗與數據轉換 | done |
| 6 | 第六章 數據分析 | done |
| 7 | 第七章 統計基礎 | done |
| 8 | 第八章 統計方法 | done |
| 9 | 第九章 統計推論與假設檢定 | done |
| 10 | 第十章 探索性與驗證性資料分析 | done |
| 11 | 第十一章 機器學習基本原理 | done |
| 12 | 第十二章 機器學習三大類型 | done |
| 13 | 第十三章 數據處理、特徵工程與模型訓練 | done |
| 14 | 第十四章 模型評估與調參 | done |
| 15 | 第十五章 深度學習基礎與生成式AI模型概觀 | done |
| 16 | 第十六章 鑑別式AI與生成式AI：原理差異與整合應用 | done |

## Subject 2: Generative AI Application & Planning (科目二 生成式AI應用與規劃) — Junior — 16/16

| Week | Chapter | Status |
| ---: | --- | :---: |
| 1 | 第一章 NoCode/LowCode 基本概念 | done |
| 2 | 第二章 NoCode/LowCode 平台優勢與挑戰 | done |
| 3 | 第三章 生成式AI與NoCode/LowCode的結合方式 | done |
| 4 | 第四章 NoCode/LowCode 的產業應用案例 | done |
| 5 | 第五章 選擇NoCode/LowCode平台的考量因素 | done |
| 6 | 第六章 NoCode/LowCode 的風險管理 | done |
| 7 | 第七章 案例演練與討論：NoCode/LowCode 應用 | done |
| 8 | 第八章 生成式AI的核心技術與工作原理 | done |
| 9 | 第九章 生成式AI市場價值與產業影響 | done |
| 10 | 第十章 生成式AI工具與技術趨勢 | done |
| 11 | 第十一章 生成式AI的應用領域與實踐案例 | done |
| 12 | 第十二章 案例演練與討論：生成式AI工具應用 | done |
| 13 | 第十三章 生成式AI的道德與法律問題 | done |
| 14 | 第十四章 生成式AI導入策略與評估標準 | done |
| 15 | 第十五章 生成式AI導入流程與案例分析 | done |
| 16 | 第十六章 複習與綜合討論 | done |

## Subject 3: AI Technology Application Planning (科目三 人工智慧技術應用規劃) — Intermediate — 16/16

| Week | Chapter | Status |
| ---: | --- | :---: |
| 1 | 第一章 自然語言處理（NLP）——定義、範疇與技術演進脈絡 | done |
| 2 | 第二章 NLP 資料前處理與關鍵技術 | done |
| 3 | 第三章 預訓練語言模型、NLP 應用情境與負責任使用 | done |
| 4 | 第四章 電腦視覺（CV）——定義、範疇、技術演進與資料準備 | done |
| 5 | 第五章 電腦視覺關鍵技術、應用情境與負責任使用 | done |
| 6 | 第六章 生成式 AI——定義、範疇與技術演進脈絡 | done |
| 7 | 第七章 生成式 AI 應用型態、潛在風險與發展趨勢 | done |
| 8 | 第八章 多模態人工智慧應用——定義、關鍵技術、應用與風險趨勢 | done |
| 9 | 第九章 AI 導入評估（一）——業務需求分析與可行性評估 | done |
| 10 | 第十章 AI 導入評估（二）——組織能力評估、風險識別與 POC 驗證 | done |
| 11 | 第十一章 AI 導入規劃（一）——規劃框架與工作節奏 | done |
| 12 | 第十二章 AI 導入規劃（二）——技術選型、實踐路徑與成果整合 | done |
| 13 | 第十三章 AI 風險管理（一）——風險類型識別與法規合規評估 | done |
| 14 | 第十四章 AI 風險管理（二）——偏見與倫理、風險控管與監控 | done |
| 15 | 第十五章 數據準備與模型選擇 | done |
| 16 | 第十六章 AI 技術系統集成與部署 | done |

## Subject 4: Big Data Processing, Analysis & Application (科目四 大數據處理分析與應用) — Intermediate — 16/16

| Week | Chapter | Status |
| ---: | --- | :---: |
| 1 | 第一章 敘述性統計與資料摘要技術 | done |
| 2 | 第二章 機率分佈與資料分佈模型 | done |
| 3 | 第三章 假設檢定與統計推論 | done |
| 4 | 第四章 數據收集與清理 | done |
| 5 | 第五章 數據儲存與管理 | done |
| 6 | 第六章 數據處理技術與工具 | done |
| 7 | 第七章 統計學在大數據中的應用 | done |
| 8 | 第八章 常見的大數據分析方法（一）——描述統計、時序與關聯分析 | done |
| 9 | 第九章 常見的大數據分析方法（二）——文字、地理空間與異常偵測 | done |
| 10 | 第十章 數據可視化工具 | done |
| 11 | 第十一章 大數據與機器學習 | done |
| 12 | 第十二章 大數據在鑑別式 AI 中的應用（一）——應用情境 | done |
| 13 | 第十三章 大數據在鑑別式 AI 中的應用（二）——資料準備與品質 | done |
| 14 | 第十四章 大數據在生成式 AI 中的應用 | done |
| 15 | 第十五章 大數據隱私保護、安全與合規（一）——隱私風險與隱私強化技術 | done |
| 16 | 第十六章 大數據隱私保護、安全與合規（二）——合規處理與資料／AI 治理 | done |

## Subject 5: Machine Learning Technology & Application (科目五 機器學習技術與應用) — Intermediate — 16/16

| Week | Chapter | Status |
| ---: | --- | :---: |
| 1 | 第一章 機率／統計之機器學習基礎應用 | done |
| 2 | 第二章 線性代數之機器學習基礎應用 | done |
| 3 | 第三章 數值優化技術與方法 | done |
| 4 | 第四章 機器學習原理與技術 | done |
| 5 | 第五章 常見機器學習演算法（一）——監督式學習 | done |
| 6 | 第六章 常見機器學習演算法（二）——非監督式學習 | done |
| 7 | 第七章 深度學習原理（一）——神經網路基礎 | done |
| 8 | 第八章 深度學習原理（二）——架構與框架 | done |
| 9 | 第九章 數據準備與特徵工程 | done |
| 10 | 第十章 模型選擇與架構設計 | done |
| 11 | 第十一章 模型訓練、評估與驗證 | done |
| 12 | 第十二章 模型調整與優化 | done |
| 13 | 第十三章 數據隱私、安全與合規 | done |
| 14 | 第十四章 演算法偏見與公平性 | done |
| 15 | 第十五章 綜合案例演練——端到端機器學習建模與治理規劃 | done |
| 16 | 第十六章 期末總複習與綜合評量 | done |

## Book Production (`book_project/` — Typst A5 saddle-stitch pipeline)

> Covers all 5 subjects. Page counts per the reports regenerated in the
> 2026-12-20 full rebuild (typography-spec alignment + EPUB 3 pipeline,
> decisions #19–21; Typst 0.15.1, Python 3.12.3); on-disk PDFs/EPUBs match
> the reports. Page counts grew vs. the 2026-12-10 build (348/356/352/388/384)
> because 10 more past-exam sets (950 vs. 450 questions), 附錄 A for all 5
> subjects, and the larger spec-aligned type sizes all landed. Reports are
> gitignored regenerable artifacts, not versioned files.

| Item | Subject 1 | Subject 2 | Subject 3 | Subject 4 | Subject 5 |
| --- | :---: | :---: | :---: | :---: | :---: |
| Pipeline scripts, templates, config | ✅ | ✅ | ✅ | ✅ | ✅ |
| Markdown → Typst conversion (16 chapters) | ✅ | ✅ | ✅ | ✅ | ✅ |
| Mermaid diagrams rendered (PNG cache) | ✅ | ✅ | ✅ | ✅ | ✅ |
| `book_print.pdf` (A5 + 3 mm bleed) | ✅ 500 pp | ✅ 528 pp | ✅ 456 pp | ✅ 484 pp | ✅ 484 pp |
| `book_preview.pdf` (A5, bookmarks) | ✅ 500 pp | ✅ 525 pp | ✅ 455 pp | ✅ 484 pp | ✅ 483 pp |
| `book.epub` (EPUB 3 reflowable) | ✅ | ✅ | ✅ | ✅ | ✅ |
| Content audit (16/16 chapters, 0 errors) | ✅ | ✅ | ✅ | ✅ | ✅ |
| Layout audit + preflight reports | ✅ | ✅ | ✅ | ✅ | ✅ |
| PDF/X-4, ICC, K100, bleed, thickness | ⏳ printer confirmation | ⏳ printer confirmation | ⏳ printer confirmation | ⏳ printer confirmation | ⏳ printer confirmation |

## To-Do (Priority Order)

1. [x] Rewrite `README.md` (progress table, links, badges adapted to
   subject folders) — done 2026-12-06, committed in `f97851c`
2. [x] Decide the fate of `LICENSE-CODE` and `tools/sync_progress.py` —
   resolved: both deleted, committed in `f97851c` (decisions #7/#9)
3. [x] Book publishing pipeline (Typst) — committed in `9b725bd`; supersedes
   the old Pandoc/mdBook export idea
4. [x] Expand repository to 5 subjects (junior + intermediate) — committed in
   `3c0b5aa`; README + memory bank resynced 2026-12-08, committed in
   `e0f83a97`
5. [x] Insert past-exam question banks (習題) — all 19 sets are recorded complete
   per the RESUME.md tracker (decision #15); layout redesigned 2026-12-10
   (decision #18). Current source audit: 949 cards in 73 chapters, with the
   missing `115年第一次, 第17題` flagged below
6. [x] Standardize diagrams on Mermaid — all flowcharts rewritten + rendering
   integrated (`render_mermaid.py`, decision #14); the interim ```flow
   mechanism was removed from `md2typst.py`
7. [x] Re-verify the print pipeline under the current environment (Typst
   0.15.1, Python 3.12.3) — full 5-subject rebuild + revalidation done
   2026-12-10; print-PDF drift resolved (decision #16)
8. [x] Git baseline verified — HEAD was `6849c85` at the 2026-12-25 sync;
   current HEAD is `4970110` ("Change ch6 title") with an uncommitted working tree
9. [ ] Convert the last legacy ```flow block (Subject 2 ch.3) to ```mermaid;
   optionally prune unused flow defs in `styles.typ`
10. [ ] Refresh `book_project/README.md` (5-subject scope, current task
   names, repo-relative paths, Mermaid toolchain setup) + fix the
   `requirements.txt` Python-version comment
11. [ ] Printer confirmations: PDF/X version, ICC profile, K100 CMYK, bleed,
   saddle-stitch thickness → finalize `print_preflight.md`
12. [x] Subject 1 附錄 A「課後練習參考答案」— all 16 chapters done 2026-12-12
    (ch.1–9 full answers written here; ch.10–15 full 解析 moved here from the
    chapters, which now carry pointer notes; ch.16 notes its 16.8 綜合練習).
    Subject 1 keeps only this appendix — planned appendices (errata
    cross-reference, glossary, regulation quick-ref, bibliography, teaching
    schedule) removed 2026-12-12 per user instruction
13. [x] Subjects 2–5 附錄 A「課後練習參考答案」— done 2026-12-13 (imitating
    commit `a96bda3`): all 64 chapters' 課後練習 答案與解析 moved to
    `科目X_附錄_課後練習參考答案.md`; chapters carry pointer notes; each
    TOC's ## 附錄 now lists only 附錄 A — the previously planned mock-exam /
    cross-reference appendices were removed from the TOCs (same treatment as
    Subject 1); `appendix_glob` added to config.yaml for subjects 2–5
14. [x] Typography-spec alignment + EPUB 3 pipeline — done 2026-12-19/20
    (decisions #19–21): PDF/X-3 candidate generation removed; fonts/sizes
    aligned to the Chinese technical-book spec; new `build_epub.py` +
    `epub.css` produce valid EPUB 3 for all 5 subjects; full 5-subject PDF +
    EPUB rebuild 2026-12-20 (0 overflows, all fonts embedded, CJK TC-only)
15. [ ] (Optional) Rewrite 習題 解講/補充知識點 to full high-school-graduate
    level — the 2026-12-10 pass updated section intros/framing only; the
    existing explanatory text was kept

16. [ ] Reconcile the exam-card mismatch: current Markdown has 949 cards versus
    the tracker's 950; restore or intentionally remove `115年第一次, 第17題`
    from Subject 1 ch.6 and update the tracker/audit accordingly
17. [ ] Refresh the root `README.md` Subject 1 ch.7/8 links and titles after the
    rename (`統計基礎` / `統計方法`)
18. [x] Subject 1 editorial revisions + versioned PDF/EPUB metadata — commits
    `3269192` and `6849c85` (decision #22)

19. [x] Subject 1 GitHub LaTeX math conversion — done 2026-12-26 (decision
    #23): all 16 chapters, 附錄 A, TOC, and course outline use `$...$` /
    `$$...$$`; `md2typst.py` (Pandoc → Typst) and `build_epub.py`
    (`tex_math_dollars` + MathML) updated; Subject 1 rebuilt at 500 pp print /
    500 pp preview + EPUB. Subjects 2–5 still use Unicode/plain-text math.
## Legend

done = complete; in progress = being worked on; [ ] = to do
