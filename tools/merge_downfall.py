#!/usr/bin/env python3
"""Merge Downfall translation chunks into the mod pack source."""
import json, glob, os, re, sys

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
B = f"{ROOT}/build/mods_src/downfall"
C = f"{ROOT}/build/translate_chunks"
DST = f"{ROOT}/src/mods/downfall/localization/ara"
os.makedirs(DST, exist_ok=True)

merged = {}
for p in sorted(glob.glob(f"{C}/downfall__*__ar.json")):
    table = os.path.basename(p).split("__")[1] + ".json"
    merged.setdefault(table, {}).update(json.load(open(p, encoding="utf-8")))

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

eng_tables = sorted(os.path.basename(x) for x in glob.glob(f"{B}/eng/*.json"))
missing = [t for t in eng_tables if t not in merged]

man = {
    "id": "ArabicPack_Downfall",
    "name": "تعريب Downfall",
    "author": "abdullah",
    "description": "تعريب عربي كامل لمود Downfall: الشخصيات والبطاقات والقوى والآثار والأقدماء.",
    "version": "0.0.0",
    "min_game_version": "0.114.0",
    "has_pck": True,
    "has_dll": False,
    "dependencies": [],
    "affects_gameplay": False,
}
json.dump(man, open(f"{ROOT}/src/mods/downfall/mod.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)

print(f"tables={len(merged)} strings={n} diffs={len(bad)} missing={missing}")
for b in bad[:10]:
    print("  DIFF", b)
