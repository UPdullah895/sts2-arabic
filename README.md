# تعريب Slay the Spire 2 — حزم مودات وهيكل تحديث

مستودع لبناء تعريبات **متوافقة مع التعريب العربي الرسمي داخل اللعبة**، ولتعريب
المودات التي تُضاف بعد ذلك، مع أدوات تكشف كل تحديث للعبة أو للمود قبل أن يكسر النصوص.

> اللعبة تحتوي لغة عربية رسمية مخفية (`ara`) مكتملة ٨٨٪. هذا المستودع لا يستبدلها،
> بل يكمل نواقصها ويعرّب المودات فوقها — مفتاحًا بمفتاح.

## الحالة

| المقياس | القيمة |
|---|---|
| الفرع | `public-beta` (اللعبة المثبّتة) |
| التغطية | **7737 / 7737 = 100%** |
| المستثنى عمدًا | 31 مفتاحًا (نصوص فارغة أو `TODO`/`PLACEHOLDER` من المطور) |
| حزمتنا | 999 نصًا في 29 جدولًا فوق الجدول الرسمي |
| البوابة | `build.py --require-complete` يمرّ |

**الإصدار = إصدار اللعبة المدعوم** (مثال: `0.114.0`). رقم المود يتبع رقم بناء اللعبة
الذي بُني عليه، فيعرف كل لاعب أي نسخة يدعمها المود، ونعرف نحن آخر إصدار نشرناه.

الإصدار الحالي: `dist/ArabicBaseGame-0.114.0.zip`.

## التفعيل داخل اللعبة

1. الإعدادات ← تبويب الواجهة/اللغة.
2. افتح قائمة اللغة **مع استمرار الضغط على Ctrl أو Alt**.
3. ستظهر «العربية» — اخترها (تُطبّق بعد إعادة تشغيل القائمة الرئيسية).

## الروابط

- **GitHub**: https://github.com/UPdullah895/sts2-arabic
- **Steam Workshop**: https://steamcommunity.com/sharedfiles/filedetails/?id=3851128345
  (حاليًا **خاص/مخفي** حتى المراجعة، يُفتح بعد التأكد)

رقم عنصر الورشة محفوظ في `workshop/ArabicBaseGame/mod_id.txt`، وسكربت الرفع:

```bash
cd workshop/uploader && ./ModUploader upload -w ../ArabicBaseGame
```

## التركيب

```
<مجلد اللعبة>/mods/
  ArabicBaseGame/
    ArabicBaseGame.json
    ArabicBaseGame.pck
```

أو ثبّت من الأرشيف: `dist/ArabicBaseGame-0.1.0.zip` يحتوي مجلد `mods/` جاهزًا للدمج.

## لماذا `.pck` وليس ملفات JSON؟

لأن اللعبة تقرأ تعريب المودات من داخل حزمة Godot فقط:

```
res://<mod_id>/localization/<language>/<file>.json
```

مجلد عادي بجانب الـ DLL لن يُقرأ. `tools/sts2pck.py` يبني الحزمة بدون الحاجة لمحرر Godot.

## الأدوات

```bash
python3 tools/extract_vanilla.py      # استخراج جداول اللعبة إلى build/vanilla
python3 tools/status.py               # نسبة التغطية والفجوات
python3 tools/status.py --snapshot    # تثبيت بصمة نصوص الإنجليزية
python3 tools/status.py --drift       # ماذا تغيّر في اللعبة بعد التحديث؟
python3 tools/verify.py               # هل ما زالت ترجمتنا تطابق الإنجليزية التي كُتبت منها؟
python3 tools/verify.py --record      # تثبيت مرجع جديد بعد اعتماد التعديلات
python3 tools/apply_terms.py --check  # هل كل مفاتيح المصطلحات ما زالت موجودة؟
python3 tests/test_verify.py          # إثبات أن كاشف التحديثات يعمل
python3 tools/validate.py src/base-game --lang ara
python3 tools/similarity.py src/base-game --ref official --ignore-terms
python3 tools/build.py                # إنتاج build/mods و dist/
python3 tools/build.py --install      # نسخ إلى مجلد اللعبة (أغلق اللعبة أولًا)
```

`validate.py` يرفض: مفتاحًا غير موجود، متغيرًا ناقصًا أو زائدًا، وسمًا بنيويًا مفقودًا،
عدد صيغ جمع غير مدعوم. ويحذّر من: وسم لوني مفقود، سطر جديد مفقود، نص ما زال إنجليزيًا.

`verify.py` يمنع الفشل الصامت: يحفظ الإنجليزية التي تُرجم منها كل نص، ويكشف بعد كل تحديث:
`NUMBERS` (رقم تغيّر فصار تعريبنا يكذب)، `CHANGED` (إعادة صياغة)، `ORPHAN` (مفتاح أُزيل)،
`MISSING` (مفتاح عندنا لا وجود له). و`build.py` يرفض البناء عند وجود `NUMBERS` أو `ORPHAN`.

## إضافة تعريب مود جديد

```bash
cp -r templates/mod-pack src/<ModId>
# عدّل src/<ModId>/mod.json  (id = ArabicPack_<ModId>، dependencies تشير للمود الأصلي)
# ترجم src/<ModId>/localization/ara/*.json
python3 tools/validate.py src/<ModId> --lang ara
python3 tools/build.py <ModId>
```

أسماء الجداول يجب أن تبقى كما هي (`cards.json`, `relics.json`, `powers.json`…) لأن
اللعبة تدمج باسم الملف.

## المصطلحات

`glossary/glossary.json` مرجع موحّد: ٥٢ مصطلحًا مأخوذة حرفيًا من التعريب الرسمي،
و٥ مصطلحات مقترحة تنتظر المراجعة. أي تعريب جديد يلتزم بها.

قواعد الصياغة كاملة في `docs/STYLE.md`: السجل اللغوي، الأخطاء الحرفية، اختيار المصطلح،
وسياسة التشابه (المتوسط المستهدف أقل من 70% بعد استثناء المصطلحات — لأن متوسط
مترجمين بشريين مستقلين هو 68.5%).

## المساهمة

- لا تُرسل جداول اللعبة الرسمية كاملة، ولا نصوص تعريب هشام — كلاهما ليس ملكنا.
- المساهمة المقبولة: ترجمة الفجوات، تصحيح مصطلح، أو حزمة تعريب مود.
- كل PR يجب أن يمرّ من `validate.py` وأن يذكر إصدار اللعبة المستهدف.

## الترخيص

الأدوات والترجمات الجديدة في هذا المستودع: MIT.
نصوص اللعبة الأصلية ملك MegaCrit Games، ولا تُعاد توزيعها هنا.
