#!/usr/bin/env python3
"""Measure how close our Arabic is to another Arabic table.

The point: "لا نكون نسخة من ترجمة فلان" must be a number, not a feeling.
Two references are supported out of the box:

    --ref official   the game's own hidden 'ara' table (build/vanilla/ara)
    --ref hesham     Hesham's Arabic mod (a folder of *.json in English layout)
    --ref <dir>      any folder of <table>.json files

Similarity is measured after normalisation (tashkeel, tatweel, alef/ya/ta-marbuta
variants, punctuation, rich-text tags and {placeholders} removed), with two
metrics: character 3-gram Dice and word Jaccard. The verdict uses the higher of
the two, which is the conservative (pessimistic for us) reading.

Strings shorter than --min-words are excluded from the verdict: a one-word UI
label ("درع" for Block) has exactly one natural Arabic rendering, so counting it
as similarity would push everyone toward bad synonyms. Glossary overlap is a
feature, not copying.

  python3 tools/similarity.py src/base-game [--ref hesham|official|DIR]
                                 [--min-words 3] [--top 15]
"""
import glob
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HESHAM = os.path.expanduser("~/Projects/sts2_study/localization_override/eng")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import branchlib
VANILLA = os.path.join(branchlib.BRANCHES, branchlib.branch_from_argv())

DIACRITICS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
TAGS = re.compile(r"\[[^\]]*\]")
PLACEHOLDERS = re.compile(r"\{[^}]*\}")
KEEP_ARABIC = re.compile(r"[^\u0621-\u064a\s]")


def normalise(text):
    text = TAGS.sub(" ", text)
    text = PLACEHOLDERS.sub(" ", text)
    text = DIACRITICS.sub("", text)
    text = unicodedata.normalize("NFKC", text)
    text = (text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
                .replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي"))
    text = KEEP_ARABIC.sub(" ", text)
    return " ".join(text.split())


def char_ngrams(text, n=3):
    t = text.replace(" ", "")
    return {t[i:i + n] for i in range(max(0, len(t) - n + 1))}


def dice(a, b):
    if not a and not b:
        return 0.0
    return 2 * len(a & b) / (len(a) + len(b))


def jaccard(a, b):
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def load_dir(path):
    out = {}
    for p in glob.glob(os.path.join(path, "*.json")):
        with open(p, encoding="utf-8") as fh:
            out[os.path.basename(p)] = json.load(fh)
    return out


def load_pack(folder, lang="ara"):
    base = os.path.join(folder, "localization", lang)
    if not os.path.isdir(base):
        base = folder
    return load_dir(base)


def load_glossary_terms():
    path = os.path.join(ROOT, "glossary", "glossary.json")
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    words = set()
    for entry in data.get("terms", {}).values():
        words.update(normalise(entry["ar"]).split())
    return words


def strip_terms(text, terms):
    return " ".join(w for w in text.split() if w not in terms)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    pack = args[0]
    ref = "hesham"
    if "--ref" in sys.argv:
        ref = sys.argv[sys.argv.index("--ref") + 1]
    min_words = int(sys.argv[sys.argv.index("--min-words") + 1]) if "--min-words" in sys.argv else 3
    top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 15

    path = {"hesham": HESHAM, "official": os.path.join(VANILLA, "ara")}.get(ref, ref)
    if not os.path.isdir(path):
        sys.exit(f"reference not found: {path}")
    reference = load_dir(path)
    tables = load_pack(pack)
    terms = load_glossary_terms() if "--ignore-terms" in sys.argv else set()

    rows = []
    for name, table in tables.items():
        other = reference.get(name, {})
        for key, value in table.items():
            if key not in other:
                continue
            a, b = normalise(value), normalise(other[key])
            if terms:
                a, b = strip_terms(a, terms), strip_terms(b, terms)
            if not a or not b:
                continue
            rows.append(dict(table=name, key=key, ours=value, theirs=other[key],
                             words=len(a.split()),
                             score=max(dice(char_ngrams(a), char_ngrams(b)),
                                       jaccard(set(a.split()), set(b.split())))))

    if not rows:
        sys.exit("no comparable keys (does the reference share table names?)")

    long_rows = [r for r in rows if r["words"] >= min_words]
    def pct(sub, limit): return 100 * sum(r["score"] > limit for r in sub) / max(1, len(sub))
    avg = 100 * sum(r["score"] for r in long_rows) / max(1, len(long_rows))

    print(f"pack      : {pack}")
    print(f"reference : {ref}  ({path})")
    print(f"compared  : {len(rows)} shared keys (exact-equal text is included)")
    print(f"measurable: {len(long_rows)} strings with >= {min_words} words\n")
    print(f"average similarity        : {avg:.1f}%")
    for limit in (0.40, 0.60, 0.80):
        print(f"above {int(limit*100)}% similarity      : {pct(long_rows, limit):.1f}%  "
              f"({sum(r['score'] > limit for r in long_rows)} strings)")
    exact = sum(1 for r in long_rows if r["score"] > 0.98)
    print(f"effectively identical     : {exact}")
    short = len(rows) - len(long_rows)
    print(f"short labels (<{min_words} words, not judged): {short}")

    print(f"\ntop {top} closest strings:")
    for r in sorted(long_rows, key=lambda r: -r["score"])[:top]:
        print(f"  {r['score']*100:5.1f}%  {r['table']}:{r['key']}")
        print(f"          ours  : {r['ours'][:90]}")
        print(f"          theirs: {r['theirs'][:90]}")


if __name__ == "__main__":
    main()
