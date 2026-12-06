#!/usr/bin/env python3
"""Package the ArabicCardToggle DLL mod: data JSONs + pck + manifest, then install it."""
import json, glob, os, shutil, subprocess, sys

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
sys.path.insert(0, f"{ROOT}/tools")
import sts2pck

GAME = "/home/updullah/.local/share/Steam/steamapps/common/Slay the Spire 2"
MOD_ID = "ArabicCardToggle"
SRC = f"{ROOT}/tools/dll/{MOD_ID}"
VERSION = open(f"{ROOT}/build/branches/public-beta/release_info.json", encoding="utf-8-sig").read()
VERSION = json.loads(VERSION).get("version", "0.114.0") if VERSION.strip().startswith("{") else "0.114.0"

# ---- dictionaries -------------------------------------------------------
ar = {}
ar.update(json.load(open(f"{ROOT}/build/branches/public-beta/ara/cards.json", encoding="utf-8-sig")))
for p in glob.glob(f"{ROOT}/src/*/localization/ara/cards.json") + \
         [x for x in glob.glob(f"{ROOT}/src/mods/*/localization/ara/cards.json")
          if "card-compare" not in x and "card-english" not in x]:
    ar.update(json.load(open(p, encoding="utf-8-sig")))

en = {}
en.update(json.load(open(f"{ROOT}/build/branches/public-beta/eng/cards.json", encoding="utf-8-sig")))
for p in glob.glob(f"{ROOT}/build/mods_src/*/eng/cards.json"):
    en.update(json.load(open(p, encoding="utf-8-sig")))

keys = [k for k in ar if k in en]
ar = {k: ar[k] for k in keys}
en = {k: en[k] for k in keys}

data_dir = f"{SRC}/data"
os.makedirs(data_dir, exist_ok=True)
for name, d in (("ar", ar), ("en", en)):
    with open(f"{data_dir}/{name}.json", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, sort_keys=True)

# ---- build dll ----------------------------------------------------------
env = dict(os.environ, DOTNET_ROOT=os.path.expanduser("~/.dotnet-local"),
           DOTNET_CLI_TELEMETRY_OPTOUT="1")
r = subprocess.run([os.path.expanduser("~/.dotnet-local/dotnet"), "build", "-c", "Release",
                    f"-p:GameDir={GAME}/data_sts2_windows_x86_64"],
                   cwd=SRC, env=env, capture_output=True, text=True)
if r.returncode != 0:
    print(r.stdout[-2500:]); sys.exit("dll build failed")
dll = f"{SRC}/bin/Release/net9.0/{MOD_ID}.dll"

# ---- pck ----------------------------------------------------------------
out = f"{ROOT}/build/mods/{MOD_ID}"
shutil.rmtree(out, ignore_errors=True)
os.makedirs(out, exist_ok=True)
sts2pck.write_pck(f"{out}/{MOD_ID}.pck", [
    (f"res://{MOD_ID}/data/ar.json", open(f"{data_dir}/ar.json", "rb").read()),
    (f"res://{MOD_ID}/data/en.json", open(f"{data_dir}/en.json", "rb").read()),
])
shutil.copy2(dll, f"{out}/{MOD_ID}.dll")

man = {
    "id": MOD_ID,
    "name": "Arabic cards — Arabic/English toggle (F8)",
    "author": "abdullah",
    "description": "اضغط F8 داخل اللعبة لتبديل نصوص البطاقات بين العربية والإنجليزية للمقارنة.",
    "version": VERSION,
    "min_game_version": VERSION,
    "has_pck": True,
    "has_dll": True,
    "dependencies": [],
    "affects_gameplay": False,
}
json.dump(man, open(f"{out}/{MOD_ID}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

dest = f"{GAME}/mods/{MOD_ID}"
shutil.rmtree(dest, ignore_errors=True)
shutil.copytree(out, dest)
print(f"packaged {len(ar)} card strings | installed -> {dest}")
