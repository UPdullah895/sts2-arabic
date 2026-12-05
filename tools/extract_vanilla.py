#!/usr/bin/env python3
"""Pull the vanilla localization tables out of the installed game's .pck.

Run it once per Steam branch. The beta branch carries cards the stable branch does
not, so each extraction is stored separately:

  python3 tools/extract_vanilla.py                              # stable (default)
  python3 tools/extract_vanilla.py --branch beta --pck <beta pck>

To capture beta: switch the game to its beta branch in Steam, let it update, run the
command above, then switch back. --pck also takes a copy of the beta pck kept
anywhere on disk, so two installs are not needed.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import branchlib
import pckread


def main():
    branch = branchlib.branch_from_argv()
    pck = branchlib.DEFAULT_PCK
    positional = [a for a in sys.argv[1:] if not a.startswith("--")
                  and a not in (branch,)]
    if "--pck" in sys.argv:
        pck = sys.argv[sys.argv.index("--pck") + 1]
    elif positional:
        pck = positional[0]
    if not os.path.exists(pck):
        sys.exit(f"game pck not found: {pck}")
    OUT = os.path.join(branchlib.BRANCHES, branch)
    release = os.path.join(os.path.dirname(pck), "release_info.json")
    if os.path.exists(release):
        with open(release, encoding="utf-8") as src, \
             open(os.path.join(OUT, "release_info.json"), "w", encoding="utf-8") as dst:
            dst.write(src.read())
    header, entries, f = pckread.read_pck(pck)
    print(f"{pck}\n  branch={branch} pck v{header['pack_version']} "
          f"godot={header['godot']} entries={len(entries)}")

    langs = {}
    for e in entries:
        parts = e["path"].split("/")
        if len(parts) == 3 and parts[0] == "localization" and parts[2].endswith(".json"):
            langs.setdefault(parts[1], []).append(e)
    if not langs:
        sys.exit("no localization tables found (unexpected pck layout?)")

    for lang, items in sorted(langs.items()):
        os.makedirs(os.path.join(OUT, lang), exist_ok=True)
        ok = bad = 0
        for e in items:
            f.seek(e["offset"])
            raw = f.read(e["size"])
            try:
                table = json.loads(raw.decode("utf-8"))
            except Exception as exc:                     # noqa: BLE001
                bad += 1
                print(f"  ! {lang}/{e['path'].split('/')[-1]}: {exc}")
                continue
            with open(os.path.join(OUT, lang, e["path"].split("/")[-1]), "w", encoding="utf-8") as fh:
                json.dump(table, fh, ensure_ascii=False, indent=2, sort_keys=True)
                fh.write("\n")
            ok += 1
        print(f"  {lang}: {ok} tables" + (f" ({bad} unreadable)" if bad else ""))
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
