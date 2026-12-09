#!/usr/bin/env python3
"""Generate Hextech-style relic icons (128×128 RGBA) for the HextechDownfall runes."""
import os
from PIL import Image, ImageDraw

OUT = "/home/updullah/Documents/Projects/STS2-Arabic/tools/dll/HextechDownfall/icons"
S = 128

# character palettes: (frame, glow, glyph)
PALETTE = {
    "automaton": ((64, 110, 160), (120, 200, 255), (235, 245, 255)),
    "awakened":  ((120, 70, 140), (190, 120, 230), (245, 230, 255)),
    "champ":     ((150, 70, 60),  (230, 130, 90),  (255, 235, 220)),
    "guardian":  ((70, 110, 90),  (130, 210, 160), (230, 255, 240)),
    "hermit":    ((90, 80, 60),   (200, 170, 100), (255, 245, 215)),
    "hexaghost": ((60, 90, 130),  (110, 180, 255), (225, 240, 255)),
    "slime":     ((60, 110, 70),  (140, 220, 120), (235, 255, 225)),
    "snecko":    ((90, 60, 110),  (170, 120, 220), (240, 230, 255)),
}

GLYPHS = ["bolt", "gear", "shield", "eye", "flame", "drop", "spiral", "skull"]


def hexagon(draw, cx, cy, r, fill=None, outline=None, width=3):
    import math
    pts = [(cx + r * math.cos(math.radians(60 * i - 30)),
            cy + r * math.sin(math.radians(60 * i - 30))) for i in range(6)]
    draw.polygon(pts, fill=fill, outline=outline, width=width)


def draw_glyph(d, kind, c, col, w):
    x, y = c
    if kind == "bolt":
        d.polygon([(x + 6, y - 34), (x - 14, y + 4), (x + 2, y + 4), (x - 6, y + 34),
                   (x + 16, y - 8), (x, y - 8)], fill=col)
    elif kind == "gear":
        d.ellipse([x - 20, y - 20, x + 20, y + 20], outline=col, width=w)
        for i in range(8):
            import math
            a = math.radians(45 * i)
            d.line([(x + 20 * math.cos(a), y + 20 * math.sin(a)),
                    (x + 30 * math.cos(a), y + 30 * math.sin(a))], fill=col, width=w)
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=col)
    elif kind == "shield":
        d.polygon([(x, y - 30), (x + 24, y - 16), (x + 24, y + 8), (x, y + 32),
                   (x - 24, y + 8), (x - 24, y - 16)], outline=col, width=w)
        d.line([(x, y - 12), (x, y + 16)], fill=col, width=w)
    elif kind == "eye":
        d.arc([x - 30, y - 18, x + 30, y + 18], 0, 180, fill=col, width=w)
        d.arc([x - 30, y - 18, x + 30, y + 18], 180, 360, fill=col, width=w)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=col)
    elif kind == "flame":
        d.polygon([(x, y - 32), (x + 18, y - 2), (x + 10, y + 24), (x - 10, y + 24),
                   (x - 18, y - 2)], fill=col)
        d.polygon([(x, y - 8), (x + 8, y + 12), (x - 8, y + 12)], fill=(0, 0, 0, 90))
    elif kind == "drop":
        d.polygon([(x, y - 32), (x + 20, y + 4), (x, y + 30), (x - 20, y + 4)], fill=col)
    elif kind == "spiral":
        import math
        pts = []
        for i in range(90):
            t = i / 12.0
            r = 4 + 2.2 * t
            pts.append((x + r * math.cos(t), y + r * math.sin(t)))
        d.line(pts, fill=col, width=w)
    elif kind == "skull":
        d.ellipse([x - 22, y - 26, x + 22, y + 14], fill=col)
        d.rectangle([x - 12, y + 8, x + 12, y + 26], fill=col)
        d.ellipse([x - 13, y - 12, x - 3, y - 2], fill=(0, 0, 0, 200))
        d.ellipse([x + 3, y - 12, x + 13, y - 2], fill=(0, 0, 0, 200))


def make(char, glyph, path):
    frame, glow, ink = PALETTE[char]
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # soft glow behind the gem
    for r in range(58, 30, -4):
        a = int(38 * (58 - r) / 28)
        d.ellipse([S/2 - r, S/2 - r, S/2 + r, S/2 + r], fill=(*glow, a))
    # gem body
    hexagon(d, S/2, S/2, 50, fill=(*frame, 255), outline=(*glow, 255), width=3)
    hexagon(d, S/2, S/2, 40, fill=(*[int(c*0.55) for c in frame], 255), outline=None)
    draw_glyph(d, glyph, (S/2, S/2), (*ink, 255), 5)
    img.save(path)


RUNES = [
    ("automaton", "automatonOverclockRune", "bolt"),
    ("automaton", "automatonEncodeSurgeRune", "gear"),
    ("automaton", "automatonBronzeAegisRune", "shield"),
    ("awakened", "awakenedAshRiteRune", "flame"),
    ("awakened", "awakenedSecondBreathRune", "spiral"),
    ("awakened", "awakenedChoirOfOneRune", "eye"),
    ("champ", "champStanceMasteryRune", "shield"),
    ("champ", "champCrowdRoarRune", "flame"),
    ("champ", "champFinishersGraceRune", "bolt"),
    ("guardian", "guardianGemPolishRune", "gear"),
    ("guardian", "guardianModeShiftRune", "spiral"),
    ("guardian", "guardianBulwarkProtocolRune", "shield"),
    ("hermit", "hermitCurseLedgerRune", "skull"),
    ("hermit", "hermitDeadOnFocusRune", "eye"),
    ("hermit", "hermitPactRune", "flame"),
    ("hexaghost", "hexaghostKindlingRune", "flame"),
    ("hexaghost", "hexaghostDividersMarkRune", "gear"),
    ("hexaghost", "hexaghostSixthFlameRune", "spiral"),
    ("slime", "slimeSplitRune", "drop"),
    ("slime", "slimeAbsorbRune", "spiral"),
    ("slime", "slimeGoopArmorRune", "shield"),
    ("snecko", "sneckoConfusionEngineRune", "spiral"),
    ("snecko", "sneckoShedSkinRune", "drop"),
    ("snecko", "sneckoSerpentsGazeRune", "eye"),
]

os.makedirs(OUT, exist_ok=True)
for char, name, glyph in RUNES:
    make(char, glyph, os.path.join(OUT, name + ".png"))
print(f"generated {len(RUNES)} icons -> {OUT}")
