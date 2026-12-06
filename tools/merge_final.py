#!/usr/bin/env python3
"""Merge the last batch of mod translations, unify drifted terms, emit pack sources."""
import json, glob, os, re, sys

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
B = f"{ROOT}/build/mods_src"
C = f"{ROOT}/build/translate_chunks"
W = os.path.expanduser("~/.local/share/Steam/steamapps/workshop/content/2868840")
sys.path.insert(0, f"{ROOT}/tools")
import pckread

SLUGS = {
    "flaw-automaton": ("3816658424", "The Flaw: Infested Automaton"),
    "hero-expansion": ("3749294247", "The Hero Expansion"),
    "engineer": ("3804481673", "The Engineer"),
    "guida": ("3747620179", "Guida's Vanilla Card Expansion"),
}

REPS = [
    ("ادخم!!", "اخدم!!"),
    ("بلاء Pael", "بلاء بايل"),
]

def mod_id(wid, fallback):
    for p in glob.glob(f"{W}/{wid}/*.json"):
        try:
            d = json.load(open(p, encoding="utf-8-sig"))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("id"):
            return d["id"]
    for pck in glob.glob(f"{W}/{wid}/**/*.pck", recursive=True):
        h, entries, f = pckread.read_pck(pck)
        for e in entries:
            if e["path"].count("/") == 0 and e["path"].endswith(".json"):
                f.seek(e["offset"])
                try:
                    d = json.loads(f.read(e["size"]).decode("utf-8-sig"))
                except Exception:
                    continue
                if isinstance(d, dict) and d.get("id"):
                    return d["id"]
    return fallback

PH = re.compile(r"\{[^{}]*\}")
for slug, (wid, name) in SLUGS.items():
    src = f"{B}/{slug}"
    dst = f"{ROOT}/src/mods/{slug}/localization/ara"
    os.makedirs(dst, exist_ok=True)
    merged = {}
    for p in sorted(glob.glob(f"{C}/{slug}__*__ar.json")):
        table = os.path.basename(p).split("__")[1] + ".json"
        merged.setdefault(table, {}).update(json.load(open(p, encoding="utf-8")))

    touched = 0
    for d in merged.values():
        for k, v in d.items():
            if not isinstance(v, str):
                continue
            nv = v
            for a, b in REPS:
                nv = nv.replace(a, b)
            if nv != v:
                d[k] = nv
                touched += 1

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
        "id": f"ArabicPack_{mod_id(wid, slug)}",
        "name": f"تعريب {name}",
        "author": "abdullah",
        "description": f"تعريب عربي كامل لمود {name}.",
        "version": "0.0.0",
        "min_game_version": "0.114.0",
        "has_pck": True,
        "has_dll": False,
        "dependencies": [],
        "affects_gameplay": False,
    }
    json.dump(man, open(f"{ROOT}/src/mods/{slug}/mod.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"{slug}: tables={len(merged)} strings={n} unified={touched} diffs={len(bad)} missing={missing}")
