#!/usr/bin/env python3
"""Completeness gate: is every single string covered for this branch?

A translation pack is "done" only when the *merged* result covers 100% of the
branch's English table — the game's own `ara` table plus our pack, since that is
what the player sees. Anything not covered falls back to English mid-UI, which is
exactly the "نصوص ناقصة" this gate exists to prevent.

  python3 tools/coverage.py                 # report (stable branch)
  python3 tools/coverage.py --branch beta   # report against the beta extraction
  python3 tools/coverage.py --require 100   # fail unless fully covered (build gate)

Deliberately skipped keys live in glossary/allow_missing.json so the exemption is
reviewable instead of silent.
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
ALLOW = os.path.join(ROOT, "glossary", "allow_missing.json")
TAGS = re.compile(r"\[[^\]]*\]")
PH = re.compile(r"\{[^}]*\}")
STEAM_TOKEN = re.compile(r"\{#[^}]*\}")      # {#%Character%_title} steam rich-presence tokens
ANGLE = re.compile(r"<[^>]*>")                 # <REDACTED> and other in-game tokens
LATIN = re.compile(r"[A-Za-z]{4,}")
# brand names and engine identifiers that are correct as Latin text
LATIN_OK = {"Steam", "ModelDb", "Overlay", "Steamworks", "HP",
            "Slay", "Spire", "Ascension", "DreadStreak", "Input"}


def load(lang):
    out = {}
    base = os.path.join(branchlib.BRANCHES, BRANCH, lang)
    if not os.path.isdir(base):
        sys.exit(f"branch '{BRANCH}' has no {lang} tables — run tools/extract_vanilla.py --branch {BRANCH}")
    for p in glob.glob(os.path.join(base, "*.json")):
        with open(p, encoding="utf-8") as fh:
            out[os.path.basename(p)] = json.load(fh)
    return out


def pack():
    out = {}
    for p in glob.glob(os.path.join(branchlib.SRC, "*", "localization", "ara", "*.json")):
        with open(p, encoding="utf-8") as fh:
            out.setdefault(os.path.basename(p), {}).update(json.load(fh))
    return out


def allowlist():
    if not os.path.exists(ALLOW):
        return set()
    with open(ALLOW, encoding="utf-8") as fh:
        return set(json.load(fh).get("keys", []))


def is_skippable(key, value, allow):
    if key in allow:
        return True
    if not value.strip():
        return True
    bare = value.strip().lstrip("([{ ").upper()
    if bare.startswith(("TODO", "PLACEHOLDER")):
        return True
    return False


def main():
    eng, ara, ours = load("eng"), load("ara"), pack()
    allow = allowlist()

    total = covered = skipped_total = 0
    gaps = []
    for table in sorted(eng):
        have = set(ara.get(table, {})) | set(ours.get(table, {}))
        miss = [k for k, v in eng[table].items()
                if k not in have and not is_skippable(f"{table}:{k}", v, allow)]
        skipped = [k for k, v in eng[table].items()
                   if k not in have and is_skippable(f"{table}:{k}", v, allow)]
        total += len(eng[table])
        skipped_total += len(skipped)
        covered += len(eng[table]) - len(miss) - len(skipped)
        if miss:
            gaps.append((table, miss))

    judged = max(1, total - skipped_total)
    pct = 100 * covered / judged
    print(f"branch: {BRANCH}")
    print(f"covered: {covered}/{judged}  ({pct:.2f}%)   skipped by allowlist/TODO/empty: {skipped_total}\n")
    for table, miss in gaps:
        print(f"  {table:26}{len(miss):>5} missing   e.g. {miss[0]}")

    # leaks: Arabic rows that still contain English words
    leaks = []
    for table, rows in sorted(ours.items()):
        for key, value in rows.items():
            english = eng.get(table, {}).get(key, "")
            if not english:
                continue
            bare = PH.sub(" ", STEAM_TOKEN.sub(" ", ANGLE.sub(" ", TAGS.sub(" ", value))))
            words = {w for w in re.findall(r"[A-Za-z_]{4,}", bare)} - LATIN_OK
            if value.strip() == english.strip() and len(bare.split()) > 2:
                leaks.append(f"{table}:{key} (identical to English)")
            elif words:
                leaks.append(f"{table}:{key} ({', '.join(sorted(words)[:3])})")
    print(f"\nEnglish leaks in our pack: {len(leaks)}")
    for item in leaks[:20]:
        print(f"  {item}")

    require = None
    if "--require" in sys.argv:
        require = float(sys.argv[sys.argv.index("--require") + 1])
    if require is not None:
        missing = sum(len(m) for _, m in gaps)
        if pct < require or missing:
            print(f"\nGATE FAILED: {missing} string(s) still English, coverage {pct:.2f}% < {require}%")
            raise SystemExit(1)
        print(f"\nGATE PASSED: {pct:.2f}% >= {require}%")
    if leaks:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
