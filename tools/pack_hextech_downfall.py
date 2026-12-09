#!/usr/bin/env python3
"""Package the HextechDownfall bridge mod: DLL + localization (en/ara) + relic icons."""
import json, os, re, shutil, subprocess, sys

ROOT = "/home/updullah/Documents/Projects/STS2-Arabic"
sys.path.insert(0, f"{ROOT}/tools")
import sts2pck

GAME = "/home/updullah/.local/share/Steam/steamapps/common/Slay the Spire 2"
HEXTECH = "/home/updullah/.local/share/Steam/steamapps/workshop/content/2868840/3747501308"
MOD_ID = "HextechDownfall"
SRC = f"{ROOT}/tools/dll/{MOD_ID}"
VERSION = "0.2.0"

# class, icon, EN title, AR title, turns, extra cards, EN flavor, AR flavor
ROSTER = [
    ("AutomatonOverclockRune", "automatonOverclockRune", "Overclock", "فرط التحميل", [1], 1,
     "The machine never sleeps, and neither does its cooling fan.", "الآلة لا تنام، ومروحة تبريدها لا تنام معها."),
    ("AutomatonEncodeSurgeRune", "automatonEncodeSurgeRune", "Encode Surge", "دفعة الترميز", [1, 2], 1,
     "Two commands, one breath.", "أمران في نفَس واحد."),
    ("AutomatonBronzeAegisRune", "automatonBronzeAegisRune", "Bronze Aegis", "المتراس البرونزي", [1], 2,
     "Plates slide into place before the first blow lands.", "تصطفّ الصفائح قبل أن تهبط الضربة الأولى."),
    ("AwakenedAshRiteRune", "awakenedAshRiteRune", "Ash Rite", "طقس الرماد", [1], 1,
     "What burned once still remembers its shape.", "ما احترق مرة يتذكّر شكله."),
    ("AwakenedSecondBreathRune", "awakenedSecondBreathRune", "Second Breath", "نفَس ثانٍ", [2], 2,
     "Death was only the first draft.", "الموت كان المسوّدة الأولى فقط."),
    ("AwakenedChoirOfOneRune", "awakenedChoirOfOneRune", "Choir of One", "جوقة الواحد", [], 1,
     "Every voice in the choir is the same voice.", "كل صوت في الجوقة هو الصوت نفسه."),
    ("ChampStanceMasteryRune", "champStanceMasteryRune", "Stance Mastery", "إتقان الوقفة", [1], 1,
     "The crowd remembers the first stance you hold.", "الجمهور يتذكّر أول وقفة تثبت عليها."),
    ("ChampCrowdRoarRune", "champCrowdRoarRune", "Crowd Roar", "هدير الجمهور", [1, 2, 3], 1,
     "Three rounds, three roars.", "ثلاث جولات، ثلاث هدّات."),
    ("ChampFinishersGraceRune", "champFinishersGraceRune", "Finisher's Grace", "رشاقة الختام", [3], 2,
     "Save the flourish for the third bell.", "احفظ اللمسة الأخيرة لجرس الجولة الثالثة."),
    ("GuardianGemPolishRune", "guardianGemPolishRune", "Gem Polish", "صقل الجوهرة", [1], 1,
     "A cut gem reflects the whole fight.", "الجوهرة المصقولة تعكس المعركة كلها."),
    ("GuardianModeShiftRune", "guardianModeShiftRune", "Mode Shift", "تبديل النمط", [2], 2,
     "Change the mode, change the rules.", "غيّر النمط، تتغيّر القواعد."),
    ("GuardianBulwarkProtocolRune", "guardianBulwarkProtocolRune", "Bulwark Protocol", "بروتوكول المتراس", [1], 2,
     "Protocol one: do not fall.", "البروتوكول الأول: لا تسقط."),
    ("HermitCurseLedgerRune", "hermitCurseLedgerRune", "Curse Ledger", "سجل الأعباء", [1], 1,
     "Every debt is written twice.", "كل دَين يُكتب مرتين."),
    ("HermitDeadOnFocusRune", "hermitDeadOnFocusRune", "Dead-On Focus", "تركيز المنتصف", [1], 2,
     "The middle of the hand is the middle of the world.", "وسط اليد هو وسط العالم."),
    ("HermitPactRune", "hermitPactRune", "Hermit's Pact", "ميثاق الناسك", [1, 2], 1,
     "Signed in soot, honoured in silence.", "مكتوب بالسخام، ويُوفى في الصمت."),
    ("HexaghostKindlingRune", "hexaghostKindlingRune", "Kindling", "إشعال", [1], 1,
     "Six flames wait for one spark.", "ستة ألسنة لهب تنتظر شرارة واحدة."),
    ("HexaghostDividersMarkRune", "hexaghostDividersMarkRune", "Divider's Mark", "سمة القاسم", [2], 2,
     "Divide the round in half and take both halves.", "اقسم الجولة نصفين وخذ النصفين."),
    ("HexaghostSixthFlameRune", "hexaghostSixthFlameRune", "Sixth Flame", "اللهب السادس", [1, 2, 3, 4, 5, 6], 1,
     "The sixth flame never goes out.", "اللهب السادس لا ينطفئ."),
    ("SlimeSplitRune", "slimeSplitRune", "Split", "انشقاق", [1], 2,
     "Two of me is still one of me.", "اثنان مني ما زالا واحدًا مني."),
    ("SlimeAbsorbRune", "slimeAbsorbRune", "Absorb", "امتصاص", [2], 1,
     "Everything that hits me becomes me.", "كل ما يضربني يصبح منّي."),
    ("SlimeGoopArmorRune", "slimeGoopArmorRune", "Goop Armor", "درع الوحل", [1, 2], 1,
     "Sticky, heavy, and very hard to break.", "لزج وثقيل وعصيّ على الكسر."),
    ("SneckoConfusionEngineRune", "sneckoConfusionEngineRune", "Confusion Engine", "محرك الارتباك", [], 1,
     "Order is just confusion with better manners.", "النظام ليس إلا ارتباكًا أحسن التصرّف."),
    ("SneckoShedSkinRune", "sneckoShedSkinRune", "Shed Skin", "سلخ الجلد", [1], 2,
     "Leave the old skin where it can be found.", "اترك الجلد القديم حيث يمكن أن يُوجد."),
    ("SneckoSerpentsGazeRune", "sneckoSerpentsGazeRune", "Serpent's Gaze", "نظرة الأفعى", [3], 1,
     "It has already decided how this ends.", "لقد قرّرت النهاية مسبقًا."),
]


