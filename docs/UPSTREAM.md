# طلبات السحب إلى مستودعات المودات

الفرع جاهز في نسخة (fork) باسم `UPdullah895`، باسم `arabic-localization`، والملفات
مطابقة لبنية المستودع (نفس المفاتيح، نفس الترميز، نفس الوسوم).

| المود | المستودع | النصوص | رابط إنشاء الطلب |
|---|---|---:|---|
| BaseLib | Alchyr/BaseLib-StS2 | 109 | https://github.com/UPdullah895/BaseLib-StS2/pull/new/arabic-localization |
| Minty Spire 2 | erasels/Minty-Spire-2 | 25 | https://github.com/UPdullah895/Minty-Spire-2/pull/new/arabic-localization |
| Import Vanilla Saves | Ind-E/ImportVanillaSaves | 10 | https://github.com/UPdullah895/ImportVanillaSaves/pull/new/arabic-localization |

> التوكن المستخدم لا يملك صلاحية إنشاء طلب سحب على مستودعات الآخرين
> (`Resource not accessible by integration`)، لذلك يُفتح الطلب بضغطة واحدة من الروابط أعلاه.
> نص الطلب محفوظ في `~/Documents/Projects/pr-work/pr-{baselib,minty,importvanilla}.md`.

## ما يقوله الطلب للمطور

1. اللعبة **بالفعل** فيها لغة `ara` رسمية في فرع public-beta: موجودة في `_supportedLanguages`،
   ومعها `RtlControlUtils` وخط Alyamama و`ArabicPluralRule`، لكنها **مخفية** (تظهر بضغط Ctrl/Alt).
2. لذلك لا يحتاج المود أي تعديل كود: مجرد مجلد `localization/ara/` يكفي ليظهر عربيًا
   لمن اختار العربية.
3. الملفات مطابقة لـ`eng` مفتاحًا بمفتاح، والـplaceholders والوسوم محفوظة.
4. ملاحظة لـBaseLib: مصفوفة `LanguagePreference` في `DefaultLoc.cs` لا تضم `ara`؛
   لا تؤثر في هذا الطلب لكن إضافتها تُكمل القائمة.

## بعد الدمج

تُحذف مفاتيح المود من `src/mods/<slug>/` ومن الحزمة المجمعة، ويبقى التعريب داخل المود
نفسه — النسخة الرسمية أولى.
