# Touhou Trainer

Un trainer desktop Windows per 13 giochi principali della serie Touhou
Project. Legge e modifica la memoria del gioco in tempo reale e offre
moltiplicatori facoltativi applicati a runtime per i danni, la velocità di
movimento e la cadenza di fuoco (tiro principale e opzioni). Non modifica i file
di gioco e non contiene dati di gioco.

![Interface screenshot](../images/screenshots/screenshot.it.png)

## Giochi supportati

| ID | Titolo inglese ufficiale |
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

## Funzionalità

- Legge, imposta e blocca Potenza, Vite, Carte incantesimo (bombe) e, dove il
  gioco lo espone, il Punteggio.
- Moltiplicatore danni a runtime (0.10–100.00×), moltiplicatore della velocità
  di movimento del giocatore (0.10–10.00×) e moltiplicatore della cadenza di
  fuoco applicato sia al tiro principale sia alle opzioni (0.10–10.00×).
- Le patch vengono applicate solo al processo in esecuzione e ripristinate quando
  il moltiplicatore viene disattivato o il trainer viene chiuso.
- Convalida automatica della versione dell'eseguibile del gioco selezionato.
- 18 lingue dell'interfaccia e un elenco delle lingue scorrevole.
- Supporto del DPI di sistema con ridimensionamento automatico dei caratteri Tk.

## Lingue dell'interfaccia

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Vedi l'[indice delle lingue](README.md) per i collegamenti a tutti i file README
localizzati.

## Requisiti

- Windows 10 o 11, a 64 bit.
- Python 3.10 o versioni successive (consigliato Python 3.12) con `tkinter` della
  libreria standard.
- PyInstaller è necessario solo per compilare l'eseguibile portatile. Lo script
  di build lo installa in un ambiente virtuale temporaneo se non è presente.
- Deve essere già in esecuzione un'istanza dell'eseguibile corrispondente alla
  versione di gioco supportata.

## Esecuzione dal codice sorgente

Esegui dalla radice del progetto:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` accetta gli ID elencati sopra. `--lang` accetta i codici lingua
dell'interfaccia usati dai file di locale (ad esempio `en`, `de`, `pt-BR`,
`zh-Hans`). Il trainer può essere avviato anche con `START.bat`.

## Compilazione della versione portatile

Esegui dalla radice del progetto:

```powershell
python th20_trainer\build_release.py
```

Lo script convalida tutti i file di locale, compila l'eseguibile in un unico file
con PyInstaller, aggiorna lo SHA-256 in `release/使用说明.txt` e crea
`release/TouhouTrainer-portable-win64.zip`. I file JSON localizzati sono
incorporati nell'eseguibile. `release/使用说明.txt` deve esistere; è incluso in
questo albero dei sorgenti, mentre l'exe e lo zip generati non vengono
intenzionalmente sottoposti a commit.

## Struttura del progetto

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI, backend di memoria e patch a runtime
│  ├─ i18n.py               # caricamento lingue, alias e fallback
│  ├─ build_release.py      # generatore della release
│  ├─ README.md             # manuale tecnico completo (cinese)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 cataloghi JSON
├─ release/使用说明.txt      # manuale utente e file per placeholder/aggiornamento dell'hash
├─ docs/
│  ├─ AI_HANDOFF.md         # note dettagliate di continuazione per gli agenti IA
│  ├─ images/
│  └─ i18n/                 # file README localizzati
├─ AGENTS.md                # brevi regole di ingresso per gli agenti IA
├─ README.md                # voce principale del progetto
└─ .gitignore
```

## Documentazione

- [Manuale tecnico completo (cinese)](../../th20_trainer/README.md)
- [Note di continuazione per l'IA](../AI_HANDOFF.md)
- [Indice delle lingue](README.md)
- [Voce principale del progetto](../../README.md)

## Note e limitazioni

- Usa il trainer solo con giochi che possiedi legalmente. Gli eseguibili, i file
  di dati e le risorse di gioco non sono inclusi in questo repository.
- Il trainer modifica solo la memoria del processo. Chiudere il trainer o
  riavviare il gioco ripristina i valori e i byte di codice originali.
- Alcune voci condividono un mutex a istanza singola (TH12, TH13 e TH14);
  eseguine una sola alla volta.
- Se la scalabilità dello schermo di Windows viene modificata mentre il trainer è
  già in esecuzione, la finestra può apparire temporaneamente sfocata finché il
  trainer non viene riavviato. In questa versione Per-Monitor V2 non gestisce le
  modifiche di scalabilità su più monitor.
- Il testo arabo è completamente tradotto e visualizzato, ma il layout
  complessivo dell'interfaccia è ancora da sinistra a destra.
