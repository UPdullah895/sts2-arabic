#!/usr/bin/env python3
"""Build install-ready STS2 mods from src/<pack>/.

Each pack folder holds:
    mod.json                     manifest metadata (becomes <id>.json)
    localization/<lang>/*.json   the tables that get merged into the game

Output:
    build/mods/<id>/<id>.json    manifest the loader reads
    build/mods/<id>/<id>.pck     packed localization
    dist/<id>-<version>.zip      archive with the mods/ boundary preserved

  python3 tools/build.py [<pack> ...] [--install]

--install copies the result into the game's mods/ folder (game must be closed).
"""
import json
import os
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import branchlib
import pckread
import sts2pck

SRC = os.path.join(ROOT, "src")
BUILD = os.path.join(ROOT, "build", "mods")
DIST = os.path.join(ROOT, "dist")
GAME_MODS = os.path.expanduser(
    "~/.local/share/Steam/steamapps/common/Slay the Spire 2/mods")


def game_version(branch):
    """The mod is versioned by the game build it supports: 0.114.0, not 1.2.3."""
    path = os.path.join(branchlib.BRANCHES, branch, "release_info.json")
    if not os.path.exists(path):
        raise SystemExit(f"no release_info.json for branch '{branch}' — re-run extract_vanilla.py")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["version"].lstrip("v")


