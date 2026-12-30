# Touhou Trainer

Ein Windows-Desktop-Trainer für 13 Hauptteile des Touhou Project. Er liest und
verändert den Arbeitsspeicher des laufenden Spiels und bietet optionale
Laufzeit-Multiplikatoren für Schaden, Bewegungsgeschwindigkeit und Schussrate.
Er verändert keine Spieldateien und enthält keine Spieldaten.

![Interface screenshot](../images/screenshots/screenshot.de.png)

## Unterstützte Spiele

| ID | Offizieller englischer Titel |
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

## Funktionen

- Aktuelle Power, Leben, Spell Cards (Bomben) und, sofern das Spiel es
  bereitstellt, die Punktzahl lesen, setzen und fixieren.
- Laufzeit-Multiplikatoren für Schaden (0.10–100.00×), für die
  Bewegungsgeschwindigkeit des Spielers (0.10–10.00×) und einen
  Schussratenmultiplikator, der sowohl für den Hauptschuss als auch für die
  Optionen gilt (0.10–10.00×).
- Patches werden nur auf den laufenden Prozess angewendet und zurückgenommen,
  wenn der Multiplikator deaktiviert wird oder der Trainer beendet wird.
- Automatische Versionsprüfung der ausführbaren Datei des ausgewählten Spiels.
- 18 Oberflächensprachen und eine scrollbare Sprachliste.
- System-DPI-Awareness mit automatischer Skalierung der Tk-Schrift.

## Oberflächensprachen

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Siehe den [Sprachindex](README.md) für Links zu allen lokalisierten READMEs.

## Anforderungen

- Windows 10 oder 11, 64 Bit.
- Python 3.10 oder neuer (Python 3.12 empfohlen) mit `tkinter` aus der
  Standardbibliothek.
- PyInstaller wird nur zum Erstellen der portablen ausführbaren Datei benötigt.
  Das Build-Skript installiert es in einer temporären virtuellen Umgebung, wenn
  es fehlt.
- Eine passende ausführbare Datei der unterstützten Spielversion muss bereits
  laufen.

## Aus dem Quellcode starten

Führen Sie im Projektstammverzeichnis aus:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` akzeptiert die oben aufgeführten IDs. `--lang` akzeptiert die
Schnittstellensprachcodes der Locale-Dateien (zum Beispiel `en`, `de`, `pt-BR`,
`zh-Hans`). Der Trainer kann auch mit `START.bat` gestartet werden.

## Portables Release erstellen

Führen Sie im Projektstammverzeichnis aus:

```powershell
python th20_trainer\build_release.py
```

Das Skript validiert alle Locale-Dateien, erstellt mit PyInstaller die
ausführbare Einzeldatei, aktualisiert den SHA-256-Wert in
`release/使用说明.txt` und erzeugt `release/TouhouTrainer-portable-win64.zip`.
Die lokalisierten JSON-Dateien sind in die ausführbare Datei eingebettet.
`release/使用说明.txt` muss vorhanden sein; sie ist in diesem Quellbaum
enthalten, während die erzeugte exe und die ZIP-Datei absichtlich nicht
eingecheckt werden.

## Projektstruktur

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI, Speicher-Backends und Laufzeit-Patches
│  ├─ i18n.py               # Laden der Sprachen, Aliase und Fallback
│  ├─ build_release.py      # Release-Builder
│  ├─ README.md             # vollständiges technisches Handbuch (Chinesisch)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 JSON-Kataloge
├─ release/使用说明.txt      # Endbenutzerhandbuch und Datei für Hash-Platzhalter/Aktualisierung
├─ docs/
│  ├─ AI_HANDOFF.md         # ausführliche Übergabenotizen für KI-Agenten
│  ├─ images/
│  └─ i18n/                 # lokalisierte README-Dateien
├─ AGENTS.md                # kurze Einstiegsregeln für KI-Agenten
├─ README.md                # Hauptprojekt-Einstieg
└─ .gitignore
```

## Dokumentation

- [Vollständiges technisches Handbuch (Chinesisch)](../../th20_trainer/README.md)
- [Übergabenotizen für KI-Agenten](../AI_HANDOFF.md)
- [Sprachindex](README.md)
- [Hauptprojekt-Einstieg](../../README.md)

## Hinweise und Einschränkungen

- Verwenden Sie den Trainer nur mit Spielen, die Sie rechtmäßig besitzen.
  Ausführbare Dateien, Datendateien und Assets der Spiele sind nicht in diesem
  Repository enthalten.
- Der Trainer verändert nur den Arbeitsspeicher des Prozesses. Beim Schließen des
  Trainers oder Neustarten des Spiels werden die ursprünglichen Werte und
  Codebytes wiederhergestellt.
- Einige Einträge teilen sich einen Single-Instance-Mutex (TH12, TH13 und TH14);
  führen Sie immer nur einen davon gleichzeitig aus.
- Wenn die Windows-Anzeigeskalierung geändert wird, während der Trainer bereits
  läuft, kann das Fenster vorübergehend unscharf aussehen, bis der Trainer neu
  gestartet wird. Skalierungsänderungen bei mehreren Monitoren werden von
  Per-Monitor V2 in dieser Version nicht verarbeitet.
- Arabischer Text ist vollständig übersetzt und wird gerendert, das gesamte
  Layout der Oberfläche ist jedoch weiterhin von links nach rechts ausgerichtet.
