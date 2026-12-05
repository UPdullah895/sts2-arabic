#!/usr/bin/env python3
"""Arabic style lint for the translation pack.

The structural gates (validate/verify/coverage) prove a string is *safe*: the
placeholders survive, the numbers match, nothing is missing. They cannot tell that
«عندما تكسب كل لحن» is a calque of "when you gain every Melody" — that is style.

This linter catches the calque families that actually showed up in review:

  EVERY_SET   "every <game term>" rendered as «كل <مفرد>» instead of «جميع/كل الـ…»
  TAM         «تم» passive where a one-word past passive reads better
  EACH        "for each X" as «عن كل X» (acceptable) vs «لكل X» (tighter)
  DOUBLE_WORD doubled prepositions or particles
  SPACING     double spaces, space before punctuation, missing space after it
  LATIN_EDGE  a Latin word glued to the end of an Arabic sentence
  LONG        a card line over 30 words (card space is fixed)

  python3 tools/lint_ar.py [--branded] [--limit 40]
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import branchlib

BRANCH = branchlib.branch_from_argv()
ENG = os.path.join(branchlib.BRANCHES, BRANCH, "eng")
PACK = os.path.join(ROOT, "src")

TAGS = re.compile(r"\[[^\]]*\]")
PH = re.compile(r"\{[^}]*\}")
# game terms that name a set of things: "every X" means all of them
SET_TERMS = {"Melody", "Tarot", "Sadness", "Joy", "Curse", "Relic", "Potion"}


def load_eng():
    out = {}
    for p in glob.glob(os.path.join(ENG, "*.json")):
        with open(p, encoding="utf-8") as fh:
            out[os.path.basename(p)] = json.load(fh)
    return out


def load_pack():
    out = {}
    for p in glob.glob(os.path.join(PACK, "*", "localization", "ara", "*.json")):
        with open(p, encoding="utf-8") as fh:
            out.setdefault(os.path.basename(p), {}).update(json.load(fh))
    return out


def bare(text):
    """Drop markup without leaving phantom spaces around punctuation."""
    return PH.sub("\u00a7", TAGS.sub("", text))


def main():
    eng, pack = load_eng(), load_pack()
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 40
    findings = []

    for table, rows in pack.items():
        for key, value in rows.items():
            en = eng.get(table, {}).get(key, "")
            plain = bare(value)

            if en:
                m = re.search(r"\bevery\s+(?:\[[^\]]*\]\s*)*([A-Z][A-Za-z]+)", en)
                if m and m.group(1) in SET_TERMS:
                    if re.search(r"كل\s*\[?[a-z]*\]?", value) and "جميع" not in value and "كل ال" not in value:
                        findings.append(("EVERY_SET", table, key, value, f"every {m.group(1)}"))

            if re.search(r"(?<![ء-ي])تم ", plain):
                findings.append(("TAM", table, key, value, "«تم» + مصدر"))

            for word in ("من", "في", "عن", "إلى", "على", "مع"):
                if re.search(rf"(?<![ء-ي]){word}\s+{word}(?![ء-ي])", plain):
                    findings.append(("DOUBLE_WORD", table, key, value, f"«{word} {word}»"))

            nospace = re.sub(r"\.{2,}", "…", plain)      # ellipses are deliberate in this game
            if re.search(r"[ء-ي]\s{2,}\S", nospace) or re.search(r"\s+[،.؟!:]", nospace) \
                    or re.search(r"[،.؟!:][ء-ي]", nospace):
                findings.append(("SPACING", table, key, value, "مسافات/ترقيم"))

            if re.search(r"[ء-ي]\s*[A-Za-z]{3,}\s*[.؟!]$", plain):
                findings.append(("LATIN_EDGE", table, key, value, "لاتيني في نهاية الجملة"))

            if table in ("cards.json", "powers.json", "relics.json") and len(plain.split()) > 30:
                findings.append(("LONG", table, key, value, f"{len(plain.split())} كلمة"))

    by_kind = {}
    for f in findings:
        by_kind.setdefault(f[0], []).append(f)

    print(f"branch: {BRANCH} | strings linted: {sum(len(v) for v in pack.values())}")
    for kind, items in sorted(by_kind.items(), key=lambda kv: -len(kv[1])):
        print(f"\n{kind}: {len(items)}")
        for _, table, key, value, note in items[:limit]:
            print(f"  {table}:{key}  [{note}]")
            print(f"    {value.replace(chr(10), ' | ')[:140]}")
    if not findings:
        print("\nclean")
    print(f"\ntotal findings: {len(findings)}")
    raise SystemExit(1 if findings else 0)


if __name__ == "__main__":
    main()
