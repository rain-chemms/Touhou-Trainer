# Touhou Trainer

Een desktoptrainer voor Windows voor 13 hoofdspellen van Touhou Project. Hij leest
en bewerkt het geheugen van het draaiende spel en biedt optionele
runtimevermenigvuldigers voor schade, bewegingssnelheid en vuursnelheid. Hij
wijzigt geen spelbestanden en bevat geen spelgegevens.

![Interface screenshot](../images/screenshots/screenshot.nl.png)

## Ondersteunde spellen

| ID | Officiële Engelse titel |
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

## Functies

- Huidige Power, levens, Spell Cards (bommen) en, als het spel die aanbiedt,
  score lezen, instellen en vergrendelen.
- Runtimevermenigvuldigers voor schade (0.10–100.00×), voor de bewegingssnelheid
  van de speler (0.10–10.00×) en voor de vuursnelheid, die zowel voor het
  hoofdschot als voor de opties geldt (0.10–10.00×).
- Patches worden alleen op het draaiende proces toegepast en worden teruggedraaid
  wanneer de vermenigvuldiger wordt uitgeschakeld of de trainer wordt afgesloten.
- Automatische versiecontrole van het geselecteerde uitvoerbare spelbestand.
- 18 interfacetalen en een scrollbare talenlijst.
- DPI-bewustzijn op systeemniveau met automatische schaling van Tk-lettertypen.

## Interfacetalen

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Zie de [talenindex](README.md) voor links naar alle gelokaliseerde README's.

## Vereisten

- Windows 10 of 11, 64 bits.
- Python 3.10 of nieuwer (Python 3.12 aanbevolen) met `tkinter` uit de
  standaardbibliotheek.
- PyInstaller is alleen nodig om het draagbare uitvoerbare bestand te bouwen.
  Het buildscript installeert het in een tijdelijke virtuele omgeving als het
  ontbreekt.
- Er moet al een overeenkomend uitvoerbaar bestand van de ondersteunde
  spelversie draaien.

## Vanuit de broncode starten

Voer dit uit vanaf de projecthoofdmap:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` accepteert de hierboven vermelde ID's. `--lang` accepteert de
taalcodes voor de interface die in de localebestanden worden gebruikt
(bijvoorbeeld `en`, `de`, `pt-BR`, `zh-Hans`). De trainer kan ook worden gestart
met `START.bat`.

## Draagbare release bouwen

Voer dit uit vanaf de projecthoofdmap:

```powershell
python th20_trainer\build_release.py
```

Het script valideert alle localebestanden, bouwt met PyInstaller één uitvoerbaar
bestand, werkt de SHA-256 bij in `release/使用说明.txt` en maakt
`release/TouhouTrainer-portable-win64.zip` aan. De gelokaliseerde JSON-bestanden
zijn in het uitvoerbare bestand ingebed. `release/使用说明.txt` moet bestaan;
het bestand staat in deze bronmap, terwijl de gegenereerde exe en zip opzettelijk
niet worden gecommit.

## Projectindeling

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI, geheugenbackends en runtime-patches
│  ├─ i18n.py               # talen laden, aliassen en fallback
│  ├─ build_release.py      # releasebuilder
│  ├─ README.md             # volledige technische handleiding (Chinees)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 JSON-catalogi
├─ release/使用说明.txt      # eindgebruikershandleiding en bestand voor hash-placeholder/bijwerking
├─ docs/
│  ├─ AI_HANDOFF.md         # gedetailleerde overdrachtsnotities voor AI-agenten
│  ├─ images/
│  └─ i18n/                 # gelokaliseerde README-bestanden
├─ AGENTS.md                # korte instapregels voor AI-agenten
├─ README.md                # hoofdingang van het project
└─ .gitignore
```

## Documentatie

- [Volledige technische handleiding (Chinees)](../../th20_trainer/README.md)
- [Overdrachtsnotities voor AI-agenten](../AI_HANDOFF.md)
- [Talenindex](README.md)
- [Hoofdingang van het project](../../README.md)

## Opmerkingen en beperkingen

- Gebruik de trainer alleen met spellen die je legaal bezit. Uitvoerbare
  spelbestanden, gegevensbestanden en assets zijn niet in deze repository
  opgenomen.
- De trainer wijzigt alleen procesgeheugen. Als je de trainer sluit of het spel
  opnieuw start, worden de oorspronkelijke waarden en codebytes hersteld.
- Sommige vermeldingen delen één mutex voor één instantie (TH12, TH13 en TH14);
  start er tegelijkertijd slechts één.
- Als de weergaveschaling van Windows wordt gewijzigd terwijl de trainer al
  draait, kan het venster tijdelijk onscherp lijken tot de trainer opnieuw wordt
  gestart. Schalingswijzigingen bij meerdere monitoren worden in deze versie
  niet door Per-Monitor V2 afgehandeld.
- Arabische tekst is volledig vertaald en wordt weergegeven, maar de indeling van
  de interface als geheel blijft van links naar rechts.
