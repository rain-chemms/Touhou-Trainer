# Touhou Trainer

أداة سطح مكتب لنظام Windows مخصصة لـ 13 لعبة رئيسية من سلسلة Touhou Project. تقرأ ذاكرة اللعبة الحية وتعدّلها، وتوفّر مضاعِفات اختيارية للضرر وسرعة الحركة ومعدل الطلقات/الإطلاق أثناء التشغيل. لا تعدّل ملفات اللعبة ولا تحتوي على أي بيانات من اللعبة.

![Interface screenshot](../images/screenshots/screenshot.ar.png)

## الألعاب المدعومة

| المعرّف | الاسم الإنجليزي الرسمي |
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

## المزايا

- قراءة القوة والأرواح وبطاقات التعويذة (القنابل) الحالية وتعيينها وقفلها، وكذلك النتيجة حيث تكشفها اللعبة.
- مضاعِف الضرر أثناء التشغيل (0.10–100.00×)، ومضاعِف سرعة حركة اللاعب (0.10–10.00×)، ومضاعِف معدل الطلقات/الإطلاق الذي يسري على الطلقة الرئيسية والخيارات معًا (0.10–10.00×).
- تُطبَّق الرقع على العملية الجارية فقط، وتُستعاد عند تعطيل المضاعِف أو إغلاق الأداة.
- التحقق التلقائي من إصدار الملف التنفيذي للعبة المحددة.
- 18 لغة للواجهة وقائمة لغات قابلة للتمرير.
- دعم وعي DPI الخاص بالنظام مع تحجيم تلقائي لخط Tk.

## لغات الواجهة

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

راجع [فهرس اللغات](README.md) للاطلاع على روابط جميع ملفات README المترجمة.

## المتطلبات

- Windows 10 أو 11، بنية 64 بت.
- Python 3.10 أو أحدث (يُوصى بـ Python 3.12) مع `tkinter` من المكتبة القياسية.
- لا تُحتاج إلى PyInstaller إلا لبناء الملف التنفيذي المحمول. ويثبّته سكربت البناء في بيئة افتراضية مؤقتة إذا كان مفقودًا.
- يجب أن يكون ملف تنفيذي مطابق لإصدار اللعبة المدعوم قيد التشغيل مسبقًا.

## التشغيل من الشيفرة المصدرية

شغّل من جذر المشروع:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

يقبل `--game` المعرّفات المذكورة أعلاه. ويقبل `--lang` رموز لغات الواجهة المستخدمة في ملفات الترجمة (مثل `en` و`de` و`pt-BR` و`zh-Hans`).
ويمكن أيضًا تشغيل الأداة عبر `START.bat`.

## بناء الإصدار المحمول

شغّل من جذر المشروع:

```powershell
python th20_trainer\build_release.py
```

يتحقق السكربت من جميع ملفات الترجمة، ويبني ملفًا تنفيذيًا أحادي الملف باستخدام PyInstaller، ويحدّث قيمة SHA-256 في `release/使用说明.txt`، وينشئ `release/TouhouTrainer-portable-win64.zip`. وتُضمَّن ملفات JSON المترجمة داخل الملف التنفيذي. يجب أن يوجد `release/使用说明.txt`؛ فهو موجود في هذه الشجرة المصدرية، أما الملف التنفيذي والملف المضغوط المُنشآن فلم يُلتزما في المستودع عمدًا.

## بنية المشروع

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

## التوثيق

- [الدليل التقني الكامل (بالصينية)](../../th20_trainer/README.md)
- [ملاحظات متابعة الذكاء الاصطناعي](../AI_HANDOFF.md)
- [فهرس اللغات](README.md)
- [مدخل المشروع الرئيسي](../../README.md)

## ملاحظات وقيود

- استخدم الأداة فقط مع الألعاب التي تملكها بشكل قانوني. لا تتضمن هذه المستودع ملفات اللعبة التنفيذية وملفات البيانات والأصول.
- تغيّر الأداة ذاكرة العملية فقط. إغلاق الأداة أو إعادة تشغيل اللعبة يعيد القيم الأصلية وبايتات الشيفرة.
- بعض الإدخالات تشترك في mutex أحادي النسخ (TH12 وTH13 وTH14)؛ شغّل واحدة منها فقط في كل مرة.
- إذا تغيّر تحجيم شاشة Windows بينما الأداة قيد التشغيل، فقد تبدو النافذة ضبابية مؤقتًا حتى يُعاد تشغيل الأداة. لا يعالج هذا الإصدار تغييرات تحجيم الشاشات المتعددة عبر Per-Monitor V2.
- النص العربي مترجم ومعروض بالكامل، لكن تخطيط الواجهة العام لا يزال من اليسار إلى اليمين.
