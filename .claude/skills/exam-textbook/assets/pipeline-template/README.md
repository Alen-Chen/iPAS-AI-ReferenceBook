# 考試參考書 — 出版建置系統（exam-textbook 模板）

將各科目的 Markdown 原稿排版為 A5 騎馬釘參考書（印刷版 + 閱讀版 PDF + EPUB 3）。
本目錄是 `exam-textbook` 技能的管線模板快照（來源：IPAS_AI 倉庫 `book_project/`，
HEAD `51cd1cc`），經參數化後可套用到任何考試專案。**僅支援 Linux。**

## 快速開始

```bash
python3 -m venv .venv && .venv/bin/pip install -r book_project/requirements.txt
cd book_project/tools/mermaid && npm install && cd ../..
.venv/bin/python3 book_project/scripts/check_env.py 2>/dev/null || true
# config.yaml 由 scaffold_project.py 依 exam-textbook.config.yaml 產生；
# 手動使用時，複製 config.yaml.template 並依科目調整 books: 區塊。
.venv/bin/python3 book_project/scripts/analyze.py --check
.venv/bin/python3 book_project/scripts/build.py --subject subject1
.venv/bin/python3 book_project/scripts/make_print_pdf.py \
  --in book_project/subjects/subject1/output/book_print.pdf \
  --out book_project/subjects/subject1/output/book_print.pdf
.venv/bin/python3 book_project/scripts/validate.py --subject subject1 --title "<book title>"
.venv/bin/python3 book_project/scripts/build_epub.py --subject subject1
```

`build.py` 會自動先渲染 mermaid（PNG）；`build_epub.py` 會自動渲染 SVG。
`--subject` 的可用值由 `config.yaml` 的 `books:` 動態決定；不指定則處理全部科目。
環境檢查腳本在技能目錄：`scripts/check_env.py`。

## 目錄結構

```
book_project/
├── config.yaml                 # 唯一設定來源（腳手架產生；範例見 config.yaml.template）
├── requirements.txt            # Python 依賴（已驗證版本）
├── FONTS.md                    # 字型授權與管理（OFL 1.1）
├── QA_CHECKLIST.md             # 品質驗收清單
├── subjects/
│   └── <subject_id>/           # chapters/、assets/mermaid/、output/、reports/（生成，不入版控）
├── templates/                  # styles.typ / chapter.typ / epub.css（手寫來源）
├── tools/mermaid/              # @mermaid-js/mermaid-cli + Chromium（npm install）
└── scripts/
    ├── analyze.py              # 掃描 Markdown、稽核（--check 為 CI 模式）
    ├── md2typst.py             # Markdown → Typst（引用區塊題卡、mermaid、GitHub 數學）
    ├── build.py                # 組裝 book.typ、Typst 編譯印刷／預覽版
    ├── make_print_pdf.py       # 出血框（MediaBox/TrimBox/BleedBox）、補頁至 4 的倍數
    ├── validate.py             # 印前驗證、print_preflight.md / layout_audit.md
    ├── build_epub.py           # EPUB 3（Pandoc via pypandoc_binary、SVG 流程圖、MathML）
    ├── render_mermaid.py       # mermaid → PNG（PDF）/ --svg（EPUB），內容雜湊增量快取
    ├── render_preview.py       # PDF → PNG 視覺檢查
    ├── clean.py                # 清除生成產物（不動來源）
    └── version_info.py         # 版本／建置日期／git hash 注入版權頁
```

## 成品規格

- A5（148×210 mm），印刷版含 3 mm 出血（154×216 mm），頁數為 4 的倍數，字型嵌入。
- 印刷版與閱讀版由同一 Typst 來源編譯兩種頁面變體，內容永不分歧。
- EPUB 3 重排版：mermaid 為向量 SVG、GitHub 數學為 MathML、嵌入 `templates/epub.css`。
- 字型：Noto Sans/Serif/Mono CJK TC + JetBrainsMono NF（OFL 1.1，fontconfig 解析；
  zh-Hans 用 CJK SC 變體、en 用 Latin 堆疊，見技能 `references/09-language-localization.md`）。
- PDF/X-4、ICC Profile、K100 CMYK、出血與騎馬釘厚度待印刷廠確認，一律 `PENDING`，
  `validate.py` 不會將未驗證項目標記為 PASS。

## 版控邊界

入版控者僅為來源、腳本、設定與本模板。生成產物（`chapters/*.typ`、`book_*.typ`、
輸出 PDF/EPUB、`reports/`、Mermaid PNG/SVG、`node_modules/`）不入版控，可重產。
原始 Markdown 為唯讀來源，管線從不寫入科目資料夾。

## 習題 Markdown 語法

使用 GitHub 原生支援的標準引用區塊（不使用自訂 `:::exam` 容器）：

```markdown
> **1.** 題幹\
> *考試出處*
>
> （A）選項一\
> （B）選項二\
> （C）選項三\
> （D）選項四
```

題幹與選項行尾的反斜線為硬換行；答案、解講均置於卡外。轉換器辨識這種引用區塊，
沿用 `#exam-question()`／`.exam-box` 題目卡樣式；舊 `:::exam` 格式仍保留相容支援，
但新專案請勿使用（`analyze.py` 會以 warning 標示）。
