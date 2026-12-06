#!/usr/bin/env python3
"""Fix the official Arabic inconsistency: Vulnerable is rendered 'هشاشة' in cards but 'وهن' in its tooltip."""
import json, glob, os, re

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
BR = f"{ROOT}/build/branches/public-beta"
STYLE = f"{ROOT}/src/style/localization/ara/cards.json"

eng = json.load(open(f"{BR}/eng/cards.json", encoding="utf-8"))
official = json.load(open(f"{BR}/ara/cards.json", encoding="utf-8"))
ours = {}
for p in glob.glob(f"{ROOT}/src/base-game/localization/ara/cards.json"):
    ours.update(json.load(open(p, encoding="utf-8")))

style = {}
if os.path.exists(STYLE):
    style = json.load(open(STYLE, encoding="utf-8"))

REPL = [("بالهشاشة", "بالوهن"), ("الهشاشة", "الوهن"),
        ("هشاشةً", "وهنًا"), ("هشاشة", "وهن")]

fixed = []
for key, en in eng.items():
    if not isinstance(en, str) or "Vulnerable" not in en:
        continue
    ar = ours.get(key) or official.get(key)
    if not isinstance(ar, str) or "هشاشة" not in ar:
        continue
    new = ar
    for a, b in REPL:
        new = new.replace(a, b)
    if new != ar:
        style[key] = new
        fixed.append(key)

json.dump(style, open(STYLE, "w", encoding="utf-8"),
          ensure_ascii=False, indent=2, sort_keys=True)
print(f"style-pack overrides now: {len(style)} | newly fixed: {len(fixed)}")
for k in fixed[:6]:
    print("  ", k, "→", style[k].split("\n")[0][:70])
