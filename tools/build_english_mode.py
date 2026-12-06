#!/usr/bin/env python3
"""Build a 'comparison mode' pack: cards show the English source text while it is enabled."""
import json, glob, os

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
OUT = f"{ROOT}/src/mods/card-english/localization/ara"
os.makedirs(OUT, exist_ok=True)

eng = {}
eng.update(json.load(open(f"{ROOT}/build/branches/public-beta/eng/cards.json", encoding="utf-8")))
for p in glob.glob(f"{ROOT}/build/mods_src/*/eng/cards.json"):
    eng.update(json.load(open(p, encoding="utf-8")))

# only card text: keep keys that have an Arabic translation somewhere (base or mods)
have = set()
for p in glob.glob(f"{ROOT}/src/*/localization/ara/cards.json") + \
         [x for x in glob.glob(f"{ROOT}/src/mods/*/localization/ara/cards.json")
          if "card-compare" not in x and "card-english" not in x]:
    have |= set(json.load(open(p, encoding="utf-8")))
have |= set(json.load(open(f"{ROOT}/build/branches/public-beta/ara/cards.json", encoding="utf-8")))

out = {k: v for k, v in eng.items() if k in have and isinstance(v, str) and v.strip()}
json.dump(out, open(f"{OUT}/cards.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2, sort_keys=True)

man = {
    "id": "ArabicCardEnglishMode",
    "name": "Arabic cards — English comparison mode",
    "author": "abdullah",
    "description": "وضع المقارنة: يعرض نصوص البطاقات بالإنجليزية الأصلية بدل العربية. عطّله للعودة للعربية.",
    "version": "0.0.0",
    "min_game_version": "0.114.0",
    "has_pck": True,
    "has_dll": False,
    "dependencies": [],
    "affects_gameplay": False,
}
json.dump(man, open(f"{ROOT}/src/mods/card-english/mod.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("english-mode strings:", len(out))
