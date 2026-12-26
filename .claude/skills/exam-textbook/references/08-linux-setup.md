# 08 — Linux 環境設定

本技能**僅支援 Linux**。若 `check_env.py` 判定非 POSIX 系統，停止並說明
需求，不要嘗試 Windows/PowerShell 替代方案。

## 一鍵檢查

```bash
python3 .claude/skills/exam-textbook/scripts/check_env.py
```

輸出 `PASS` / `FAIL` / `PENDING`；有 `FAIL` 時退出碼為 1。`mmdc` 未安裝
屬 `PENDING`（尚未 `npm install`），不阻塞腳手架。

## 安裝（依發行版擇一）

| 依賴 | Debian / Ubuntu | Fedora | Arch |
|---|---|---|---|
| Python ≥ 3.12 | `apt install python3 python3-venv` | `dnf install python3` | `pacman -S python` |
| poppler-utils | `apt install poppler-utils` | `dnf install poppler-utils` | `pacman -S poppler` |
| Node.js 22 + npm | 官方 NodeSource 或 `apt install nodejs npm` | `dnf install nodejs npm` | `pacman -S nodejs npm` |
| Noto CJK 字型 | `apt install fonts-noto-cjk` | `dnf install google-noto-sans-cjk-fonts` | `pacman -S noto-fonts-cjk` |
| JetBrains Mono | `apt install fonts-jetbrains-mono` | `dnf install jetbrains-mono-fonts` | `pacman -S jetbrains-mono` |

Typst（0.15.1）：下載官方 Linux 二進位檔放入 `PATH`，或 `cargo install typst-cli`。
Chromium：`@mermaid-js/mermaid-cli` 的 puppeteer 會在 `npm install` 時下載
內附 Chromium；模板的 `puppeteer-config.json` 不寫死 Chrome 路徑。若需使用
系統 Chrome，取消註解 `executablePath`（Linux 路徑）。

## 專案依賴

```bash
python3 -m venv .venv
.venv/bin/pip install -r book_project/requirements.txt   # PyYAML/pikepdf/PyMuPDF/Pillow/pypandoc_binary
cd book_project/tools/mermaid && npm install && cd ../..
```

`pypandoc_binary` 內含 Pandoc 3.9 二進位，EPUB 不需 root。

## 常見問題

- `typst: command not found`：Typst 未裝或不在 PATH；`check_env.py` 會標 FAIL。
- `pdffonts: command not found`：缺 poppler-utils（`validate.py` 需要）。
- Typst 缺字警告：Noto CJK 字型未安裝，fontconfig 會以替代字型補齊並破壞
  繁中排版；先裝字型再建置。
- mermaid 渲染 `ConnectionClosedError`：`render_mermaid.py` 內建 4 次重試；
  仍失敗時檢查 Chromium 下載是否完成，必要時 `--force` 重渲染。
- `mmdc: not found`：在 `book_project/tools/mermaid` 執行 `npm install`。