def entry_of(cls: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", cls).upper()


def describe_en(turns, cards):
    plural = "cards" if cards > 1 else "card"
    if not turns:
        return f"Every turn, draw [blue]{cards}[/blue] additional {plural}."
    if len(turns) == 1:
        return f"On turn [blue]{turns[0]}[/blue], draw [blue]{cards}[/blue] additional {plural}."
    if turns == list(range(turns[0], turns[-1] + 1)):
        return (f"On turns [blue]{turns[0]}–{turns[-1]}[/blue], draw "
                f"[blue]{cards}[/blue] additional {plural}.")
    joined = "[/blue], [blue]".join(str(t) for t in turns)
    return f"On turns [blue]{joined}[/blue], draw [blue]{cards}[/blue] additional {plural}."


def describe_ar(turns, cards):
    if cards == 1:
        noun = "بطاقة إضافية"
    elif cards == 2:
        noun = "بطاقتين إضافيتين"
    else:
        noun = f"{cards} بطاقات إضافية"
    if not turns:
        return f"كل دور، اسحب [blue]{cards}[/blue] {noun}."
    if len(turns) == 1:
        return f"في الدور [blue]{turns[0]}[/blue]، اسحب [blue]{cards}[/blue] {noun}."
    if turns == list(range(turns[0], turns[-1] + 1)):
        return f"في الأدوار [blue]{turns[0]}–{turns[-1]}[/blue]، اسحب [blue]{cards}[/blue] {noun}."
    joined = "[/blue] و[blue]".join(str(t) for t in turns)
    return f"في الأدوار [blue]{joined}[/blue]، اسحب [blue]{cards}[/blue] {noun}."


LOC = {"eng": {}, "ara": {}}
for cls, icon, en_t, ar_t, turns, cards, en_f, ar_f in ROSTER:
    key = entry_of(cls)
    LOC["eng"][f"{key}.title"] = en_t
    LOC["eng"][f"{key}.description"] = describe_en(turns, cards)
    LOC["eng"][f"{key}.flavor"] = en_f
    LOC["ara"][f"{key}.title"] = ar_t
    LOC["ara"][f"{key}.description"] = describe_ar(turns, cards)
    LOC["ara"][f"{key}.flavor"] = ar_f


# ---- enemy hexes ----------------------------------------------------------
HEXES = [
    ("DownfallVeilHexRelic", "DownfallVeilHexPower", "hexVeil",
     "Twilight Veil", "حجاب الغسق",
     "Enemies deal [blue]{Amount}[/blue] additional damage.",
     "يلحق الأعداء [blue]{Amount}[/blue] ضررًا إضافيًا."),
    ("DownfallEmberHexRelic", "DownfallEmberHexPower", "hexEmber",
     "Ember Guard", "درع الجمر",
     "Enemies gain [blue]{Amount}[/blue] additional [gold]Block[/gold].",
     "يكسب الأعداء [blue]{Amount}[/blue] [gold]درعًا[/gold] إضافيًا."),
    ("DownfallIronOathHexRelic", "DownfallIronOathHexPower", "hexIronOath",
     "Iron Oath", "قَسَم الحديد",
     "Enemies take [blue]{Amount}[/blue] less damage.",
     "يتلقّى الأعداء ضررًا أقل بمقدار [blue]{Amount}[/blue]."),
]

for relic_cls, power_cls, icon, en_t, ar_t, en_d, ar_d in HEXES:
    rkey = entry_of(relic_cls)
    pkey = entry_of(power_cls)
    stem = relic_cls[0].lower() + relic_cls[1:]
    LOC["eng"][f"{rkey}.title"] = en_t
    LOC["eng"][f"{rkey}.enemyDescription"] = en_d
    LOC["eng"][f"{stem}.enemyDescription"] = en_d
    LOC["eng"][f"{pkey}.title"] = en_t
    LOC["eng"][f"{pkey}.description"] = en_d
    LOC["ara"][f"{rkey}.title"] = ar_t
    LOC["ara"][f"{rkey}.enemyDescription"] = ar_d
    LOC["ara"][f"{stem}.enemyDescription"] = ar_d
    LOC["ara"][f"{pkey}.title"] = ar_t
    LOC["ara"][f"{pkey}.description"] = ar_d

# ---- build the dll --------------------------------------------------------
env = dict(os.environ, DOTNET_ROOT=os.path.expanduser("~/.dotnet-local"),
           DOTNET_CLI_TELEMETRY_OPTOUT="1")
r = subprocess.run([os.path.expanduser("~/.dotnet-local/dotnet"), "build", "-c", "Release",
                    f"-p:GameDir={GAME}/data_sts2_windows_x86_64", f"-p:HextechDir={HEXTECH}"],
                   cwd=SRC, env=env, capture_output=True, text=True)
if r.returncode != 0:
    print(r.stdout[-2500:])
    sys.exit("dll build failed")
dll = f"{SRC}/bin/Release/net9.0/{MOD_ID}.dll"

# ---- stage + pack ---------------------------------------------------------
out = f"{ROOT}/build/mods/{MOD_ID}"
shutil.rmtree(out, ignore_errors=True)
os.makedirs(out, exist_ok=True)
shutil.copy2(dll, f"{out}/{MOD_ID}.dll")

files = []
for lang, table in LOC.items():
    relics = {k: v for k, v in table.items() if not k.endswith("_POWER.title") and not k.endswith("_POWER.description")}
    powers = {k: v for k, v in table.items() if k.endswith("_POWER.title") or k.endswith("_POWER.description")}
    files.append((f"{MOD_ID}/localization/{lang}/relics.json",
                  json.dumps(relics, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")))
    files.append((f"{MOD_ID}/localization/{lang}/powers.json",
                  json.dumps(powers, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")))
for _, _, _, icon, *_ in HEXES:
    path = f"{SRC}/icons/{icon}.png"
    if os.path.exists(path):
        files.append((f"{MOD_ID}/images/relics/{icon}.png", open(path, "rb").read()))
for _, icon, *_ in ROSTER:
    path = f"{SRC}/icons/{icon}.png"
    if os.path.exists(path):
        files.append((f"{MOD_ID}/images/relics/{icon}.png", open(path, "rb").read()))
sts2pck.write_pck(f"{out}/{MOD_ID}.pck", files)

manifest = {
    "id": MOD_ID,
    "name": "Hextech × Downfall",
    "author": "abdullah",
    "description": "ARAM: Mayhem runes built around Downfall characters.",
    "version": VERSION,
    "min_game_version": "0.114.0",
    "has_pck": True,
    "has_dll": True,
    "dependencies": [{"id": "HextechRunes", "min_version": "0.10.3"}],
    "affects_gameplay": True,
}
json.dump(manifest, open(f"{out}/{MOD_ID}.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)

dest = f"{GAME}/mods/{MOD_ID}"
shutil.rmtree(dest, ignore_errors=True)
shutil.copytree(out, dest)
print(f"packaged {len(ROSTER)} runes, {len(LOC['eng'])} loc keys × 2 languages, "
      f"{len(files)} pck entries -> {dest}")
