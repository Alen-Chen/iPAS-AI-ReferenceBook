# 06 — 出版管線（Linux 專用）

## 管線

```
Markdown（唯讀來源） → analyze.py → render_mermaid.py（build 自動呼叫）
  → md2typst.py → build.py（Typst 編譯印刷版 + 預覽版）
  → make_print_pdf.py（出血框、補頁） → validate.py（印前報告）
  → build_epub.py（Pandoc → EPUB 3，SVG 流程圖、MathML 數學）
  → render_preview.py（PDF → PNG 視覺檢查）
```

執行順序（單科）：

```bash
cd book_project
python3 scripts/analyze.py --subject subject1
python3 scripts/build.py --subject subject1          # 含 mermaid PNG 渲染
python3 scripts/make_print_pdf.py \
  --in subjects/subject1/output/book_print.pdf \
  --out subjects/subject1/output/book_print.pdf
python3 scripts/validate.py --subject subject1 --title "<book title>"
python3 scripts/build_epub.py --subject subject1
python3 scripts/render_preview.py --pdf subjects/subject1/output/book_preview.pdf \
  --out preview_renders/s1 --pages 1,14,16,46
```

`--subject` 的可用值由 `config.yaml` 的 `books:` 動態決定；不指定則處理
全部科目。`clean.py --subject <id>` 只清除生成產物（`chapters/`、
`book_*.typ`、`output/`、`reports/`），不動來源、模板與設定。

## 設定與生成邊界

- `config.yaml` 是唯一設定來源：書名、章節 glob、頁面（A5 148×210 mm、
  出血 3 mm）、字級、字型堆疊、色彩、目錄深度、頁數倍數（4）。
  腳本不得寫死這些值——模板版已把作者、聲明、授權、章數與科目清單
  改為讀設定（原倉庫寫死的 `"Alen Chen"`、iPAS 聲明、16 章、subject1–5
  choices 皆已參數化）。
- 來源 Markdown 永遠唯讀；轉換產物只寫入 `subjects/*/chapters/`。
- 生成產物（`chapters/*.typ`、`book_*.typ`、PDF/EPUB、`reports/`、
  Mermaid PNG/SVG、`node_modules/`）一律 gitignored，可重產。

## 關鍵機制（不要繞過）

- `build.py` 先呼叫 `render_subject`，mermaid 失敗即中止建置，避免 PDF
  嵌 stale/缺失圖。
- 印刷版與預覽版由同一 `generate_book_typ` 來源編譯（只差 `bleed`），
  內容永不分歧；`make_print_pdf.py` 設定 MediaBox 154×216 / TrimBox
  148×210 / BleedBox 並補頁至 4 的倍數。
- `md2typst.py` 透過 Pandoc 把 GitHub 數學轉 Typst，表格儲存格數學以
  placeholder 保護；`build_epub.py` 用 `tex_math_dollars` + `--mathml`。
- 引用區塊習題 → Typst `#exam-question()` 題卡、EPUB `::: {.exam-box}`
  fenced div（不可用 raw HTML div，否則內層 Markdown 不會被解析）。

## 誠實的印前原則

`validate.py` 的 `print_preflight.md` 只對已驗證項目標 PASS；PDF/X-4、
ICC Profile、K100 CMYK、出血要求、騎馬釘厚度在印刷廠確認前一律
`PENDING`。沒有印刷廠資訊時絕不宣稱合規。EPUB 的 CJK 檢查依語言：
zh-Hant 僅 TC 變體、zh-Hans 僅 SC 變體、en 不檢查 CJK 變體。

## 模板來源

`assets/pipeline-template/` 是 IPAS_AI `book_project/` 在 HEAD `51cd1cc`
的快照，經參數化（章數、作者、聲明、授權、中文數字 `cn_to_int`、
動態 `--subject`、Puppeteer 不寫死 Chrome 路徑）。原倉庫 `book_project/`
本身不因此修改。
