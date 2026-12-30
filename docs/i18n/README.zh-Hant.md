# Touhou Trainer

用於 13 款東方 Project 正傳作品的 Windows 桌面修改器。會讀取並修改執行中的遊戲記憶體，並提供選用的執行期傷害、移動速度與射速倍率。程式不會修改遊戲檔案，也不包含任何遊戲資料。

![介面截圖](../images/screenshots/screenshot.zh-Hant.png)

## 支援的遊戲

| ID | 官方英文標題 |
|---|---|
| TH20 | Fossilized Wonders |
| TH18 | Unconnected Marketeers |
| TH17 | Wily Beast and Weakest Creature |
| TH16 | Hidden Star in Four Seasons |
| TH15 | Legacy of Lunatic Kingdom |
| TH14 | Double Dealing Character |
| TH13 | Ten Desires |
| TH12 | Undefined Fantastic Object |
| TH11 | Subterranean Animism |
| TH10 | Mountain of Faith |
| TH08 | Imperishable Night |
| TH07 | Perfect Cherry Blossom |
| TH06 | The Embodiment of Scarlet Devil |

## 功能

- 讀取、設定與鎖定目前的火力、殘機、符卡（炸彈），以及遊戲有提供時的分數。
- 執行期傷害倍率（0.10–100.00 倍）、自機移動速度倍率（0.10–10.00 倍），以及同時套用於主機與子機的射速倍率（0.10–10.00 倍）。
- 補丁只套用於執行中的行程，並在停用倍率或關閉修改器時還原。
- 自動驗證所選遊戲執行檔的版本。
- 18 種介面語言與可捲動的語言清單。
- 系統 DPI 感知與自動 Tk 字型縮放。

## 介面語言

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

各語言版 README 的連結請見[語言索引](README.md)。

## 系統需求

- Windows 10 或 11，64 位元。
- Python 3.10 或更新版本（建議 Python 3.12），並具備標準函式庫的 `tkinter`。
- 只有在建置免安裝執行檔時才需要 PyInstaller。若尚未安裝，建置腳本會將其安裝到暫存的虛擬環境。
- 支援的遊戲版本對應執行檔必須已經在執行中。

## 從原始碼執行

在專案根目錄執行：

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` 接受上方列出的 ID。`--lang` 接受各語言檔案使用的介面語言代碼（例如 `en`、`de`、`pt-BR`、`zh-Hans`）。
也可以透過 `START.bat` 啟動修改器。

## 建置免安裝版本

在專案根目錄執行：

```powershell
python th20_trainer\build_release.py
```

腳本會驗證所有語言檔案，使用 PyInstaller 建置單一檔案執行檔，更新 `release/使用说明.txt` 中的 SHA-256，並建立 `release/TouhouTrainer-portable-win64.zip`。各語言的 JSON 檔會內嵌於執行檔中。`release/使用说明.txt` 必須存在；此原始碼樹已包含該檔，而產生的 exe 與 zip 則刻意不提交至版本庫。

## 專案結構

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI, memory backends and runtime patches
│  ├─ i18n.py               # language loading, aliases and fallback
│  ├─ build_release.py      # release builder
│  ├─ README.md             # full technical manual (Chinese)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 JSON catalogs
├─ release/使用说明.txt      # end-user manual and hash placeholder/update file
├─ docs/
│  ├─ AI_HANDOFF.md         # detailed continuation notes for AI agents
│  ├─ images/
│  └─ i18n/                 # localized README files
├─ AGENTS.md                # short AI-agent entry rules
├─ README.md                # main project entry
└─ .gitignore
```

## 文件

- [完整技術手冊（簡體中文）](../../th20_trainer/README.md)
- [AI 續作筆記](../AI_HANDOFF.md)
- [語言索引](README.md)
- [專案主要入口](../../README.md)

## 注意事項與限制

- 請僅將修改器用於您合法擁有的遊戲。本儲存庫不包含遊戲執行檔、資料檔與資產。
- 修改器只變更行程記憶體。關閉修改器或重新啟動遊戲後，原始數值與程式碼位元組就會還原。
- 部分項目共用單一執行個體互斥鎖（TH12、TH13 與 TH14）；同一時間只能執行其中一款。
- 若在修改器執行期間變更 Windows 顯示縮放，視窗可能會暫時顯得模糊，直到重新啟動修改器為止。此版本不透過 Per-Monitor V2 處理多螢幕縮放變更。
- 阿拉伯文已完整翻譯與顯示，但整體介面配置仍為由左至右。
