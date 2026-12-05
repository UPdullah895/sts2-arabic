#!/usr/bin/env python3
"""Compare two branches: what does beta have that stable does not?

The beta branch ships cards before the stable branch and sometimes reworks a card
that already exists. A translation written against stable is then either missing
(new keys) or lying (reworked key, same name, different effect). This tool makes
that gap explicit so it can be closed before a beta build is published.

  python3 tools/divergence.py                 # stable -> beta
  python3 tools/divergence.py stable beta     # explicit pair

Verdicts per key
  ADDED        exists in beta only            -> translate it for the beta pack
  REMOVED      exists in stable only          -> our string is dead weight there
  REWORKED     text changed between branches  -> must be re-read; if the numbers
                                                 moved, one Arabic string cannot
                                                 serve both branches
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import branchlib

NUM = re.compile(r"\d+(?:[.,]\d+)?")


def load(branch, lang="eng"):
    out = {}
    base = os.path.join(branchlib.BRANCHES, branch, lang)
    if not os.path.isdir(base):
        sys.exit(f"branch '{branch}' not extracted yet "
                 f"(tools/extract_vanilla.py --branch {branch})")
    for p in glob.glob(os.path.join(base, "*.json")):
        with open(p, encoding="utf-8") as fh:
            for k, v in json.load(fh).items():
                out[f"{os.path.basename(p)}:{k}"] = v
    return out


def arabic(table_key):
    """Our pack wins over the game's own table, because that is what ships."""
    table, key = table_key.split(":", 1)
    for path in (_pack_path(table),
                 os.path.join(branchlib.BRANCHES, branchlib.DEFAULT_BRANCH, "ara", table)):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            if key in data:
                return data[key]
    return None


def _pack_path(table):
    """Find the pack file that owns this table (packs may live in src/<pack>/localization/ara)."""
    import glob as _glob
    hits = _glob.glob(os.path.join(branchlib.SRC, "*", "localization", "ara", table))
    return hits[0] if hits else ""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    old, new = (args + ["stable", "beta"])[:2]
    a, b = load(old), load(new)

    added = sorted(set(b) - set(a))
    removed = sorted(set(a) - set(b))
    reworked = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    number_moved = [k for k in reworked if NUM.findall(a[k]) != NUM.findall(b[k])]

    print(f"{old}: {len(a)} strings   {new}: {len(b)} strings")
    print(f"added {len(added)} | removed {len(removed)} | reworked {len(reworked)} "
          f"(of which {len(number_moved)} moved a number)\n")

    for label, keys in (("ADDED (beta only)", added),
                        ("REWORKED (same key, new text)", reworked),
                        ("REMOVED (stable only)", removed)):
        if not keys:
            continue
        print(f"=== {label}: {len(keys)} ===")
        for k in keys[:30]:
            print(f"  {k}")
            if k in a and k in b:
                print(f"    {old}: {a[k][:100]}")
                print(f"    {new}: {b[k][:100]}")
                ar = arabic(k)
                if ar:
                    same_numbers = NUM.findall(a[k]) == NUM.findall(ar)
                    print(f"    ar  : {ar[:100]}"
                          + ("" if same_numbers else "   <- numbers no longer match"))
            elif k in b:
                print(f"    beta: {b[k][:100]}")
        if len(keys) > 30:
            print(f"  ... +{len(keys) - 30} more")
        print()


if __name__ == "__main__":
    main()
