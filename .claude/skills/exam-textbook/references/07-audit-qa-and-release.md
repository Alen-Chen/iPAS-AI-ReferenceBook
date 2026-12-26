# 07 — 稽核、QA 與交付

## 自動稽核（先跑）

```bash
cd book_project
python3 scripts/analyze.py --check              # 錯誤時 exit 1（CI 模式）
python3 scripts/analyze.py --subject subject1   # 產 chapter_manifest / content_audit
python3 scripts/validate.py --subject subject1 --title "<book title>"
```

`analyze.py` 檢查：章節數是否等於 `expected_chapters`、章號是否連續
1..N、每章 H1、未閉合程式碼圍欄、過短章節（warning）、遺留 `:::exam`
（warning）。另外人工 grep：

```bash
grep -rn '^::: *exam' --include='*.md' . --exclude-dir=.venv --exclude-dir=.git
grep -rn 'TODO' --include='*.md' . --exclude-dir=.venv --exclude-dir=.git
grep -rn '〔延伸〕\|〔補充〕' --include='*.md' . --exclude-dir=.venv --exclude-dir=.git
```

## 內容稽核清單

- [ ] 每章章首引用塊三行齊全（課程週次、指引章節、版本說明）
- [ ] `## 本章學習目標` 存在，延伸目標帶標記
- [ ] 節號 `Y.Z` / 小節 `Y.Z.W` 連續，無重號
- [ ] `## 課後練習` 只有題目，答案都在附錄 A（或指標存在）
- [ ] `## 習題` 題號章內連續、每題有出處、卡外有 `**答案：（X）**` 與 `**解講**`
- [ ] 考古題數量對帳：引用區塊卡數 = 套數 × 每套題數（缺題在 progress 標明）
- [ ] 數學：`$` 成對、表格內用 `\mid`/`\lvert`、貨幣未誤轉
- [ ] mermaid：無 ASCII art、無 ` ```flow`、建置可渲染
- [ ] 目錄 / 大綱 / 根目錄 README / `config.yaml` glob 四處連結與檔名一致
- [ ] 延伸內容全部標記；官方 PDF 未入版控（`git status` 不含 `official_references/*.pdf`）

## 建置驗收（Linux）

- [ ] `analyze.py --check` 0 錯誤
- [ ] 印刷版頁數為 4 的倍數、MediaBox 154×216 / TrimBox 148×210、字型全嵌入
- [ ] 預覽版 A5、書籤存在、文字溢出 0
- [ ] EPUB 3 可開啟、OPF `dc:title`/`dc:creator`/`dc:language` 正確、exam-box
      數等於來源引用區塊卡數、mermaid 為 SVG
- [ ] `render_preview.py` 視覺檢查：書名頁、目錄、章開頁、表格頁、程式碼頁
- [ ] `print_preflight.md` 中 PDF/X-4、ICC、K100、出血、厚度仍為 PENDING（未確認）

## 技能 Evals（開發技能時用）

三個情境，逐一評分（每項 PASS/FAIL，全部 PASS 才算通過）：

1. **有指引＋勘誤**：給定 1 科 3 章設定與指引摘要 → 設定檔正確、章節骨架
   含勘誤版本說明、延伸標記正確。
2. **無指引僅大綱**：只有考試名稱與章節主題 → 不編造官方定義、降級模式
   標示清楚、習題節刪除。
3. **含考古題**：給定 1 套 3 題 → 引用區塊卡格式正確、連續編號、出處
   完整、答案在卡外、解講白話。

評分記錄寫入 `memory-bank/progress.md` 的「技能驗證」小節。

## 交付格式

```
已完成：<科目/章節清單>、<建置產物與頁數>
稽核：analyze 0 錯誤；validate 溢出 0、字型全嵌入；EPUB exam-box N/N
PENDING：PDF/X-4、ICC、K100、出血、騎馬釘厚度（待印刷廠確認）
下一步：<具體指令或待辦>
```

不宣稱「印好可印」或「考試保證」。
