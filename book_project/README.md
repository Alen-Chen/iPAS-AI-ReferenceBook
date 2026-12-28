# iPAS AI 應用規劃師參考書 — 出版建置系統

將「科目一 人工智慧基礎概論」與「科目二 生成式 AI 應用與規劃」的 Markdown 原稿，
排版為具正式出版品質的繁體中文 A5 騎馬釘參考書（印刷版 + 閱讀版 PDF）。

## 成品規格

- 成品尺寸：A5（148×210mm），印刷版含 3mm 出血（154×216mm）。
- 印刷版：`{書名}_印刷版.pdf`（MediaBox/TrimBox/BleedBox 已設定、頁數為 4 的倍數、字型嵌入）。
- 閱讀版：`{書名}_預覽版.pdf`（A5、含書籤、RGB、正常閱讀順序）。
- EPUB：`{書名}.epub`（書名中的全形冒號「：」轉為底線；檔名規則見 `scripts/output_names.py`）。
- 前置頁：書名頁、版權頁、本書介紹、使用指南、目錄（自動產生、點線導引）。
- 正文：16 章，奇偶頁頁眉鏡像、頁碼外側、章節開頁。

## 目錄結構

```
book_project/
├── config.yaml                 # 科目設定（書名、作者、字型、字級、章節順序）
├── requirements.txt            # Python 依賴（見「依賴與安裝」）
├── FONTS.md                    # 字型授權與管理（OFL 1.1、版本、嵌入權限）
├── QA_CHECKLIST.md             # 品質驗收清單（規範 §11）
├── subjects/
│   ├── subject1/               # 科目一
│   │   ├── chapters/           # 由 Markdown 轉換的 chapterNN.typ
│   │   ├── assets/mermaid/     # 流程圖渲染（<hash>.png 供 PDF、<hash>.svg 供 EPUB）
│   │   ├── output/             # {書名}_印刷版.pdf / {書名}_預覽版.pdf / {書名}.epub
│   │   └── reports/            # chapter_manifest / content_audit / layout_audit / print_preflight
│   └── subject2..5/            # 科目二～五（同結構）
├── templates/                  # styles.typ / chapter.typ / epub.css（手寫來源；book 組裝檔由 build.py 生成）
├── scripts/
│   ├── clean.py                # 清除生成產物（chapters／book_*.typ／output／reports／preview_renders）
│   ├── analyze.py              # Phase 1：掃描 Markdown、產 chapter_manifest + content_audit
│   ├── md2typst.py             # Markdown → Typst 轉換器
│   ├── build.py                # Phase 2–3：組裝 book.typ 並編譯兩版 PDF
│   ├── build_epub.py           # EPUB 3 管線：Markdown → Pandoc → {書名}.epub（重排、SVG 流程圖）
│   ├── render_mermaid.py       # Mermaid 流程圖渲染（PNG 供 PDF、--svg 供 EPUB）
│   ├── make_print_pdf.py       # 印前：出血框、補頁至 4 倍數
│   ├── validate.py             # Phase 4：印前驗證、產 print_preflight.md
│   └── render_preview.py       # PDF → PNG 視覺檢查
└── README.md
```

## 依賴與安裝

### Python 套件（pip）

見 [`requirements.txt`](requirements.txt)，版本為本專案實際驗證通過之版本（Python 3.14）：

| 套件 | 版本 | 用途 |
|---|---|---|
| PyYAML | 6.0.4 | 解析 `config.yaml`（analyze.py / build.py） |
| pikepdf | 10.18.4 | 印前頁面框（MediaBox/TrimBox/BleedBox）、補空白頁（make_print_pdf.py / validate.py） |
| pymupdf | 2.2 | 印前驗證（文字溢出、書籤）、縮圖渲染（validate.py / render_preview.py） |
| Pillow | 13.0.0 | 縮圖網格合成（render_preview.py --grid） |

```bash
python3 -m pip install -r requirements.txt
```

### 系統工具（非 pip 套件，須另行安裝）

| 工具 | 用途 | 安裝範例（Debian/Ubuntu） |
|---|---|---|
| Typst CLI | 編譯 `.typ` → PDF（build.py） | `cargo install typst-cli` 或官方二進位檔 |
| poppler-utils | `pdffonts`（validate.py）、`pdftoppm`（render_preview.py） | `apt install poppler-utils` |

### 字型

依「中文技術書籍字型與排版規範」§2，全部採 SIL OFL 1.1 授權字型（fontconfig 可解析）：

| 用途 | Typst 使用名稱 | 版本 |
|---|---|---|
| 正文／標題／表格 | Noto Sans CJK TC（思源黑體） | 2.004 |
| 程式碼 | JetBrainsMono NF（JetBrains Mono 2.304 + Nerd Fonts 3.5.1） | — |
| 程式碼中文 fallback | Noto Sans Mono CJK TC | 2.004 |
| 引用框 | Noto Serif CJK TC（思源宋體） | 2.003 |

缺字時 Typst 會以替代字型補齊並產生警告，破壞繁中排版；建置前請確認字體已安裝。
字型授權、版本與嵌入權限詳見 [`FONTS.md`](FONTS.md)。

### 版控邊界

入版控者僅為來源、腳本、設定。**生成產物不入版控**（可由 `build.py`／`analyze.py`／`validate.py` 重產）：
`subjects/*/chapters/*.typ`、`subjects/*/book_*.typ`、輸出 PDF、`preview_renders/`、`subjects/*/reports/`。

## 重新建置整本書

