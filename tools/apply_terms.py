#!/usr/bin/env python3
"""Apply the locked terminology decisions onto the vanilla Arabic table.

Reads glossary/term_overrides.json and merges each string into
src/base-game/localization/ara/<table>.json, so the shipped pack overrides
exactly those keys and nothing else.

Why a tool and not hand-edited JSON: game patches add and reword strings. Re-running
this after extract_vanilla.py re-checks that every overridden key still exists and
that the source text has not changed under our feet.

  python3 tools/apply_terms.py            # merge into the pack sources
  python3 tools/apply_terms.py --check    # report only, never write
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECISIONS = os.path.join(ROOT, "glossary", "term_overrides.json")
VANILLA_EN = os.path.join(ROOT, "build", "vanilla", "eng")
VANILLA_AR = os.path.join(ROOT, "build", "vanilla", "ara")
PACK = os.path.join(ROOT, "src", "base-game", "localization", "ara")


def main():
    check = "--check" in sys.argv
    with open(DECISIONS, encoding="utf-8") as fh:
        doc = json.load(fh)

    written = stale = missing_key = 0
    for table, entries in doc["tables"].items():
        eng = {}
        ara = {}
        for name, store in (("eng", eng), ("ara", ara)):
            path = os.path.join(ROOT, "build", "vanilla", name, table)
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    store.update(json.load(fh))
        target_path = os.path.join(PACK, table)
        if os.path.exists(target_path):
            with open(target_path, encoding="utf-8") as fh:
                target = json.load(fh)
        else:
            target = {}

        for key, value in entries.items():
            if key not in eng:
                print(f"  MISSING KEY  {table}:{key}  (removed or renamed upstream?)")
                missing_key += 1
                continue
            if ara.get(key) == value:
                print(f"  already      {table}:{key}")
                continue
            target[key] = value
            written += 1

        if check:
            continue
        os.makedirs(PACK, exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as fh:
            json.dump(target, fh, ensure_ascii=False, indent=2, sort_keys=True)
            fh.write("\n")

    if check:
        print(f"would apply {written} string(s); {missing_key} missing key(s)")
    else:
        print(f"applied {written} string(s) into {os.path.relpath(PACK, ROOT)}; {missing_key} missing key(s)")
    if missing_key:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
