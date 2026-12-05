#!/usr/bin/env python3
"""Install the built packs into the running game and switch it to Arabic.

Handles the parts that are easy to get wrong:
  * the game may run under Proton, so `user://` (and settings.save) live inside
    compatdata/2868840/pfx, not in ~/.local/share/SlayTheSpire2 — writing the wrong
    one looks successful and changes nothing;
  * the language is a field in settings.save, and the game rewrites that file on exit,
    so it must be edited while the game is closed;
  * mods must sit in <install>/mods/<id>/ with <id>.json + <id>.pck.

  python3 tools/install.py            # copy packs + set language to ara
  python3 tools/install.py --uninstall  # remove the packs and restore the language
"""
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPID = "2868840"
GAME_NAME = "Slay the Spire 2"
STEAM = os.path.expanduser("~/.local/share/Steam")
BUILD = os.path.join(ROOT, "build", "mods")


def game_dir():
    candidates = []
    vdf = os.path.join(STEAM, "steamapps", "libraryfolders.vdf")
    if os.path.exists(vdf):
        with open(vdf, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"path"' in line:
                    candidates.append(line.split('"path"')[1].strip().strip('"'))
    candidates.append(STEAM)
    for lib in candidates:
        path = os.path.join(lib, "steamapps", "common", GAME_NAME)
        if os.path.isdir(path):
            return path
    sys.exit(f"{GAME_NAME} not found in any Steam library")


def user_dir():
    """The user:// folder the running game actually uses (most recently written wins)."""
    prefix = os.path.join(STEAM, "steamapps", "compatdata", APPID, "pfx", "drive_c",
                          "users", "steamuser", "AppData", "Roaming", "SlayTheSpire2")
    native = os.path.expanduser("~/.local/share/SlayTheSpire2")
    found = []
    for path in (prefix, native):
        saves = [os.path.join(path, "steam", d, "settings.save")
                 for d in os.listdir(os.path.join(path, "steam"))] if os.path.isdir(os.path.join(path, "steam")) else []
        for save in saves:
            found.append((os.path.getmtime(save), path, save))
    if not found:
        sys.exit("no settings.save found — launch the game once, then re-run")
    found.sort(reverse=True)
    return found[0][1], found[0][2]


def running():
    out = subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True).stdout
    return "SlayTheSpire2.exe" in out


def set_language(save, value):
    with open(save, encoding="utf-8") as fh:
        cfg = json.load(fh)
    backup = save + ".bak-arabic"
    if not os.path.exists(backup):
        shutil.copy2(save, backup)
    cfg["language"] = value
    with open(save, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, ensure_ascii=False, indent=2)
    return backup


def main():
    uninstall = "--uninstall" in sys.argv
    if running():
        sys.exit("close the game first — it rewrites settings.save on exit")

    game = game_dir()
    mods = os.path.join(game, "mods")
    user, save = user_dir()
    print(f"game    : {game}")
    print(f"user dir: {user}")
    print(f"settings: {save}")

    packs = sorted(p for p in os.listdir(BUILD) if os.path.isdir(os.path.join(BUILD, p))) \
        if os.path.isdir(BUILD) else []

    if uninstall:
        for name in packs:
            target = os.path.join(mods, name)
            if os.path.isdir(target):
                shutil.rmtree(target)
                print(f"removed {target}")
        backup = save + ".bak-arabic"
        if os.path.exists(backup):
            shutil.copy2(backup, save)
            print(f"language restored to {json.load(open(save, encoding='utf-8'))['language']!r}")
        return

    if not packs:
        sys.exit("nothing built yet: run tools/build.py")
    os.makedirs(mods, exist_ok=True)
    for name in packs:
        target = os.path.join(mods, name)
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(os.path.join(BUILD, name), target)
        files = sorted(os.listdir(target))
        print(f"installed {name}: {', '.join(files)}")

    backup = set_language(save, "ara")
    print(f"language -> 'ara' (backup {os.path.basename(backup)})")
    print("\nlaunch the game; if it asks about mods, accept. language can also be picked")
    print("in-game with Ctrl/Alt held while opening the Language dropdown.")


if __name__ == "__main__":
    main()