```bash
# 0. 需求：見上方「依賴與安裝」——
#    python3 -m pip install -r requirements.txt
#    系統工具：typst CLI、poppler-utils。
#    字型：Noto Serif/Sans/Mono CJK TC。

# 清除舊生成產物（手動建置時建議；VSCode「完整建置」工作會自動先執行此步）
python3 scripts/clean.py              # 或 --dry-run 僅預覽、--subject subject1 單科

# 1. Phase 1 分析（掃描 Markdown、完整性檢查；一次處理兩科目）
python3 scripts/analyze.py            # 或加 --check 僅稽核不寫檔

# 2. Phase 2–3 排版（Markdown→Typst→編譯兩版 PDF）
python3 scripts/build.py                 # 全部科目
python3 scripts/build.py --subject subject1   # 或單一科目

# 3. 印前後處理（出血框、補頁）
python3 scripts/make_print_pdf.py --in subjects/subject1/output/人工智慧基礎概論_從原理到企業應用_印刷版.pdf \
    --out subjects/subject1/output/人工智慧基礎概論_從原理到企業應用_印刷版.pdf
python3 scripts/make_print_pdf.py --in subjects/subject2/output/生成式 AI 應用與規劃_印刷版.pdf \
    --out subjects/subject2/output/生成式 AI 應用與規劃_印刷版.pdf

# 4. Phase 4 驗證（產 print_preflight.md）
python3 scripts/validate.py --subject subject1 --title "人工智慧基礎概論：從原理到企業應用"
python3 scripts/validate.py --subject subject2 --title "生成式 AI 應用與規劃"

# 5. EPUB 3（重排版；含 SVG 流程圖、epub.css 樣式）
python3 scripts/build_epub.py                 # 全部科目
python3 scripts/build_epub.py --subject subject1   # 或單一科目

# 6. 視覺檢查（渲染頁面為 PNG）
python3 scripts/render_preview.py --pdf subjects/subject1/output/人工智慧基礎概論_從原理到企業應用_預覽版.pdf \
    --out preview_renders/s1 --pages 1,14,16,46
```

### 使用 VSCode Tasks

workspace 根目錄的 `.vscode/tasks.json` 提供一鍵建置（工作目錄固定為 `book_project/`、
Python 直用 `.venv`）：

| 工作 | 內容 |
|---|---|
| `完整建置: 科目一` / `完整建置: 科目二` | clean → build → print → validate 依序執行 |
| `完整建置: 全部科目`（預設，Ctrl+Shift+B） | clean → analyze → 科目一管線 → 科目二管線 |
| 單一步驟 | `clean: 科目一/二/全部`、`analyze: 全科目`、`build: 科目一/二/全部`、`print: 科目一/二`、`validate: 科目一/二`、`preview: 科目一/二縮圖總覽` |

> 複合工作皆設 `dependsOrder: "sequence"`：VS Code 的 `dependsOn` 陣列預設**並行**，未標記 sequence 時 clean 會與 build 競跑、build→print→validate 亦會亂序。此設定確保「先清後建、依序建置」。

注意：`.vscode/` 依 repo 既有慣例不入版控（見根目錄 `.gitignore`）。

## 原始 Markdown 位置

- 科目一：`/mnt/sdcard/IPAS_AI/科目一_人工智慧基礎概論/`
- 科目二：`/mnt/sdcard/IPAS_AI/科目二_生成式AI應用與規劃/`

原始 Markdown 從未被覆寫；轉換產物僅寫入 `subjects/*/chapters/`。

### 習題 Markdown 語法

科目一至科目五所有有習題的章節（共 949 題）使用 GitHub 原生支援的標準 Markdown 引用區塊，不使用自訂 `:::exam` 容器：

```markdown
> **1.** 題幹\
> *考試出處*
>
> （A）選項一\
> （B）選項二\
> （C）選項三\
> （D）選項四
```

題幹與選項行尾的反斜線是 Markdown 硬換行；出處與答案、解講均保留在原稿中。GitHub 以引用區塊顯示，PDF／EPUB 轉換器則辨識這種引用區塊，沿用現有的 `exam-question`／`.exam-box` 題目卡樣式。原題選項見附圖時，引用區塊可省略四個文字選項，只保留題幹、出處與空的 `>`。轉換器仍保留舊 `:::exam` 格式的相容支援。

## 設計系統（templates/styles.typ）

- 色彩：正文 100% 黑、章節標題深藍、資訊框淺灰、程式碼底灰。
- 字型：正文／標題 Noto Sans CJK TC、程式碼 JetBrainsMono NF、引用框 Noto Serif CJK TC（見 [`FONTS.md`](FONTS.md)）。
- 字級（依排版規範 §3，`config.yaml` `font_sizes` 統一管理）：章標題 24pt、一層 17pt、二層 13pt、三層 12pt、正文 10.5pt、表格 9.5pt、程式碼 8.5pt（行內 9pt）、頁碼 8pt。
- 行距 1.55、標題不孤行（`par-first-inset`/`break` 控制）。
- 資訊框：考試重點／核心觀念／名詞解釋／實務案例／注意事項／常見錯誤（沿用原稿標記）。
- EPUB 樣式見 `templates/epub.css`（重排、程式碼橫向捲動、表格行動可讀）。

## 待印刷廠確認（見 reports/print_preflight.md）

PDF/X-4 版本、ICC Profile、正文 K100 CMYK 轉換、出血要求、騎馬釘厚度上限。
在取得這些資訊前，**不宣稱**符合 PDF/X-4 或完成最終印刷認證。
