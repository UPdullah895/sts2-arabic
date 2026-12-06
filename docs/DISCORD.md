# رسائل الديسكورد — للمودات بلا مستودع

## أين تُرسل

- سيرفر مودّي Slay the Spire (يستخدمه مجتمع StS2 نفسه): **https://discord.gg/SlayTheSpire**
  (الرابط مؤكَّد من نقاش Steam الرسمي للعبة).
- ابحث عن قناة المودات (`#modding` / `#mod-showcase` / `#sts2-mods`) أو افتح ثريدًا باسم المود.
- البديل إن لم يتفاعل صاحب المود: تعليق عام في صفحة الورشة (كل مود له صفحة).
- لا ترسل رسالة واحدة لكل المودات — رسالة واحدة لكل مطوّر، تذكر موداته كلها معًا.

## الرسالة الأساسية (إنجليزية — تُلصق كما هي مع تعديل السطرين المعلّمين)

```
Hi! I'm Abdullah (GitHub: UPdullah895). I translate Slay the Spire 2 mods into Arabic.

Quick context in case it's useful: the game already ships an Arabic locale on the
public-beta branch (`ara` in `_supportedLanguages`, plus RtlControlUtils, the Alyamama
font and ArabicPluralRule) — but it's a hidden language, it only shows in the language
menu while holding Ctrl or Alt. So a mod needs nothing but a `localization/ara/` folder
to appear in Arabic. No engine changes, no fonts, no layout work.

I've already translated <MOD NAME>: <N> strings. Keys mirror your `eng/` tables 1:1,
placeholders ({Damage}, {Cards:plural:...}), BBCode tags ([gold], [red], [blue]) and
line breaks are preserved (checked with an automated parity pass), and file encoding
matches your English files so the diff stays clean. Terminology follows the game's own
Arabic glossary, so it reads like the base game.

Would you accept it as an `ara/` folder in the repo? I can send it as a PR, or as a
patch/zip if you'd rather not take PRs — and I'll keep it in sync whenever you change
the English text.

If you'd rather keep translations out of the repo, that's completely fine: just confirm
you're OK with me publishing it as a standalone Arabic pack on the Workshop, clearly
labelled as an unofficial translation that doesn't touch your files.

Thanks for the mod!
— Abdullah
```

## نسخة قصيرة (تعليق ورشة أو رد سريع)

```
Hi! I translated <MOD NAME> into Arabic (<N> strings) — keys mirror `eng/`, tags and
placeholders intact. Note the game already has a hidden Arabic locale on public-beta
(Ctrl/Alt in the language menu), so it only needs a `localization/ara/` folder.
Want it as a PR, or should I ship it as a separate Arabic pack? Thanks!
```

## قائمة الإرسال المرتّبة

| المود | المطوّر | نصوص | صفحة الورشة |
|---|---|---:|---|
| Watcher | Boninall | 714 | https://steamcommunity.com/sharedfiles/filedetails/?id=3747526116 |
| Acts of Hallownest | VilktorK | 1,673 | https://steamcommunity.com/sharedfiles/filedetails/?id=3789587058 |
| Medieval Spire | 胖头 | 1,864 | https://steamcommunity.com/sharedfiles/filedetails/?id=3796794054 |
| Random Spire | 夏沫陌年 | 1,368 | https://steamcommunity.com/sharedfiles/filedetails/?id=3847110148 |
| Multiplayer Expanded | Elec | 1,073 | https://steamcommunity.com/sharedfiles/filedetails/?id=3766731110 |
| TheQueen | ComicChess | 1,013 | https://steamcommunity.com/sharedfiles/filedetails/?id=3747540049 |
| Guida's Card Expansion | Guida | 638 | https://steamcommunity.com/sharedfiles/filedetails/?id=3747620179 |
| Hornet | Ballistic Gel | 627 | https://steamcommunity.com/sharedfiles/filedetails/?id=3747589529 |
| PengoTarot | Pengo | 510 | https://steamcommunity.com/sharedfiles/filedetails/?id=3747679239 |
| The Fae Sorceress | Thracker | 497 | https://steamcommunity.com/sharedfiles/filedetails/?id=3747513395 |
| TheHeroExpansion | BlackHero20 | 439 | https://steamcommunity.com/sharedfiles/filedetails/?id=3749294247 |
| The Engineer | lovecMC | 416 | https://steamcommunity.com/sharedfiles/filedetails/?id=3804481673 |
| The Flaw | — | 416 | (المستودع موجود لكنه نسخة مبكّرة — يُؤجّل) |
| ARAM: Watcher Pack | Boninall | 142 | https://steamcommunity.com/sharedfiles/filedetails/?id=3790196886 |
| Endless Mode | Natsuki | 36 | https://steamcommunity.com/sharedfiles/filedetails/?id=3747729740 |
| Player Size | BittersweetGirlJay | 11 | https://steamcommunity.com/sharedfiles/filedetails/?id=3749245878 |
| Hold Your Turn | snoe1024 | 8 | https://steamcommunity.com/sharedfiles/filedetails/?id=3810229386 |

> Boninall له مودان (Watcher + ARAM Watcher Pack) — رسالة واحدة تجمعهما.
> Natsuki له ARAM: Mayhem ومستودعه موجود، فلا يحتاج ديسكورد (له طلب سحب).

## ترتيب الإرسال

1. **Watcher** — 714 نصًا، 181 ألف مشترك، ومطوّره نشط (Boninall).
2. **Medieval Spire + Acts of Hallownest + Random Spire** — أكبر ثلاث حزم بلا قناة أخرى.
3. **Multiplayer Expanded + TheQueen** — تعريب multiplayer يفيد اللاعبين العرب معًا.
4. الباقي بالترتيب.

## بعد الموافقة

- إن قبل الدمج: يُفتح فرع باسم `arabic-localization` في نسخة (fork) بنفس خطوات
  `docs/UPSTREAM.md`، ويُضاف المستودع إلى جدول الطلبات هناك.
- إن رفض أو لم يردّ خلال أسبوعين: تبقى الحزمة منشورة، ويُذكر في وصفها أنها غير رسمية
  وأنها لا تعدّل ملفات المود.
