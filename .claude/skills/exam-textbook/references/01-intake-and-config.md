# 01 — Intake 與專案設定

## 目標

在動手寫任何章節前，把「這是一本什麼書、給誰、依據什麼來源」寫成一支可驗證的
`exam-textbook.config.yaml`，並取得使用者確認。設定檔是腳手架的唯一輸入；
管線的 `book_project/config.yaml` 由腳手架依它產生，不另外手改。

## 引數解析（`$ARGUMENTS`）

| 引數 | 預設 | 說明 |
|---|---|---|
| 位置參數：考試名稱 | 必填 | 如 `數位行銷師`；缺失或含糊時先問，不要猜 |
| `--language zh-Hant\|zh-Hans\|en` | `zh-Hant` | 決定章節模板、標題、標記、字型堆疊（見 09） |
| `--subjects N` | `1` | 科目數；科目 ID 依序 `subject1`、`subject2`… |
| `--chapters N` | `16` | 每科章數（1–30）；一章對應一週 |
| `--hours-per-week N` | `2` | 每週學時（預設 1 小時講課＋1 小時演練／討論） |
| `--config <path>` | — | 已有設定檔時直接使用，不重新訪談 |

先用 `AskUserQuestion` 確認：考試名稱、語言、科目數、章數、每週學時、官方指引
（有/無、檔案位置）、勘誤表（有/無、版本）、考古題（有/無、套數）。

## 設定檔 Schema

```yaml
exam_id: digital-marketing-practitioner   # 小寫 ASCII slug，唯一識別
exam_title: "數位行銷師"                   # 顯示用
language: zh-Hant
author: "Author Name"
license: "CC-BY-NC-SA-4.0"
authority: "考試主辦單位名稱"               # 用於免責聲明；留空則用通用聲明
disclaimer: ""                            # 可覆寫；留空用通用「非正式教材、非題庫」
subjects:
  - subject_id: subject1
    slug: "科目一_數位行銷基礎"           # zh-Hant/zh-Hans 用中文 slug；en 用 ASCII slug
    title: "數位行銷基礎"
    level: junior                         # junior | intermediate
    chapters: 16
    hours_per_week: 2
    guide:
      available: true
      section_map: "3.1"                  # 本科對應指引章節（必填，當 available=true）
    errata:
      available: true
      version: "114 年 04 月版"
    past_exam_sets: ["114年第四次", "115年第一次"]
```

驗證規則（`scaffold_project.py` 的 `ExamTextbookConfig.validate()`）：`exam_id`
必須是小寫 ASCII slug；語言必須是三者之一；至少一科；`subject_id` 唯一；
`chapters` 在 1–30；`hours_per_week ≥ 1`；`guide.available=true` 時 `section_map`
不可空。

## Degraded modes（來源不完整時）

| 情境 | 做法 |
|---|---|
| 無官方指引，只有大綱 | 章節標頭寫「對應官方指引章節：TODO」，內容以作者知識撰寫並全程 `<mark>延伸</mark>` 標記；在 `progress.md` 與 README 標明「未對應官方指引」 |
| 有指引、無勘誤表 | 使用指引原版，並在章首版本說明註明「未納入勘誤修正」 |
| 無考古題 | 刪除各章 `## 習題` 節；`past_exam_sets: []`；附錄 A 仍照常建立 |
| 指引為付費/版權 PDF | 只放 `official_references/`（gitignore），不引用、不複製原文段落到正文 |

## 關卡檢查

- [ ] 設定檔已寫入專案根目錄並顯示給使用者看過
- [ ] `python3 scripts/scaffold_project.py --config ... --dry-run` 通過（無 unresolved placeholder）
- [ ] 使用者明確同意後才去掉 `--dry-run`

## 腳手架產出

科目資料夾（章節 stub、課程大綱、參考書目錄、附錄 A）、根目錄 `README.md`、
`.gitignore`、`LICENSE`、`memory-bank/projectbrief.md`、`memory-bank/progress.md`，
以及 `book_project/`（來自 `assets/pipeline-template/`，含依設定產生的 `config.yaml`）。
