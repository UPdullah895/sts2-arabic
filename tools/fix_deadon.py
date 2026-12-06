#!/usr/bin/env python3
"""Rename the Hermit keyword 'Dead On' to a self-explanatory Arabic term and fix one sentence."""
import json, glob, os

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
D = f"{ROOT}/src/mods/downfall/localization/ara"

FIX = {
    "HERMIT-DEADON.title": "في المنتصف",
    "HERMIT-DEADON.description": "بطاقات [gold]في المنتصف[/gold] تمنح تأثيرًا إضافيًا عندما تكون في وسط يدك.",
    "HERMIT-DEATHWISH.description": "تُعدّ البطاقات الملاصقة لأي [red]عبء[/red] [gold]في المنتصف[/gold] وتلحق ضررًا إضافيًا.",
    "HERMIT-DEATHWISH_POWER.description": "البطاقات الملاصقة لأي [red]عبء[/red] تُعدّ [gold]في المنتصف[/gold] وتلحق ضررًا إضافيًا.",
    "HERMIT-DEATHWISH_POWER.smartDescription": "البطاقات الملاصقة لأي [red]عبء[/red] تُعدّ [gold]في المنتصف[/gold] وتلحق [blue]{Amount}[/blue] ضررًا إضافيًا.",
}

total = 0
for p in sorted(glob.glob(f"{D}/*.json")):
    table = os.path.basename(p)
    d = json.load(open(p, encoding="utf-8"))
    changed = 0
    for k, v in list(d.items()):
        if isinstance(v, str):
            nv = v.replace("في الصميم", "في المنتصف")
            if nv != v:
                d[k] = nv
                changed += 1
    for k, v in FIX.items():
        if k.split(".")[0] in table or True:
            if k in d:
                d[k] = v
                changed += 1
    if changed:
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2, sort_keys=True)
        total += changed
        print(f"{table}: {changed}")

print("total strings updated:", total)
