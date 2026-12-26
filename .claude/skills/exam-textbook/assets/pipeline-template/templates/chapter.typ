// chapter.typ — 章節模板：開頁 + 頁眉（奇數頁＝章名、偶數頁＝書名簡稱）。
// h1：完整章標題（含「第Y章」，供目錄）；short-title：書名簡稱（偶數頁頁眉）。
// first：true 时不做 pagebreak（供正文第一頁緊接計數重置）。
#let chapter(h1, short-title, body, first: false) = {
  if not first {
    pagebreak()
  }
  set page(header: context [
    #if calc.even(here().page()) [#short-title] else [#h1]
  ])
  heading[#h1]
  body
}
