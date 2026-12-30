# Touhou Trainer

Trainer desktop Windows untuk 13 game utama seri Touhou Project. Trainer ini
membaca dan mengubah memori game yang sedang berjalan secara langsung serta
menyediakan pengali kerusakan, kecepatan gerak, dan laju tembakan yang opsional
saat runtime. Trainer tidak mengubah berkas game dan tidak berisi data game.

![Interface screenshot](../images/screenshots/screenshot.id.png)

## Game yang didukung

| ID | Judul resmi bahasa Inggris |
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

## Fitur

- Membaca, mengatur, dan mengunci Kekuatan, Nyawa, Kartu Mantra (bom) saat ini
  serta, jika disediakan oleh game, Skor.
- Pengali kerusakan saat runtime (0.10–100.00×), pengali kecepatan gerak pemain
  (0.10–10.00×), dan pengali laju tembakan yang berlaku untuk tembakan utama
  maupun opsi (0.10–10.00×).
- Patch hanya diterapkan ke proses yang sedang berjalan dan dipulihkan saat
  pengali dinonaktifkan atau trainer ditutup.
- Validasi versi otomatis untuk executable game yang dipilih.
- 18 bahasa antarmuka serta daftar bahasa yang dapat digulir.
- Dukungan kesadaran DPI sistem dengan penskalaan font Tk otomatis.

## Bahasa antarmuka

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Lihat [indeks bahasa](README.md) untuk tautan ke setiap README yang dilokalisasi.

## Persyaratan

- Windows 10 atau 11, 64-bit.
- Python 3.10 atau lebih baru (disarankan Python 3.12) dengan `tkinter` dari
  pustaka standar.
- PyInstaller hanya diperlukan untuk membangun executable portabel. Skrip build
  akan memasangnya ke lingkungan virtual sementara jika belum tersedia.
- Executable versi game yang didukung dan cocok harus sudah berjalan.

## Menjalankan dari sumber

Jalankan dari akar proyek:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` menerima ID yang tercantum di atas. `--lang` menerima kode bahasa
antarmuka yang digunakan oleh berkas locale (misalnya `en`, `de`, `pt-BR`,
`zh-Hans`). Trainer juga dapat dijalankan dengan `START.bat`.

## Membangun rilis portabel

Jalankan dari akar proyek:

```powershell
python th20_trainer\build_release.py
```

Skrip memvalidasi semua berkas locale, membangun executable satu berkas dengan
PyInstaller, memperbarui SHA-256 dalam `release/使用说明.txt`, dan membuat
`release/TouhouTrainer-portable-win64.zip`. Berkas JSON yang dilokalisasi
tertanam di dalam executable. `release/使用说明.txt` harus ada; berkas tersebut
disertakan dalam pohon sumber ini, sedangkan exe dan zip yang dihasilkan sengaja
tidak di-commit.

## Tata letak proyek

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI, backend memori, dan patch runtime
│  ├─ i18n.py               # pemuatan bahasa, alias, dan fallback
│  ├─ build_release.py      # pembangun rilis
│  ├─ README.md             # panduan teknis lengkap (Tionghoa)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 katalog JSON
├─ release/使用说明.txt      # panduan pengguna akhir dan berkas placeholder/pembaruan hash
├─ docs/
│  ├─ AI_HANDOFF.md         # catatan lanjutan terperinci untuk agen AI
│  ├─ images/
│  └─ i18n/                 # berkas README yang dilokalisasi
├─ AGENTS.md                # aturan singkat entri agen AI
├─ README.md                # entri utama proyek
└─ .gitignore
```

## Dokumentasi

- [Panduan teknis lengkap (Tionghoa)](../../th20_trainer/README.md)
- [Catatan lanjutan AI](../AI_HANDOFF.md)
- [Indeks bahasa](README.md)
- [Entri utama proyek](../../README.md)

## Catatan dan keterbatasan

- Gunakan trainer hanya dengan game yang Anda miliki secara sah. Executable game,
  berkas data, dan aset tidak disertakan dalam repositori ini.
- Trainer hanya mengubah memori proses. Menutup trainer atau memulai ulang game
  akan memulihkan nilai dan byte kode asli.
- Beberapa entri berbagi mutex satu instance (TH12, TH13, dan TH14); jalankan
  hanya satu di antaranya pada satu waktu.
- Jika penskalaan tampilan Windows diubah saat trainer sudah berjalan, jendela
  mungkin tampak kurang tajam sementara hingga trainer dimulai ulang. Perubahan
  penskalaan multi-monitor tidak ditangani oleh Per-Monitor V2 dalam versi ini.
- Teks bahasa Arab diterjemahkan dan ditampilkan sepenuhnya, tetapi tata letak
  antarmuka secara keseluruhan masih kiri-ke-kanan.