def stage(pack, branch):
    src = os.path.join(SRC, pack)
    meta_path = os.path.join(src, "mod.json")
    with open(meta_path, encoding="utf-8") as fh:
        meta = json.load(fh)
    mod_id = meta["id"]
    version = game_version(branch)
    meta["version"] = version
    meta["min_game_version"] = version
    out = os.path.join(BUILD, mod_id)
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)

    loc = os.path.join(src, "localization")
    sources = []
    for root, _, names in os.walk(loc):
        for n in names:
            if n.endswith(".json"):
                full = os.path.join(root, n)
                rel = os.path.relpath(full, src).replace(os.sep, "/")
                # pck paths must be res://<id>/... : GetModdedLocTables looks up
                # res://<mod id>/localization/<lang>/<file>.json
                sources.append((f"{mod_id}/{rel}", open(full, "rb").read()))
    if sources:
        pck_path = os.path.join(out, mod_id + ".pck")
        sts2pck.write_pck(pck_path, sources)

    # any extra payloads (dll, readme) are copied verbatim
    for extra in meta.pop("extra_files", []):
        shutil.copy2(os.path.join(src, extra), os.path.join(out, extra))

    manifest = {k: v for k, v in meta.items() if not k.startswith("_")}
    manifest["has_pck"] = bool(sources)
    manifest.setdefault("has_dll", False)
    with open(os.path.join(out, mod_id + ".json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    verify(out, mod_id, sources)
    return mod_id, manifest


def verify(out, mod_id, sources):
    """Refuse to ship a pack whose pck does not contain what we staged."""
    pck_path = os.path.join(out, mod_id + ".pck")
    if not sources:
        return
    _, entries, _ = pckread.read_pck(pck_path)
    got = {e["path"] for e in entries}
    want = {p for p, _ in sources}
    if got != want:
        raise SystemExit(f"pck mismatch for {mod_id}: missing={want - got} extra={got - want}")
    for e in entries:
        if not e["path"].startswith(f"{mod_id}/localization/"):
            raise SystemExit(f"{mod_id}: bad internal path {e['path']} "
                             f"(must be {mod_id}/localization/<lang>/<file>.json)")
    print(f"  verified {len(entries)} entries in {mod_id}.pck")


def archive(mod_id, manifest):
    os.makedirs(DIST, exist_ok=True)
    target = os.path.join(DIST, f"{mod_id}-{manifest['version']}.zip")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        base = os.path.join(BUILD, mod_id)
        for name in sorted(os.listdir(base)):
            z.write(os.path.join(base, name), f"mods/{mod_id}/{name}")
        for doc in ("README.txt", "LICENSE"):
            p = os.path.join(ROOT, doc)
            if os.path.exists(p):
                z.write(p, doc)
    print(f"  -> {os.path.relpath(target, ROOT)}")


def build_bundle(branch):
    """Merge every pack under src/mods/ into one 'install everything' pack."""
    mods_root = os.path.join(SRC, "mods")
    if not os.path.isdir(mods_root):
        return None
    merged = {}
    sources = 0
    for pack in sorted(os.listdir(mods_root)):
        loc = os.path.join(mods_root, pack, "localization", "ara")
        if not os.path.isdir(loc):
            continue
        sources += 1
        for path in sorted(os.listdir(loc)):
            if path.endswith(".json"):
                with open(os.path.join(loc, path), encoding="utf-8") as fh:
                    merged.setdefault(path, {}).update(json.load(fh))
    if not merged:
        return None
    mod_id = "ArabicModsBundle"
    out = os.path.join(BUILD, mod_id)
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    files = [(f"{mod_id}/localization/ara/{t}", json.dumps(v, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8"))
             for t, v in merged.items()]
    sts2pck.write_pck(os.path.join(out, mod_id + ".pck"), files)
    manifest = {
        "id": mod_id,
        "name": f"Arabic — Mod Packs Bundle ({sources} mods)",
        "author": "abdullah",
        "description": "كل حزم تعريب المودات في مود واحد. ثبّت هذا إن أردت كل شيء، أو ثبّت حزمة كل مود على حدة.",
        "version": game_version(branch),
        "min_game_version": game_version(branch),
        "has_pck": True, "has_dll": False, "dependencies": [],
        "affects_gameplay": False,
    }
    with open(os.path.join(out, mod_id + ".json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    verify(out, mod_id, [(p, b"") for p, _ in files])
    archive(mod_id, manifest)
    print(f"bundle: {sources} mod packs, {len(files)} tables")
    return mod_id


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    install = "--install" in sys.argv
    branch = sys.argv[sys.argv.index("--branch") + 1] if "--branch" in sys.argv else branchlib.DEFAULT_BRANCH
    if "--require-complete" in sys.argv:
        gate = subprocess.run([sys.executable, os.path.join(HERE, "coverage.py"),
                               "--branch", branch, "--require", "100"],
                              capture_output=True, text=True)
        tail = [l for l in gate.stdout.strip().splitlines() if l.strip()][-1:]
        print(f"coverage: {tail[0] if tail else 'no output'}")
        if gate.returncode == 1:
            print(gate.stdout)
            raise SystemExit("build stopped: the pack is not complete for this branch "
                             "(run tools/todo.py to see what is missing)")
    if "--no-verify" not in sys.argv:
        # refuse to package Arabic that no longer matches the English it came from
        cmd = [sys.executable, os.path.join(HERE, "verify.py"), "--branch", branch]
        if "--allow-changed" in sys.argv:
            cmd.append("--allow-changed")
        gate = subprocess.run(cmd, capture_output=True, text=True)
        tail = [l for l in gate.stdout.strip().splitlines() if l.strip()][-1:]
        print(f"verify: {tail[0] if tail else 'no output'}")
        if gate.returncode != 0:
            print(gate.stdout)
            hint = ("reworded English only: pass --allow-changed if you have re-read them"
                    if gate.returncode == 2 else
                    "the game changed under the translation: fix the Arabic, then re-record")
            raise SystemExit(f"build stopped — {hint} (or pass --no-verify to override)")
    args = [a for a in args if a != branch]
    mods_root = os.path.join(SRC, "mods")
    mod_packs = []
    if os.path.isdir(mods_root) and ("--mods" in sys.argv or "--bundle" in sys.argv):
        mod_packs = [os.path.join("mods", p) for p in sorted(os.listdir(mods_root))
                     if os.path.exists(os.path.join(mods_root, p, "mod.json"))]
    packs = args or [p for p in sorted(os.listdir(SRC))
                     if os.path.isdir(os.path.join(SRC, p))
                     and os.path.exists(os.path.join(SRC, p, "mod.json"))]
    packs = packs + mod_packs
    built = []
    for pack in packs:
        print(f"[{pack}]  (game {branch}, version {game_version(branch)})")
        mod_id, manifest = stage(pack, branch)
        archive(mod_id, manifest)
        built.append((mod_id, manifest))
    if install:
        os.makedirs(GAME_MODS, exist_ok=True)
        for mod_id, _ in built:
            dest = os.path.join(GAME_MODS, mod_id)
            if os.path.isdir(dest):
                shutil.rmtree(dest)
            shutil.copytree(os.path.join(BUILD, mod_id), dest)
            print(f"installed -> {dest}")
    if "--bundle" in sys.argv:
        build_bundle(branch)
    print(f"built {len(built)} pack(s)")


if __name__ == "__main__":
    main()
