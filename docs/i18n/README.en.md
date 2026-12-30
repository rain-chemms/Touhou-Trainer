# Touhou Trainer

A Windows desktop trainer for 13 mainline Touhou Project games. It reads and edits
live game memory and provides optional runtime damage, movement-speed and
shot/fire-rate multipliers. It does not modify game files and contains no game
data.

![Interface screenshot](../images/screenshots/screenshot.en.png)

## Supported games

| ID | Official English title |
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

## Features

- Read, set and lock current Power, Lives, Spell Cards (bombs) and, where the
  game exposes it, Score.
- Runtime damage multiplier (0.10–100.00×), player movement-speed multiplier
  (0.10–10.00×) and a shot/fire-rate multiplier that applies to both the main
  shot and options (0.10–10.00×).
- Patches are applied only to the running process and are restored when the
  multiplier is disabled or the trainer exits.
- Automatic version validation of the selected game executable.
- 18 interface languages and a scrollable language list.
- System DPI awareness with automatic Tk font scaling.

## Interface languages

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

See the [language index](README.md) for links to every localized README.

## Requirements

- Windows 10 or 11, 64-bit.
- Python 3.10 or newer (Python 3.12 recommended) with standard-library
  `tkinter`.
- PyInstaller is needed only to build the portable executable. The build script
  installs it into a temporary virtual environment if it is missing.
- A matching executable of the supported game version must already be running.

## Run from source

Run from the project root:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` accepts the IDs listed above. `--lang` accepts the interface language
codes used by the locale files (for example `en`, `de`, `pt-BR`, `zh-Hans`).
The trainer can also be started with `START.bat`.

## Build the portable release

Run from the project root:

```powershell
python th20_trainer\build_release.py
```

The script validates all locale files, builds the single-file executable with
PyInstaller, updates the SHA-256 in `release/使用说明.txt`, and creates
`release/TouhouTrainer-portable-win64.zip`. The localized JSON files are embedded
in the executable. `release/使用说明.txt` must exist; it is included in this
source tree, while the generated exe and zip are intentionally not committed.

## Project layout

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

## Documentation

- [Full technical manual (Chinese)](../../th20_trainer/README.md)
- [AI continuation notes](../AI_HANDOFF.md)
- [Language index](README.md)
- [Main project entry](../../README.md)

## Notes and limitations

- Use the trainer only with games you legally own. Game executables, data files
  and assets are not included in this repository.
- The trainer changes process memory only. Closing the trainer or restarting the
  game restores the original values and code bytes.
- Some entries share a single-instance mutex (TH12, TH13 and TH14); run only one
  of them at a time.
- If Windows display scaling is changed while the trainer is already running,
  the window may look temporarily soft until the trainer is restarted. Multi-monitor
  scaling changes are not handled by Per-Monitor V2 in this version.
- Arabic text is fully translated and rendered, but the overall interface layout
  is still left-to-right.
