#!/usr/bin/env python3
"""Prove that tools/verify.py actually catches a game update.

Builds a fake "next patch" out of the real English tables — one number moved, one
sentence reworded, one key deleted — then asserts the verifier reports each of them,
and that the build gate refuses to package.

  python3 tests/test_verify.py
"""
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(ROOT, "build", "vanilla", "eng")
TMP = "/tmp/sts2-arabic-fake-update"


def build_fixture():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    for name in os.listdir(ENG):
        shutil.copy(os.path.join(ENG, name), os.path.join(TMP, name))
    path = os.path.join(TMP, "powers.json")
    data = json.load(open(path, encoding="utf-8"))
    data["HAUNT_POWER.description"] = data["HAUNT_POWER.description"].replace("3", "4")
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    path = os.path.join(TMP, "relics.json")
    data = json.load(open(path, encoding="utf-8"))
    data["FUNERARY_MASK.description"] = data["FUNERARY_MASK.description"].replace("each", "every")
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    path = os.path.join(TMP, "cards.json")
    data = json.load(open(path, encoding="utf-8"))
    data.pop("SEANCE.title", None)
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def main():
    if not os.path.isdir(ENG):
        sys.exit("run tools/extract_vanilla.py first")
    build_fixture()

    run = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "verify.py"),
                          "--eng-dir", TMP], capture_output=True, text=True)
    out = run.stdout
    checks = {
        "number change detected": "NUMBERS: 1" in out,
        "reword detected": "CHANGED: 1" in out,
        "deleted key detected": "ORPHAN: 1" in out,
        "exit code blocks": run.returncode == 1,
    }
    for label, ok in checks.items():
        print(f"  {'PASS' if ok else 'FAIL'}  {label}")
    if not all(checks.values()):
        print(out)
        sys.exit(1)

    clean = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "verify.py")],
                           capture_output=True, text=True)
    ok_clean = clean.returncode == 0 and "needs review before shipping: 0" in clean.stdout
    print(f"  {'PASS' if ok_clean else 'FAIL'}  real tables verify clean")
    sys.exit(0 if ok_clean else 1)


if __name__ == "__main__":
    main()
