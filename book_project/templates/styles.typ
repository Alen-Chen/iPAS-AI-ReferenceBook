// styles.typ — 設計系統：色彩、引用框、資訊框。
// 由 book.typ 以 #import 引入；show/set 規則寫於 book.typ（Typst 無法 import show 規則）。

// ── 色彩系統（黑白為主；彩色须可灰階辨識）──
#let chapter-accent = rgb("#1F3A5F")   // 深藍：章節識別／主要標題
#let body-color = rgb("#000000")       // 100% K 黑：正文
#let secondary-color = rgb("#404040")  // 深灰：次要文字
#let info-bg = rgb("#F2F2F2")          // 淺灰：資訊框背景
#let exam-accent = rgb("#1F4E79")      // 少量藍：考試重點
#let rule-color = rgb("#BBBBBB")       // 分隔線／表格框
#let code-bg = rgb("#F5F5F5")          // 程式碼背景

// ── 引用框（指引原文、版本說明等）──
// 引用文字依規範 §2.2 使用宋體（Noto Serif TC）；與 config.yaml fonts.quote 一致。
#let serif-font = ("Noto Serif CJK TC", "Noto Serif")
#let quote-box(body) = block(
  above: 6pt, below: 6pt,
  inset: 10pt,
  fill: rgb("#F7F7F7"),
  stroke: (left: 3pt + chapter-accent),
)[
  #set text(font: serif-font)
  #body
]

// ── 資訊框（考試重點／核心觀念／名詞解釋／實務案例／注意事項／常見錯誤）──
// 僅用於原稿已有明確標記者；kind 為標籤文字，不重新定義一般文字。
#let info-box(kind, body) = block(
  above: 8pt, below: 8pt,
  inset: 10pt,
  fill: info-bg,
  stroke: 0.75pt + chapter-accent,
  radius: 3pt,
)[
  #set text(size: 9.5pt)
  #text(fill: chapter-accent, weight: "bold")[#kind]
  #v(4pt)
  #body
]

// ── 〔延伸〕／〔補充〕行內高亮標示（取代舊〔延伸〕〔補充〕括號標記）──
// 設計原則：灰階可辨識。延伸＝琥珀黃（較亮 L*≈87）、補充＝藍（較深 L*≈70），明確區隔。
// 以字串引數呼叫（#mark-extend("延伸")），避免方括號與表格儲存格括號跳脫衝突。
#let mark-extend-bg = rgb("#FFD54F")
#let mark-supplement-bg = rgb("#29B6F6")
#let mark-extend(text) = box(fill: mark-extend-bg, inset: (x: 1.5pt, y: 0.5pt), radius: 2pt)[#text]
#let mark-supplement(text) = box(fill: mark-supplement-bg, inset: (x: 1.5pt, y: 0.5pt), radius: 2pt)[#text]

// ── 習題題目卡（習題區：題目＋選項淺色網底、題號＋出處、選項無符號）──
// 由 md2typst.py 的 :::exam 容器或標準 Markdown 習題引用區塊呼叫：
// exam-question(題號, 出處, 題目, 選項陣列)。
// 淺藍灰網底灰階可辨識且不影響閱讀；block 上下留白形成題目間 padding；選項逐行無列點。
#let exam-question-bg = rgb("#F4F6F8")
#let exam-question(number, source, question, options) = block(
  above: 11pt, below: 11pt,
  inset: 11pt,
  radius: 4pt,
  fill: exam-question-bg,
  stroke: none,
)[
  #set text(size: 10pt)
  #set par(leading: 0.8em, justify: false)
  #text(weight: "bold", fill: exam-accent)[#number.] #question#h(5pt)#text(size: 8.5pt, fill: secondary-color)[#source]
  #v(7pt)
  #for opt in options [
    #opt
    #v(3pt)
  ]
]

// ── 流程圖（垂直管線：節點框＋箭頭邊）──
// 由 md2typst.py 的 ```flow 围栏轉換呼叫：每行一個節點（處理階段），
// 以 ↓ 起首的行為邊（轉換說明）。節點＝置中向量框、邊＝置中箭頭＋說明文字，
// 不依賴等寬字型對齊，CJK 全形／半形混排轉 PDF 亦不會變形。
#let flow-node-bg = rgb("#EDF1F7")
#let flow-node(t, width: auto) = align(center)[
  #box(
    width: width,
    inset: (x: 12pt, y: 5pt),
    radius: 4pt,
    stroke: 0.9pt + chapter-accent,
    fill: flow-node-bg,
  )[
    #text(size: 10pt, weight: "bold")[#t]
  ]
]
#let flow-edge(label) = align(center)[
  #text(fill: chapter-accent, size: 12pt)[↓]#h(6pt)#text(size: 9pt, fill: secondary-color)[#label]
]
// 橫排鏈的箭頭格（可帶標籤）；色彩於 styles.typ 內部解析，章檔無需 import 色彩變數。
#let flow-arrow(label: none) = [
  #text(fill: chapter-accent, size: 12pt)[→]#if label != none [#h(3pt)#text(size: 8.5pt, fill: secondary-color)[#label]]
]
