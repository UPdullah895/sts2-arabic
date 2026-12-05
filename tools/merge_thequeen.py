#!/usr/bin/env python3
"""Merge TheQueen chunks, unify two drifting terms, write the pack source."""
import json, glob, os, re, sys

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
B = f"{ROOT}/build/mods_src/thequeen"
C = f"{ROOT}/build/translate_chunks"
DST = f"{ROOT}/src/mods/thequeen/localization/ara"
os.makedirs(DST, exist_ok=True)

merged = {}
for p in sorted(glob.glob(f"{C}/thequeen__*__ar.json")):
    table = os.path.basename(p).split("__")[1] + ".json"
    merged.setdefault(table, {}).update(json.load(open(p, encoding="utf-8")))

def count(term):
    return sum(v.count(term) for d in merged.values() for v in d.values() if isinstance(v, str))

# اختَر الأكثر شيوعًا لكل مفهوم
pairs = [("قنديل", "مصباح", "قناديل", "مصابيح"),      # Soul Lamp
         ("الملتحم", "المزيج", "الملتحمون", "المزيجون")]  # Amalgam
repl = []
for a, b, ap, bp in pairs:
    na, nb = count(a), count(b)
    print(f"  {a}={na}  {b}={nb}")
    if na >= nb:
        repl += [(b, a), (bp, ap)]
    else:
        repl += [(a, b), (ap, bp)]

touched = 0
for d in merged.values():
    for k, v in d.items():
        if not isinstance(v, str):
            continue
        nv = v
        for old, new in repl:
            nv = nv.replace(old, new)
        if nv != v:
            d[k] = nv
            touched += 1
print(f"  unified strings: {touched}")

PH = re.compile(r"\{[^{}]*\}")
n = 0
bad = []
for table, data in merged.items():
    eng = json.load(open(f"{B}/eng/{table}", encoding="utf-8"))
    out = {k: data.get(k, v) for k, v in eng.items()}
    json.dump(out, open(f"{DST}/{table}", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, sort_keys=True)
    n += len(out)
    for k, v in eng.items():
        if len(PH.findall(v)) != len(PH.findall(out[k])) or v.count("\n") != out[k].count("\n"):
            bad.append((table, k))

missing = [t for t in sorted(os.path.basename(x) for x in glob.glob(f"{B}/eng/*.json")) if t not in merged]

man = {
    "id": "ArabicPack_TheQueen",
    "name": "تعريب The Queen",
    "author": "abdullah",
    "description": "تعريب عربي لمود الملكة: بطاقات، قوى، آثار، نوايا، قدماء.",
    "version": "0.0.0",
    "min_game_version": "0.114.0",
    "has_pck": True,
    "has_dll": False,
    "dependencies": [],
    "affects_gameplay": False,
}
json.dump(man, open(f"{ROOT}/src/mods/thequeen/mod.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)

print(f"tables={len(merged)} strings={n} diffs={len(bad)} missing={missing}")
for b in bad[:8]:
    print("  DIFF", b)
