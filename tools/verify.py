#!/usr/bin/env python3
"""Verify that our Arabic still matches the English it was written from.

A translation does not become wrong because someone edited the Arabic — it becomes
wrong because the *game* changed under it: a card's numbers moved, its wording was
rewritten, or the key disappeared. This tool records the exact English each of our
strings was translated from, then re-checks it on demand.

  python3 tools/verify.py --record     # after translating: freeze the English baseline
  python3 tools/verify.py              # after a game update: what needs review?
  python3 tools/verify.py --eng-dir DIR   # verify against another eng table (tests)

Verdicts
  OK        English unchanged, numbers consistent
  CHANGED   English text was rewrapped -> re-read the Arabic before shipping
  NUMBERS   English still says the same thing but a value moved -> Arabic is now lying
  ORPHAN    key no longer exists -> delete the string
  MISSING   our table has a key the game never had -> typo or renamed key
"""
import glob
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import branchlib
BRANCH = branchlib.branch_from_argv()
VANILLA_ENG = os.path.join(branchlib.BRANCHES, BRANCH, "eng")
PACK = os.path.join(ROOT, "src")
BASELINE = branchlib.baseline_path(BRANCH)

TAGS = re.compile(r"\[[^\]]*\]")
PLACEHOLDERS = re.compile(r"\{[^}]*\}")
NUMBERS = re.compile(r"\d+(?:[.,]\d+)?")
DIACRITICS = re.compile(r"[\u064b-\u0652\u0670]")
NUM_WORDS = {"واحد": "1", "واحدة": "1", "واحدًا": "1", "اثنان": "2", "اثنتان": "2",
             "مرتين": "2", "ثلاث": "3", "ثلاثة": "3", "أربع": "4", "أربعة": "4",
             "خمس": "5", "خمسة": "5", "ست": "6", "ستة": "6", "سبع": "7", "سبعة": "7",
             "ثماني": "8", "ثمانية": "8", "تسع": "9", "تسعة": "9", "عشر": "10", "عشرة": "10"}


def strip(text):
    return PLACEHOLDERS.sub(" ", TAGS.sub(" ", text))


def numbers(text):
    """Values a player can check: 3, 12, 50%, 1,000 (placeholders excluded)."""
    return sorted(NUMBERS.findall(strip(text).replace(",", "")))


def load_pack():
    out = {}
    for path in glob.glob(os.path.join(PACK, "*", "localization", "ara", "*.json")):
        table = os.path.basename(path)
        with open(path, encoding="utf-8") as fh:
            for key, value in json.load(fh).items():
                out[f"{table}:{key}"] = value
    return out


def load_eng(eng_dir):
    out = {}
    for path in glob.glob(os.path.join(eng_dir, "*.json")):
        table = os.path.basename(path)
        with open(path, encoding="utf-8") as fh:
            for key, value in json.load(fh).items():
                out[f"{table}:{key}"] = value
    return out


def record(eng):
    pack = load_pack()
    data = {}
    for full, arabic in pack.items():
        if full not in eng:
            print(f"  ! not in English, cannot baseline: {full}")
            continue
        data[full] = {"eng": eng[full], "ar": arabic,
                      "eng_hash": hashlib.md5(eng[full].encode()).hexdigest()}
    os.makedirs(os.path.dirname(BASELINE), exist_ok=True)
    with open(BASELINE, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print(f"baseline: {len(data)} strings -> {os.path.relpath(BASELINE, ROOT)}")


def verify(eng):
    if not os.path.exists(BASELINE):
        sys.exit("no baseline yet: run tools/verify.py --record")
    with open(BASELINE, encoding="utf-8") as fh:
        base = json.load(fh)
    pack = load_pack()

    buckets = {"OK": [], "CHANGED": [], "NUMBERS": [], "ORPHAN": [], "MISSING": [], "DRIFTED": []}
    for full, entry in base.items():
        if full not in pack:
            buckets["DRIFTED"].append((full, "removed from the pack but still in baseline", "", ""))
            continue
        if full not in eng:
            buckets["ORPHAN"].append((full, entry["ar"], entry["eng"], ""))
            continue
        current = eng[full]
        ours = pack[full]
        if hashlib.md5(current.encode()).hexdigest() != entry["eng_hash"]:
            # The source moved. Only a value that moved makes our Arabic actively wrong;
            # a pure rewording still needs a human read, but it is not a lie yet.
            if numbers(current) != numbers(entry["eng"]):
                buckets["NUMBERS"].append((full, ours, entry["eng"], current))
            else:
                buckets["CHANGED"].append((full, ours, entry["eng"], current))
            continue
        # Arabic may spell a number out («واحدًا») instead of writing 1 — informational.
        spelled = {NUM_WORDS.get(DIACRITICS.sub("", w)) for w in strip(ours).split()}
        spelled.discard(None)
        missing = [n for n in numbers(current) if n not in numbers(ours) and n not in spelled]
        if missing:
            buckets.setdefault("DIGITS", []).append((full, ours, "", current))
        buckets["OK"].append((full, "", "", ""))

    for full in pack:
        if full not in base:
            buckets["MISSING"].append((full, pack[full], "", ""))

    print(f"checked {len(base)} baselined strings against {len(eng)} English keys\n")
    for name in ("NUMBERS", "CHANGED", "ORPHAN", "MISSING", "DRIFTED"):
        items = buckets[name]
        if not items:
            continue
        print(f"=== {name}: {len(items)} ===")
        for full, ours, old_eng, new_eng in items[:25]:
            print(f"  {full}")
            if ours:
                print(f"    ar : {ours[:100]}")
            if old_eng:
                print(f"    en(old): {old_eng[:100]}")
            if new_eng:
                print(f"    en(new): {new_eng[:100]}")
        if len(items) > 25:
            print(f"  ... +{len(items) - 25} more")
        print()

    digits = buckets.get("DIGITS", [])
    if digits:
        print(f"=== DIGITS: {len(digits)} (warning: a number in the English line is not in the Arabic) ===")
        for full, ours, _, current in digits[:10]:
            print(f"  {full}\n    ar: {ours[:90]}\n    en: {current[:90]}")
        print()
    print(f"OK: {len(buckets['OK'])}")
    blocking = len(buckets["NUMBERS"]) + len(buckets["ORPHAN"]) + len(buckets["MISSING"]) + len(buckets["DRIFTED"])
    reworded = len(buckets["CHANGED"])
    print(f"needs review before shipping: {blocking + reworded} "
          f"({blocking} blocking, {reworded} reworded)")
    if blocking:
        raise SystemExit(1)
    # a reworded English line can hide a changed mechanic ("3 Block" -> "3 Energy"),
    # so it blocks too unless the caller explicitly accepts it
    raise SystemExit(0 if ("--allow-changed" in sys.argv or not reworded) else 2)


def main():
    eng_dir = VANILLA_ENG
    if "--eng-dir" in sys.argv:
        eng_dir = sys.argv[sys.argv.index("--eng-dir") + 1]
    if not os.path.isdir(eng_dir):
        sys.exit(f"English tables not found: {eng_dir} (run tools/extract_vanilla.py)")
    eng = load_eng(eng_dir)
    if "--record" in sys.argv:
        record(eng)
    else:
        verify(eng)


if __name__ == "__main__":
    main()
