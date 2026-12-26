# 05 — 流程圖、數學公式與標記

## 流程圖：只用 ```mermaid

- 所有流程圖、架構圖、決策流程寫成 ```mermaid 圍欄，置於章節 Markdown 中，
  可在 GitHub 直接預覽、可 diff 審查。
- 禁止：ASCII art（```text 繪圖）、舊 ```flow 圍欄（已從 `md2typst.py` 移除，
  只會退化成程式碼區塊）。
- 管線渲染：`render_mermaid.py` 以 `@mermaid-js/mermaid-cli` 渲染，PNG
  （scale 6，PDF 用）與 SVG（EPUB 用），以內容雜湊增量快取至
  `subjects/<id>/assets/mermaid/<hash>.{png,svg}`（gitignored）。
  `build.py` 建置前自動渲染，失敗即中止——不要手動放圖。
- 改了 `tools/mermaid/mermaid-config.json` 或 mmdc 版本後，必須
  `render_mermaid.py --force` 全部重渲染（快取不隨 `clean.py` 清除）。
- 字型：Noto Sans CJK TC（zh-Hans 改 CJK SC、en 改 Noto Sans），見
  `tools/mermaid/mermaid-config.json` 的 `fontFamily`。

## 數學：GitHub LaTeX 預設

- 行內 `$…$`、獨立行 `$$…$$`，GitHub/MathJax、Typst（經 Pandoc 轉換）與
  EPUB（MathML）共用同一來源。
- 適合：希臘字母、上下標、分數、總和、根號、不等式、條件（`\mid`）、絕對值（`\lvert…\rvert`）。
- 數學式內只在必要時用 `\text{...}` 放中文。
- **不要轉成數學**：概念定義 `＝`、工作流 `×`、程式碼、mermaid 區塊、URL、
  貨幣（如 `NT$5,000`）。表格儲存格內優先用 `\mid`/`\lvert`，避免裸 `|`
  切斷表格欄位。貨幣成對出現（如 `$5 … $15`）時，轉換器以 `_is_inline_math`
  保留為原文。

## 標記：延伸與補充

| 標記 | zh-Hant | zh-Hans | en | 用途 |
|---|---|---|---|---|
| 延伸 | `<mark>延伸</mark>` | `<mark>延伸</mark>` | `<mark>Extended</mark>` | 超出官方指引的內容 |
| 補充 | `<mark>補充</mark>` | `<mark>补充</mark>` | `<mark>Supplementary</mark>` | 習題解講中的補充知識點 |

- 延伸標記放段首或標題尾；範例：`### 1.5 <mark>延伸</mark>AI 治理概念總論`、
  `<mark>延伸</mark>五項動因各自有具體的技術註腳…`。
- 補充只用於習題 `**補充知識點**` 區塊。
- 歷史的 `〔延伸〕`、`〔補充〕` 括號寫法不再使用；既有專案若混用，
  以該科目目前主流寫法為準，改寫時統一。
- Typst 渲染：`styles.typ` 的 `mark-extend`（琥珀黃）/`mark-supplement`（藍），
  灰階仍可辨識；EPUB 用 `epub.css` 的 `mark` 樣式。
