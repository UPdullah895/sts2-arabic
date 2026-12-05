#!/usr/bin/env python3
"""Validate an Arabic translation table against the vanilla English table.

Catches the mistakes that actually break the game in-game:
  * unknown key                  -> the string is dead weight (or a typo)
  * placeholder mismatch         -> SmartFormat throws / shows raw {Braces}
  * rich-text tag mismatch       -> [gold] leaks into the UI
  * plural arity change          -> "Invalid number of plural parameters"
  * dropped newline              -> smashed layout in card text

  python3 tools/validate.py <pack_dir> [--lang ara] [--strict]

<pack_dir> is a folder laid out exactly like the mod pck:
    <pack_dir>/localization/ara/cards.json
or a flat folder of *.json files (then --lang decides the vanilla reference).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import branchlib
BRANCH = branchlib.branch_from_argv()
VANILLA = os.path.join(branchlib.BRANCHES, BRANCH)

PLACEHOLDER = re.compile(r"\{([^{}]+)\}")
TAG = re.compile(r"\[(/?)([a-zA-Z_]+)([^\]]*)\]")
ALLOWED_PLURALS = {1, 2, 3, 6}
# tags that change layout or animate text: losing one of these breaks the look
STRUCTURAL_TAGS = {"font_size", "lb", "rb", "center", "indent", "b", "i", "sine", "jitter",
                   "shake", "thinky_dots", "rainbow", "wave", "tornado", "pulse"}


def load_tables(folder, lang):
    base = os.path.join(folder, "localization", lang)
    if not os.path.isdir(base):
        base = folder
    out = {}
    for name in sorted(os.listdir(base)):
        if name.endswith(".json"):
            with open(os.path.join(base, name), encoding="utf-8") as fh:
                out[name] = json.load(fh)
    return out


def placeholders(text):
    """{Damage:diff()} -> Damage ; {Amount:plural:a|b} -> Amount"""
    return sorted(m.group(1).split(":", 1)[0] for m in PLACEHOLDER.finditer(text))


def plurals(text):
    return sorted(len(m.group(1).split(":plural:", 1)[1].split("|"))
                  for m in PLACEHOLDER.finditer(text) if ":plural:" in m.group(1))


def tags(text):
    return sorted((m.group(1), m.group(2)) for m in TAG.finditer(text))


def _unbalanced(tag_list):
    depth = {}
    for closing, name in tag_list:
        depth[name] = depth.get(name, 0) + (1 if closing else -1)
    return any(v < 0 for v in depth.values()) or any(v != 0 for v in depth.values())


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    pack = args[0]
    lang = "ara"
    if "--lang" in sys.argv:
        lang = sys.argv[sys.argv.index("--lang") + 1]
    strict = "--strict" in sys.argv

    eng_dir = os.path.join(VANILLA, "eng")
    if not os.path.isdir(eng_dir):
        sys.exit("run tools/extract_vanilla.py first (build/vanilla/eng missing)")

    tables = load_tables(pack, lang)
    errors, warnings, checked = [], [], 0
    for name, table in tables.items():
        eng_path = os.path.join(eng_dir, name)
        if not os.path.exists(eng_path):
            errors.append(f"{name}: table does not exist in vanilla")
            continue
        with open(eng_path, encoding="utf-8") as fh:
            eng = json.load(fh)
        for key, value in table.items():
            checked += 1
            if not isinstance(value, str):
                errors.append(f"{name}:{key}: value is {type(value).__name__}, expected string")
                continue
            if key not in eng:
                warnings.append(f"{name}:{key}: key not in vanilla English (new/renamed key?)")
                continue
            src = eng[key]
            if placeholders(src) != placeholders(value):
                errors.append(f"{name}:{key}: placeholders {placeholders(value)} != {placeholders(src)}")
            src_tags, got_tags = tags(src), tags(value)
            if _unbalanced(got_tags):
                errors.append(f"{name}:{key}: unclosed rich-text tag in translation")
            structural = {t for t in src_tags + got_tags if t[1] in STRUCTURAL_TAGS}
            if structural and src_tags != got_tags:
                errors.append(f"{name}:{key}: structural tags differ\n    src={src_tags}\n    got={got_tags}")
            elif src_tags != got_tags:
                warnings.append(f"{name}:{key}: colour/emphasis tags differ")
            if plurals(src) != plurals(value):
                errors.append(f"{name}:{key}: plural forms {plurals(value)} != {plurals(src)}")
            for arity in plurals(value):
                if arity not in ALLOWED_PLURALS:
                    errors.append(f"{name}:{key}: plural arity {arity} not supported "
                                  f"(ArabicPluralRule allows {sorted(ALLOWED_PLURALS)})")
            if src.count("\n") != value.count("\n"):
                warnings.append(f"{name}:{key}: newline count {value.count(chr(10))} != {src.count(chr(10))}")
            if value.strip() == src.strip():
                warnings.append(f"{name}:{key}: still identical to English")
            if re.search(r"[A-Za-z]{3,}", value) and not re.search(r"[A-Za-z]{3,}", src):
                warnings.append(f"{name}:{key}: unexpected Latin text in translation")

    print(f"checked {checked} strings in {len(tables)} table(s) for '{lang}'")
    for w in warnings:
        print("  warn  " + w)
    for e in errors:
        print("  ERROR " + e)
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    raise SystemExit(1 if errors or (strict and warnings) else 0)


if __name__ == "__main__":
    main()
