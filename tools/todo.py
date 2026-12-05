#!/usr/bin/env python3
"""List what is still untranslated, so batches are picked instead of guessed.

  python3 tools/todo.py                  # progress per table
  python3 tools/todo.py cards            # the next 40 untranslated card keys, with English
  python3 tools/todo.py cards --all      # every remaining key in that table
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import branchlib
VAN = os.path.join(branchlib.BRANCHES, branchlib.branch_from_argv())
SRC = os.path.join(ROOT, "src")


def load(lang):
    out = {}
    for p in glob.glob(os.path.join(VAN, lang, "*.json")):
        with open(p, encoding="utf-8") as fh:
            out[os.path.basename(p)] = json.load(fh)
    return out


def pack_keys():
    out = {}
    for p in glob.glob(os.path.join(SRC, "*", "localization", "ara", "*.json")):
        table = os.path.basename(p)
        with open(p, encoding="utf-8") as fh:
            out.setdefault(table, set()).update(json.load(fh))
    return out


def main():
    eng, ara = load("eng"), load("ara")
    ours = pack_keys()

    table = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else None
    limit = 10_000 if "--all" in sys.argv else 40

    if table is None:
        print(f"{'table':26}{'done':>7}{'total':>7}{'%':>7}{'left':>7}")
        total_done = total_all = 0
        for name in sorted(eng):
            keys = set(eng[name])
            done = {k for k in keys if k in ara.get(name, {}) or k in ours.get(name, set())}
            total_done += len(done)
            total_all += len(keys)
            print(f"{name:26}{len(done):>7}{len(keys):>7}{100*len(done)/max(1,len(keys)):>6.0f}%{len(keys)-len(done):>7}")
        print(f"{'TOTAL':26}{total_done:>7}{total_all:>7}{100*total_done/max(1,total_all):>6.0f}%{total_all-total_done:>7}")
        return

    name = table if table.endswith(".json") else f"{table}.json"
    if name not in eng:
        sys.exit(f"no such table: {name}")
    missing = [k for k in eng[name] if k not in ara.get(name, {}) and k not in ours.get(name, set())]
    print(f"{name}: {len(missing)} untranslated of {len(eng[name])}\n")
    for key in missing[:limit]:
        print(f"  {key}\n    {eng[name][key]}")


if __name__ == "__main__":
    main()
