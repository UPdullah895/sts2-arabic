# رسالة التواصل مع المشرف — عندما يرفض GitHub الاستقبال

تُستخدم حين يتعذّر إنشاء طلب السحب: مستودع مقفل، أو الطلبات محصورة بالمتعاونين،
أو رفض آلي. القاعدة: **لا نلحّ**. رسالة واحدة، واضحة، تعطي المشرف كل ما يحتاجه للقرار
دون أن يفتح شيئًا.

## أين تُنشر

1. **Issue** في المستودع، بعنوان: `Arabic (ara) localization — PR blocked, need a maintainer`
2. إن كانت الـIssues مقفلة: **Discussions** إن وُجدت.
3. وإلا: تعليق عام في صفحة الورشة + رسالة في سيرفر مودّي Slay the Spire.

## نص الـIssue (إنجليزي)

```
Title: Arabic (ara) localization — pull request blocked, need a maintainer

Hi, and thanks for the mod.

I translate Slay the Spire 2 mods into Arabic. Context that makes this cheap for you:
the game already ships an Arabic locale on the public-beta branch — `ara` is in
`_supportedLanguages`, with RtlControlUtils, the Alyamama font and ArabicPluralRule.
It's a hidden language (it only appears in the language menu while holding Ctrl or Alt),
so a mod needs nothing but a `localization/ara/` folder: no engine changes, no fonts.

I have the full translation ready for <MOD NAME>: <N> strings, keys mirroring your `eng/`
tables 1:1, with placeholders ({Damage}, {Cards:plural:...}), BBCode tags ([gold], [red])
and line breaks preserved — checked with an automated parity pass — and encoding matching
your English files so the diff stays clean.

I tried to open a pull request but GitHub wouldn't let me submit it (the repository
appears to require a maintainer's approval first). I'm not trying to push anything into
your repo by force — your call entirely.

Three options, whichever suits you:

1. You unblock PR creation (or add me as a contributor for this branch) and I open the PR
   — I can keep it in sync with future English changes.
2. I send the `ara/` folder as a zip or a patch in this issue, and you commit it whenever
   you like.
3. You'd rather keep translations out of the repo — then just confirm you're fine with me
   publishing it as a standalone Arabic pack on the Workshop, clearly labelled as an
   unofficial translation that does not modify your files.

Either way the pack ships with credit to you as the author of the mod, and I'll never
re-distribute your English text.

Thanks!
— Abdullah (GitHub: UPdullah895)
```

## نسخة قصيرة (رسالة خاصة / تعليق)

```
Hi! I've translated <MOD NAME> into Arabic (<N> strings, keys mirroring `eng/`, tags and
placeholders intact). GitHub wouldn't let me open a PR — it says I need a maintainer's
approval first. How would you prefer to receive it: PR access, a zip/patch, or should I
ship it as a separate Arabic pack? Context: the game already has a hidden Arabic locale on
public-beta (hold Ctrl/Alt in the language menu), so it only needs a `localization/ara/`
folder. Thanks!
```

## قواعد الالتزام

- **مرة واحدة فقط.** لا تكرار ولا إلحاح؛ إن لم يردّ خلال أسبوعين تبقى الحزمة منشورة.
- لا تُرفق ملفات ضخمة في أول رسالة؛ اذكر الرقم وضع رابط المقارنة إن وُجد.
- لا تطلب صلاحية على المستودع؛ اطرح خيار «zip/patch» بديلًا.
- إن رفض المطوّر الترجمة: تُحترم الرغبة، وتُسحب الحزمة إن طلب ذلك.
