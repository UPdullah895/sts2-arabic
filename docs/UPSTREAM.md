# طلبات الدمج upstream

## ✅ دُمج

| المود | المستودع | النصوص | الطلب |
|---|---|---:|---|
| BaseLib | Alchyr/BaseLib-StS2 | 109 | **#447 MERGED** (2026-12-05) |
| Minty Spire 2 | erasels/Minty-Spire-2 | 25 | **#67 MERGED** (2026-12-05) |

> مفاتيح هذين المودين باقية في حزمنا مؤقتًا. تُحذف من `src/mods/<slug>/` **بعد**
> صدور نسخة ورشة تحتوي `ara/`، حتى لا تنكسر العربية لمن ما زال على نسخة قديمة.

## 🟡 فروع جاهزة — تحتاج ضغطة واحدة

التوكن الحالي لا يملك صلاحية إنشاء طلب على مستودعات الآخرين
(`Resource not accessible by integration`)، فالفرع مدفوع إلى fork ومعه نص الطلب.
الخطوة: افتح الرابط ← اضغط **Create pull request** ← الصق نص `pr-<slug>.md`.

| المود | المستودع | الفرع | النصوص | رابط المقارنة | نص الطلب |
|---|---|---|---:|---|---|
| Downfall | lamali292/Downfall | `arabic-localization` | 3,527 | https://github.com/lamali292/Downfall/compare/main...UPdullah895:arabic-localization?expand=1 | `pr-work/pr-downfall.md` |
| ARAM: Mayhem | s1f102500012/HextechRunes | `arabic-localization` | 2,055 | https://github.com/s1f102500012/HextechRunes/compare/main...UPdullah895:arabic-localization?expand=1 | `pr-work/pr-hextechrunes.md` |
| Into the Spireverse | Shadowfall-Team/IntoTheSpireverse | `arabic-localization` | 1,477 | https://github.com/Shadowfall-Team/IntoTheSpireverse/compare/main...UPdullah895:arabic-localization?expand=1 | `pr-work/pr-spireverse.md` |
| LittleWizard | wsl114514/LittleWizard | `arabic-localization` | 635 | https://github.com/wsl114514/LittleWizard/compare/master...UPdullah895:arabic-localization?expand=1 | `pr-work/pr-littlewizard.md` |
| Ancients Awakened | BubbleTanks/AncientsAwakened | `arabic-localization` | 451 | https://github.com/BubbleTanks/AncientsAwakened/compare/master...UPdullah895:arabic-localization?expand=1 | `pr-work/pr-ancients.md` |

**المجموع المعروض upstream: 8,145 نصًا.** الفروع الخمسة مدفوعة ومتحقَّق منها عبر `git ls-remote`.

### حالة الطلبات (٦ ديسمبر)

كل الطلبات الخمسة مفتوحة في المستودعات (`mergeable=true`، بلا تعليقات من المشرفين):

| المود | الطلب |
|---|---|
| Downfall | lamali292/Downfall#85 |
| LittleWizard | wsl114514/LittleWizard#477 |
| Into the Spireverse | Shadowfall-Team/IntoTheSpireverse#313 |
| Ancients Awakened | BubbleTanks/AncientsAwakened#19 |
| ARAM: Mayhem | s1f102500012/HextechRunes#66 |

**Downfall وLittleWizard**: المستودعان يطلبان موافقة مشرف قبل استقبال طلبات الخارج،
فأُضيف تعليق تواصل مباشر على كل طلب (ليس طلبًا جديدًا):
- https://github.com/lamali292/Downfall/pull/85#issuecomment-7458000342
- https://github.com/wsl114514/LittleWizard/pull/477#issuecomment-7457998734

النصّان محفوظان في `pr-work/comment-downfall.md` و`pr-work/comment-littlewizard.md`،
والقالب العام لأي مستودع يمنع الطلبات في `docs/MAINTAINER.md`.

> ملاحظة تقنية: التوكن يستطيع **التعليق** على الـissues والطلبات، لكنه لا يستطيع
> **إنشاء** طلب سحب على مستودعات الآخرين. لا تُكرَّر المتابعة أكثر من مرة كل أسبوعين.


ملاحظات لكل مستودع:

- **Downfall**: الترجمة موزّعة على **تسعة** مجلدات شخصيات (`mod/<Character>/localization/ara/`)،
  لا مجلد واحد. تغطية 3527/3527 = ١٠٠٪.
- **HextechRunes**: المستودع فيه حزمة إضافية `HextechRunesSponsorPack/assets/localization`
  و«ARAM Extra» (192 نصًا) جاهزة لها أيضًا لكن لم تُدفع — تُضاف بنفس الفرع عند الحاجة.
- **IntoTheSpireverse**: المستودع أحدث من نسخة الورشة؛ أُضيفت 27 مفتاحًا جديدًا (شخصيات
  بديلة، جرم الإنتروبيا، شاشة الإعدادات) ووُحّد «صحة الحجر».
- **LittleWizard / Ancients**: بعض القيم غير قابلة للترجمة (مسارات `event:/sfx/…`، «...»، أرقام الزيارات)
  نُقلت كما هي.
- **The Flaw** (ThatSoloTaco/sts2-flaw-character): المستودع نسخة مبكّرة فيها 117 سطر حوار فقط
  بمفاتيح لا تطابق المنشور (416) — **لا يُرسل الآن**.

## ما يقوله الطلب للمطور

1. اللعبة فيها `ara` رسمية في `public-beta`: موجودة في `_supportedLanguages`، معها
   `RtlControlUtils` وخط Alyamama و`ArabicPluralRule`، لكنها **مخفية** (تظهر بضغط Ctrl/Alt).
2. لذلك لا يحتاج المود أي تعديل كود: مجلد `localization/ara/` يكفي.
3. الملفات مطابقة لـ`eng` مفتاحًا بمفتاح، والـplaceholders والوسوم محفوظة (فحص آلي).
4. الترميز وBOM مطابقان لملفات `eng` حتى يبقى الفرق نظيفًا في المراجعة.

## بعد الدمج

تُحذف مفاتيح المود من `src/mods/<slug>/` ومن الحزمة المجمعة، ويبقى التعريب داخل المود
نفسه — النسخة الرسمية أولى. ويُسجَّل ذلك في `docs/MODS.md`.
