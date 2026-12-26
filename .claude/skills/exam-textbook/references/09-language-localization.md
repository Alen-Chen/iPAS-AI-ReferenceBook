# 09 — 語言本地化（zh-Hant / zh-Hans / en）

語言由 `exam-textbook.config.yaml` 的 `language` 決定，腳手架依語言選擇
章節模板、檔名模式、標記與字型堆疊；撰寫時維持同一語言，不要混用。

## 對照表

| 元素 | zh-Hant（繁體） | zh-Hans（簡體） | en |
|---|---|---|---|
| 章節檔名 | `<id>_參考書_第<中文數字>章_<標題>.md` | `<id>_参考书_第<中文數字>章_<標題>.md` | `<id>_chapter-NN_<slug>.md` |
| 課程大綱 | `<id>_<科目>_課程大綱.md` | `<id>_<科目>_课程大纲.md` | `<id>_course-outline.md` |
| 參考書目錄 | `<id>_<科目>_參考書目錄.md` | `<id>_<科目>_参考书目录.md` | `<id>_reference-toc.md` |
| 附錄 A | `<id>_附錄_課後練習參考答案.md` | `<id>_附录_课后练习参考答案.md` | `<id>_appendix-answers.md` |
| 章標題 | `# 第N章 標題` | `# 第N章 标题` | `# Chapter N Title` |
| 學習目標 | `## 本章學習目標` | `## 本章学习目标` | `## Learning Objectives` |
| 課後練習 | `## 課後練習` | `## 课后练习` | `## Homework` |
| 習題 | `## 習題` | `## 习题` | `## Past-Exam Questions` |
| 延伸標記 | `<mark>延伸</mark>` | `<mark>延伸</mark>` | `<mark>Extended</mark>` |
| 補充標記 | `<mark>補充</mark>` | `<mark>补充</mark>` | `<mark>Supplementary</mark>` |
| 答案/解講 | `**答案：（X）**` / `**解講**` | `**答案：（X）**` / `**讲解**` | `**Answer: (X)**` / `**Explanation**` |
| EPUB 語言 | `zh-Hant` | `zh-Hans` | `en` |
| CJK 變體檢查 | 僅 TC | 僅 SC | 不檢查 |

zh-Hans 章節的章首引用塊用「對應課程：第 N 周（N 小時）／對應官方指引
章节／版本說明」；en 用 `Course week:` / `Official guide section:` /
`Version note:`。專有名詞 zh 版寫「中文（English Term）」，en 版寫
「Term (中文)」或直接用英文專有名詞。

## 字型堆疊（`config.yaml` 的 `fonts`）

- zh-Hant：`Noto Sans CJK TC` / `Noto Serif CJK TC` / `JetBrainsMono NF`
  （fallback `Noto Sans Mono CJK TC`）。
- zh-Hans：`Noto Sans CJK SC` / `Noto Serif CJK SC` / `JetBrainsMono NF`
  （fallback `Noto Sans Mono CJK SC`）。
- en：`Noto Sans` / `Noto Serif` / `JetBrains Mono`（fallback `DejaVu` 家族）。

`templates/epub.css` 與 `tools/mermaid/mermaid-config.json` 的字型需與
語言同步調整；`validate.py` 的 CJK 變體檢查依語言套用（zh-Hant 只允許
TC 變體、zh-Hans 只允許 SC 變體）。

## 其他

- 章數 > 20 時中文數字用 `二十一`…`三十`（`cn_to_int` 已支援）；en 章號
  一律用 `chapter-NN` 零填充，`parse_chapter_number` 會以正則解析。
- 授權與免責聲明用目標語言（`license_line` / `disclaimer` 來自設定檔）。
