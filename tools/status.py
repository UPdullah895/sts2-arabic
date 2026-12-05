#!/usr/bin/env python3
"""Translation status + drift report.

  python3 tools/status.py                 # coverage of every pack vs the game
  python3 tools/status.py --snapshot      # freeze the current English tables
  python3 tools/status.py --drift         # what changed in English since the snapshot

--drift is the "the game updated and I didn't notice" alarm: it lists keys the
developers added, removed, or reworded. Anything reworded should be re-read
before the Arabic string is trusted again.
"""
import glob
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import branchlib
BRANCH = branchlib.branch_from_argv()
VAN = os.path.join(branchlib.BRANCHES, BRANCH)
SNAP = os.path.join(ROOT, "build", "snapshot", BRANCH + ".json")
SRC = os.path.join(ROOT, "src")


def load(lang):
    out = {}
    for p in glob.glob(os.path.join(VAN, lang, "*.json")):
        with open(p, encoding="utf-8") as fh:
            out[os.path.basename(p)] = json.load(fh)
    return out


def packs():
    out = {}
    for mod in sorted(os.listdir(SRC)):
        loc = os.path.join(SRC, mod, "localization")
        if not os.path.isdir(loc):
            continue
        for lang in sorted(os.listdir(loc)):
            for p in glob.glob(os.path.join(loc, lang, "*.json")):
                with open(p, encoding="utf-8") as fh:
                    out.setdefault(lang, {}).setdefault(os.path.basename(p), {}).update(json.load(fh))
    return out


def coverage():
    eng = load("eng")
    total = sum(len(v) for v in eng.values())
    ours = packs()
    for lang, tables in sorted(ours.items()):
        have = sum(len(v) for v in tables.values())
        print(f"\npacks for '{lang}': {have} strings")
        for name in sorted(tables):
            e = eng.get(name, {})
            print(f"  {name:26}{len(tables[name]):>5} / {len(e)}")
    for lang in ("ara", "eng"):
        base = load(lang)
        if not base:
            continue
        n = sum(len(v) for v in base.values())
        print(f"\nvanilla {lang}: {n} strings across {len(base)} tables")
        if lang != "eng":
            identical = sum(1 for t, d in base.items() for k, v in d.items()
                            if k in eng.get(t, {}) and eng[t][k] == v)
            print(f"  still English: {identical}   missing: {total - n}")
            gaps = sorted(((len(eng[t]) - len(d), t) for t, d in base.items()), reverse=True)
            for gap, t in gaps[:8]:
                if gap:
                    print(f"    gap {gap:>4}  {t}")


def snapshot():
    eng = load("eng")
    flat = {f"{t}:{k}": hashlib.md5(v.encode()).hexdigest() for t, d in eng.items() for k, v in d.items()}
    with open(SNAP, "w", encoding="utf-8") as fh:
        json.dump(flat, fh, indent=0, sort_keys=True)
    print(f"snapshot: {len(flat)} English strings -> {os.path.relpath(SNAP, ROOT)}")


def drift():
    if not os.path.exists(SNAP):
        sys.exit("no snapshot yet: run tools/status.py --snapshot")
    with open(SNAP, encoding="utf-8") as fh:
        old = json.load(fh)
    eng = load("eng")
    new = {f"{t}:{k}": hashlib.md5(v.encode()).hexdigest() for t, d in eng.items() for k, v in d.items()}
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(k for k in set(new) & set(old) if new[k] != old[k])
    print(f"English strings: {len(old)} -> {len(new)}")
    for label, items in (("NEW", added), ("REWORDED", changed), ("REMOVED", removed)):
        print(f"\n{label}: {len(items)}")
        for k in items[:40]:
            t, key = k.split(":", 1)
            print(f"  {t}:{key}")
        if len(items) > 40:
            print(f"  ... +{len(items) - 40} more")


if __name__ == "__main__":
    if "--snapshot" in sys.argv:
        snapshot()
    elif "--drift" in sys.argv:
        drift()
    else:
        coverage()
