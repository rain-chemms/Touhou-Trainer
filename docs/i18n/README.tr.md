# Touhou Trainer

13 ana Touhou Project oyunu için bir Windows masaüstü eğitmeni. Canlı oyun belleğini okur ve düzenler; isteğe bağlı olarak çalışma zamanında hasar, hareket hızı ve atış/ateş hızı çarpanları sağlar. Oyun dosyalarını değiştirmez ve herhangi bir oyun verisi içermez.

![Interface screenshot](../images/screenshots/screenshot.tr.png)

## Desteklenen oyunlar

| Kimlik | Resmî İngilizce başlık |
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

## Özellikler

- Mevcut Güç, Can, Büyü Kartları (bombalar) ve oyunun sunduğu yerlerde Puan değerlerini okur, ayarlar ve kilitler.
- Çalışma zamanında hasar çarpanı (0.10–100.00×), oyuncu hareket hızı çarpanı (0.10–10.00×) ve hem ana atışa hem de seçeneklere uygulanan bir atış/ateş hızı çarpanı (0.10–10.00×).
- Yamalar yalnızca çalışan sürece uygulanır; çarpan devre dışı bırakıldığında veya eğitmen kapandığında geri alınır.
- Seçilen oyun çalıştırılabilir dosyasının otomatik sürüm doğrulaması.
- 18 arayüz dili ve kaydırılabilir bir dil listesi.
- Sistem DPI farkındalığı ve otomatik Tk yazı tipi ölçekleme.

## Arayüz dilleri

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Tüm yerelleştirilmiş README dosyalarına bağlantılar için [dil dizinine](README.md) bakın.

## Gereksinimler

- Windows 10 veya 11, 64 bit.
- Python 3.10 veya üzeri (Python 3.12 önerilir) ve standart kütüphaneden `tkinter`.
- PyInstaller yalnızca taşınabilir çalıştırılabilir dosyayı oluşturmak için gerekir. Derleme betiği, yoksa onu geçici bir sanal ortama kurar.
- Desteklenen oyun sürümüne ait uygun bir çalıştırılabilir dosya zaten çalışıyor olmalıdır.

## Kaynaktan çalıştırma

Proje kökünden çalıştırın:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` yukarıda listelenen kimlikleri kabul eder. `--lang` ise yerelleştirme dosyalarında kullanılan arayüz dili kodlarını kabul eder (örneğin `en`, `de`, `pt-BR`, `zh-Hans`).
Eğitmen `START.bat` ile de başlatılabilir.

## Taşınabilir sürümü derleme

Proje kökünden çalıştırın:

```powershell
python th20_trainer\build_release.py
```

Betik tüm yerelleştirme dosyalarını doğrular, PyInstaller ile tek dosyalık çalıştırılabilir dosyayı oluşturur, `release/使用说明.txt` içindeki SHA-256 değerini günceller ve `release/TouhouTrainer-portable-win64.zip` dosyasını oluşturur. Yerelleştirilmiş JSON dosyaları çalıştırılabilir dosyaya gömülür. `release/使用说明.txt` mevcut olmalıdır; bu kaynak ağacında bulunur, oluşturulan exe ve zip ise bilerek depoya eklenmemiştir.

## Proje düzeni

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

## Belgeler

- [Tam teknik kılavuz (Çince)](../../th20_trainer/README.md)
- [Yapay zekâ devam notları](../AI_HANDOFF.md)
- [Dil dizini](README.md)
- [Ana proje girişi](../../README.md)

## Notlar ve sınırlamalar

- Eğitmeni yalnızca yasal olarak sahip olduğunuz oyunlarla kullanın. Oyun çalıştırılabilir dosyaları, veri dosyaları ve varlıklar bu depoda yer almaz.
- Eğitmen yalnızca süreç belleğini değiştirir. Eğitmeni kapatmak veya oyunu yeniden başlatmak özgün değerleri ve kod baytlarını geri yükler.
- Bazı girdiler tek örneklik bir mutex'i paylaşır (TH12, TH13 ve TH14); aynı anda yalnızca birini çalıştırın.
- Eğitmen çalışırken Windows ekran ölçeklemesi değiştirilirse, eğitmen yeniden başlatılana kadar pencere geçici olarak bulanık görünebilir. Bu sürümde çoklu monitör ölçekleme değişiklikleri Per-Monitor V2 tarafından işlenmez.
- Arapça metin tamamen çevrilir ve görüntülenir, ancak genel arayüz düzeni hâlâ soldan sağadır.
