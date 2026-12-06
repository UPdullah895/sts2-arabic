#!/usr/bin/env python3
"""Build a comparison mod: every card description shows the Arabic line plus the English original."""
import json, glob, os

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
OUT = f"{ROOT}/src/mods/card-compare/localization/ara"
os.makedirs(OUT, exist_ok=True)

# 1. English source: base game + every extracted mod
eng = {}
eng.update(json.load(open(f"{ROOT}/build/branches/public-beta/eng/cards.json", encoding="utf-8")))
for p in glob.glob(f"{ROOT}/build/mods_src/*/eng/cards.json"):
    eng.update(json.load(open(p, encoding="utf-8")))

# 2. Arabic source: our packs (base gaps + all mod packs)
ara = {}
ara.update(json.load(open(f"{ROOT}/build/branches/public-beta/ara/cards.json", encoding="utf-8")))
for p in glob.glob(f"{ROOT}/src/*/localization/ara/cards.json") + \
         [x for x in glob.glob(f"{ROOT}/src/mods/*/localization/ara/cards.json")
          if "card-compare" not in x]:
    ara.update(json.load(open(p, encoding="utf-8")))

GREY = "[color=#8FA3B8]"
bilingual = {}
skipped = 0
for key, en in eng.items():
    if not key.endswith(".description") or not isinstance(en, str) or not en.strip():
        continue
    ar = ara.get(key)
    if not isinstance(ar, str) or not ar.strip():
        skipped += 1
        continue
    bilingual[key] = f"{ar}\n{GREY}EN: {en}[/color]"

json.dump(bilingual, open(f"{OUT}/cards.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2, sort_keys=True)

man = {
    "id": "ArabicCardCompare",
    "name": "Arabic ↔ English card compare",
    "author": "abdullah",
    "description": "يعرض نص كل بطاقة بالعربية ثم الإنجليزية تحته للمقارنة. عطّله عند اللعب العادي.",
    "version": "0.0.0",
    "min_game_version": "0.114.0",
    "has_pck": True,
    "has_dll": False,
    "dependencies": [],
    "affects_gameplay": False,
}
json.dump(man, open(f"{ROOT}/src/mods/card-compare/mod.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)

print(f"bilingual descriptions: {len(bilingual)} | skipped (no Arabic): {skipped}")
