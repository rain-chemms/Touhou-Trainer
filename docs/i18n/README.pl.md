# Touhou Trainer

Narzędzie trenerskie dla systemu Windows do 13 głównych gier z serii Touhou
Project. Odczytuje i modyfikuje pamięć działającej gry oraz oferuje opcjonalne
mnożniki obrażeń, prędkości ruchu i szybkostrzelności działające w czasie
działania. Nie modyfikuje plików gry i nie zawiera danych z gry.

![Interface screenshot](../images/screenshots/screenshot.pl.png)

## Obsługiwane gry

| ID | Oficjalny tytuł angielski |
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

## Funkcje

- Odczyt, ustawianie i blokowanie aktualnej Mocy, Żyć, Kart zaklęć (bomb) oraz –
  jeśli gra to udostępnia – Wyniku.
- Mnożnik obrażeń (0.10–100.00×), mnożnik prędkości ruchu gracza (0.10–10.00×)
  i mnożnik szybkostrzelności działający zarówno na strzał główny, jak i na opcje
  (0.10–10.00×).
- Patche są stosowane wyłącznie w działającym procesie i przywracane po wyłączeniu
  mnożnika lub zamknięciu trenera.
- Automatyczna weryfikacja wersji wybranego pliku wykonywalnego gry.
- 18 języków interfejsu i przewijana lista języków.
- Obsługa skalowania DPI systemu z automatycznym skalowaniem czcionek Tk.

## Języki interfejsu

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Zobacz [indeks języków](README.md), aby przejść do wszystkich zlokalizowanych
plików README.

## Wymagania

- Windows 10 lub 11, 64-bitowy.
- Python 3.10 lub nowszy (zalecany Python 3.12) ze standardową biblioteką `tkinter`.
- PyInstaller jest potrzebny wyłącznie do zbudowania przenośnego pliku
  wykonywalnego. Jeśli go brakuje, skrypt budujący instaluje go w tymczasowym
  środowisku wirtualnym.
- Zgodna wersja obsługiwanej gry musi być już uruchomiona.

## Uruchamianie ze źródeł

Uruchom z katalogu głównego projektu:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` przyjmuje identyfikatory wymienione powyżej. `--lang` przyjmuje kody
języków interfejsu używane w plikach lokalizacji (na przykład `en`, `de`, `pt-BR`,
`zh-Hans`). Trenera można również uruchomić za pomocą `START.bat`.

## Budowanie wersji przenośnej

Uruchom z katalogu głównego projektu:

```powershell
python th20_trainer\build_release.py
```

Skrypt sprawdza wszystkie pliki lokalizacji, buduje jednoplikowy plik wykonywalny
za pomocą PyInstallera, aktualizuje skrót SHA-256 w `release/使用说明.txt` i tworzy
`release/TouhouTrainer-portable-win64.zip`. Zlokalizowane pliki JSON są osadzane
w pliku wykonywalnym. Plik `release/使用说明.txt` musi istnieć; znajduje się w tym
drzewie źródeł, natomiast wygenerowane pliki exe i zip celowo nie są dodawane do
repozytorium.

## Układ projektu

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

## Dokumentacja

- [Pełny podręcznik techniczny (po chińsku)](../../th20_trainer/README.md)
- [Notatki dla agentów AI dotyczące kontynuacji pracy](../AI_HANDOFF.md)
- [Indeks języków](README.md)
- [Główna strona projektu](../../README.md)

## Uwagi i ograniczenia

- Używaj trenera wyłącznie z grami, które legalnie posiadasz. Pliki wykonywalne gier,
  pliki danych i zasoby nie są częścią tego repozytorium.
- Trener zmienia wyłącznie pamięć procesu. Zamknięcie trenera lub ponowne uruchomienie
  gry przywraca pierwotne wartości i bajty kodu.
- Niektóre wpisy współdzielą muteks pojedynczej instancji (TH12, TH13 i TH14);
  uruchamiaj tylko jeden z nich naraz.
- Jeśli skalowanie ekranu Windows zostanie zmienione, gdy trener jest już uruchomiony,
  okno może tymczasowo wyglądać niewyraźnie do ponownego uruchomienia trenera.
  Zmiany skalowania na wielu monitorach nie są obsługiwane w tej wersji przez
  Per-Monitor V2.
- Tekst arabski jest w pełni przetłumaczony i wyświetlany, ale układ całego
  interfejsu pozostaje od lewej do prawej.
