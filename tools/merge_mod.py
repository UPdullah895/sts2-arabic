#!/usr/bin/env python3
"""Merge translated chunks for one mod into its pack source."""
import json, glob, os, re, sys

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
B = f"{ROOT}/build/mods_src"
C = f"{ROOT}/build/translate_chunks"

SLUG = sys.argv[1]
MOD_ID = sys.argv[2]
NAME = sys.argv[3]
EXTRA_NAME = sys.argv[4] if len(sys.argv) > 4 else None

REPLACEMENTS = {
    "hallownest": [
        ("Greenpath", "الممر الأخضر"),
        ("City of Tears", "مدينة الدموع"),
        ("Kingdom's Edge", "حافة المملكة"),
        ("(Greenpath)", "(الممر الأخضر)"),
        ("(City of Tears)", "(مدينة الدموع)"),
        ("(Kingdom's Edge)", "(حافة المملكة)"),
    ],
}.get(SLUG, [])

src = f"{B}/{SLUG}"
dst = f"{ROOT}/src/mods/{SLUG}/localization/ara"
os.makedirs(dst, exist_ok=True)

merged = {}
for p in sorted(glob.glob(f"{C}/{SLUG}__*__ar.json")):
    table = os.path.basename(p).split("__")[1] + ".json"
    merged.setdefault(table, {}).update(json.load(open(p, encoding="utf-8")))

touched = 0
for d in merged.values():
    for k, v in d.items():
        if not isinstance(v, str):
            continue
        nv = v
        for a, b in REPLACEMENTS:
            nv = nv.replace(a, b)
        if nv != v:
            d[k] = nv
            touched += 1

PH = re.compile(r"\{[^{}]*\}")
n = 0
bad = []
for table, data in merged.items():
    eng = json.load(open(f"{src}/eng/{table}", encoding="utf-8"))
    out = {k: data.get(k, v) for k, v in eng.items()}
    json.dump(out, open(f"{dst}/{table}", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, sort_keys=True)
    n += len(out)
    for k, v in eng.items():
        if len(PH.findall(v)) != len(PH.findall(out[k])) or v.count("\n") != out[k].count("\n"):
            bad.append((table, k))

missing = [t for t in sorted(os.path.basename(x) for x in glob.glob(f"{src}/eng/*.json")) if t not in merged]

man = {
    "id": MOD_ID,
    "name": NAME,
    "author": "abdullah",
    "description": f"تعريب عربي كامل لمود {EXTRA_NAME or NAME}.",
    "version": "0.0.0",
    "min_game_version": "0.114.0",
    "has_pck": True,
    "has_dll": False,
    "dependencies": [],
    "affects_gameplay": False,
}
json.dump(man, open(f"{ROOT}/src/mods/{SLUG}/mod.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)

print(f"{SLUG}: tables={len(merged)} strings={n} unified={touched} diffs={len(bad)} missing={missing}")
for b in bad[:8]:
    print("  DIFF", b)
