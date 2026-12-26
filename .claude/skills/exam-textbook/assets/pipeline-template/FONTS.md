# 字型授權與管理（FONTS）

本專案所有字型均採用 **SIL Open Font License 1.1（OFL 1.1）** 授權，允許商業使用、
數位出版、PDF／EPUB 字型嵌入與子集化（subset embedding）。本文件依出版規範 §10
保存字型名稱、版本、官方下載網址、授權與安裝日期，作為合規存檔。

文件建立日期：2026-12-19

## 一、字型清單

| 用途 | Typst 使用名稱 | 版本 | 授權 | 官方下載網址 | 系統檔案 |
|---|---|---|---|---|---|
| 正文／標題／表格／圖說 | `Noto Sans CJK TC` | 2.004 | OFL 1.1 | https://github.com/notofonts/noto-cjk | `/usr/share/fonts/noto-cjk/NotoSansCJK-*.ttc` |
| 程式碼中文 fallback | `Noto Sans Mono CJK TC` | 2.004 | OFL 1.1 | https://github.com/notofonts/noto-cjk | `/usr/share/fonts/noto-cjk/NotoSansCJK-*.ttc` |
| 引用框（宋體） | `Noto Serif CJK TC` | 2.003 | OFL 1.1 | https://github.com/notofonts/noto-cjk | `/usr/share/fonts/noto-cjk/NotoSerifCJK-*.ttc` |
| 程式碼（等寬） | `JetBrainsMono NF` | JetBrains Mono 2.304 ＋ Nerd Fonts 3.5.1 | OFL 1.1 | https://github.com/ryanoasis/nerd-fonts （基底：https://github.com/JetBrains/JetBrainsMono） | `/usr/share/fonts/TTF/JetBrainsMonoNerdFont-*.ttf` |

系統檔案日期（安裝日期）：Noto CJK 為 2025-02-03；JetBrainsMono Nerd Font 為 10 月（系統安裝）。

## 二、字型 fallback 順序（`config.yaml` → `fonts`）

- **正文／標題**：`Noto Sans CJK TC → Noto Sans`
- **程式碼**：`JetBrainsMono NF → Noto Sans Mono CJK TC → Noto Sans Mono`
- **引用框**：`Noto Serif CJK TC → Noto Serif`

## 三、授權與嵌入權限（OFL 1.1）

所有字型均為 OFL 1.1，明確允許：

- 商業使用與數位出版。
- PDF／EPUB 字型嵌入（含子集嵌入）。Typst 輸出之 PDF 已將所有字型以子集方式嵌入
  （PDF 字型名稱具子集前綴，如 `VZJWSD+NotoSansCJKtc-Regular`）。
- 與軟體一同散布。

OFL 1.1 限制：不得單獨販賣字型；修改後散布须保留授權聲明並使用不同名稱。
**本專案未修改任何字型檔案**，僅以子集方式嵌入 PDF／EPUB，符合 OFL 1.1。

OFL 1.1 授權全文：https://scripts.sil.org/OFL （各字型檔 name table 之 name ID 13
亦嵌入授權聲明）。

## 四、版本查證

版本號取自字型檔 name table（name ID 5「version string」）：

- `Noto Sans CJK TC`：`Version 2.004;hotconv 1.0.118;makeotfexe 2.5.65603`
- `Noto Serif CJK TC`：`Version 2.003;hotconv 1.1.1;makeotfexe 2.6.0`
- `JetBrainsMono NF`：`Version 2.304; ttfautohint (v1.8.4.7-5d5b);Nerd Fonts 3.5.1`

## 五、與規範之對應備註

- 規範 §2 首选「Noto Sans TC／Noto Serif TC」（Google Fonts 命名）；本專案使用其
  **同源**之 noto-cjk 版本「Noto Sans CJK TC／Noto Serif CJK TC」（思源黑體／思源宋體，
  相同設計與字形）。
- 規範 §2.3 首选「JetBrains Mono」；本專案使用 **JetBrainsMono Nerd Font**
  （Nerd Fonts 3.5.1 修補版，基底為 JetBrains Mono 2.304，字形設計與度量相同）。
  Typst／fontconfig 解析名稱為 `JetBrainsMono NF`。
- 規範 §2.4 禁止因缺字替換為簡體（SC）或日本（JP）字型；`validate.py` 的
  「CJK 区域变体」檢查確認輸出 PDF 僅使用 **TC** 變體（PASS）。

## 六、EPUB 字型策略

EPUB 3 之 CJK 字型採**系統 fallback**（完整嵌入 16MB+ 之 CJK 字型不切實際）；
CSS `font-family` 設定合理 fallback 鏈（見 `templates/epub.css`）。此符合規範 §9
「設定合理的系統字型 fallback」。