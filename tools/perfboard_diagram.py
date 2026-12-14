"""Perfboard how-to frames (5x7 cm, 18 x 24 holes) for the assembly manual.

    python tools/perfboard_diagram.py [out_dir]   # default images/assembly/manual

Writes perfboard_1..7.png and perfboard.gif. Frame 1 is the top view; the
rest are the underside (mirrored left-right), where the wiring goes.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[1] / "images" / "assembly" / "manual")
COLS = "ABCDEFGHIJKLMNOPQR"
NC, NR = 18, 24
P = 44
MX, MY = 330, 210
W, H = MX * 2 + P * (NC - 1) + 40, MY + P * (NR - 1) + 400


def F(s, b=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf", s)


RED, BLK, YEL, GRN = (220, 30, 30), (30, 30, 30), (230, 170, 0), (20, 150, 60)


def xy(col, row, under):
    c = COLS.index(col)
    if under:
        c = NC - 1 - c
    return MX + c * P, MY + (row - 1) * P


# pins (top-view columns)
NANO_L = ["D13", "3V3", "AREF", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "5V", "RST", "GND", "VIN"]
NANO_R = ["D12", "D11", "D10", "D9", "D8", "D7", "D6", "D5", "D4", "D3", "D2", "GND", "RST", "RX0", "TX1"]
DF_BOT = ["VCC", "RX", "TX", "DAC_R", "DAC_L", "SPK1", "GND", "SPK2"]
DF_TOP = ["BUSY", "USB-", "USB+", "ADK2", "ADK1", "IO2", "GND", "IO1"]


def pin(name):
    if name.startswith("N:"):
        n = name[2:]
        if n in NANO_L:
            return "L", NANO_L.index(n) + 1
        return "R", NANO_R.index(n) + 1
    n = name[2:]
    return COLS[1 + DF_BOT.index(n)], 24


def base(title, sub, under=True):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    d.text((40, 30), title, font=F(40, True), fill=BLK)
    d.text((40, 90), sub, font=F(26), fill=(70, 70, 70))
    x0, y0 = xy("A", 1, under)
    x1, y1 = xy("R", 24, under)
    lo, hi = min(x0, x1), max(x0, x1)
    d.rounded_rectangle((lo - 40, y0 - 40, hi + 40, y1 + 40), 12, fill=(40, 70, 140))
    for ci, c in enumerate(COLS):
        x, _ = xy(c, 1, under)
        d.text((x, y0 - 62), c, font=F(18), fill=(90, 90, 90), anchor="mm")
        for r in range(1, NR + 1):
            x, y = xy(c, r, under)
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(200, 200, 205))
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(40, 70, 140))
    for r in range(1, NR + 1):
        x, y = xy("A", r, under)
        d.text((x + (60 if under else -60), y), str(r), font=F(18), fill=(90, 90, 90), anchor="mm")
    # module outlines
    def outline(c0, c1, r0, r1, label, fill):
        xa, ya = xy(c0, r0, under)
        xb, yb = xy(c1, r1, under)
        box = (min(xa, xb) - 20, ya - 20, max(xa, xb) + 20, yb + 20)
        if under:
            d.rectangle(box, outline=fill, width=4)
        else:
            d.rectangle(box, fill=fill)
        d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), label, font=F(30, True),
               fill=fill if under else "white", anchor="mm")
    outline("L", "R", 1, 15, "Nano", (90, 150, 230))
    outline("B", "I", 17, 24, "DFPlayer", (120, 120, 120))
    # pin dots for modules
    for i in range(15):
        for c in ("L", "R"):
            x, y = xy(c, i + 1, under)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(235, 215, 120), outline=BLK)
    for i in range(8):
        for r in (17, 24):
            x, y = xy(COLS[1 + i], r, under)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(235, 215, 120), outline=BLK)
    return im, d


def tag(d, name, under, dx=0, dy=0, col=BLK):
    c, r = pin(name)
    x, y = xy(c, r, under)
    lbl = name[2:]
    f = F(20, True)
    bb = d.textbbox((x + dx, y + dy), lbl, font=f, anchor="mm")
    d.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill="white", outline=col, width=2)
    d.text((x + dx, y + dy), lbl, font=f, fill=col, anchor="mm")


def rail(d, c, r0, r1, col, under, label):
    xa, ya = xy(c, r0, under)
    _, yb = xy(c, r1, under)
    d.line((xa, ya, xa, yb), fill=(200, 200, 200), width=8)
    d.line((xa, ya, xa, yb), fill=col, width=4)
    for r in range(r0, r1 + 1, 3):
        x, y = xy(c, r, under)
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(190, 190, 195), outline=col, width=3)
    off = -1 if col == RED else 1
    d.text((xa + off * 70, ya - 20), label, font=F(22, True), fill=col, anchor="mm",
           stroke_width=3, stroke_fill="white")


def jumper(d, pts, col, under):
    P2 = [xy(c, r, under) for c, r in pts]
    d.line(P2, fill=col, width=9, joint="curve")
    for x, y in (P2[0], P2[-1]):
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(190, 190, 195), outline=col, width=4)


def caption(d, lines):
    y = MY + P * (NR - 1) + 140
    for ln in lines:
        d.text((40, y), ln, font=F(26), fill=BLK)
        y += 38


frames = []

# 1 top view
im, d = base("1. Your board, from the TOP", "Parts side up. Nano and DFPlayer placed, not soldered yet.", under=False)
caption(d, ["All the wiring goes on the UNDERSIDE.",
            "Flip the board over left-to-right (like turning a page).",
            "Then the Nano is on the LEFT and the DFPlayer bottom-RIGHT."])
frames.append(im)

# 2 underside
im, d = base("2. Flipped over: the UNDERSIDE", "Every picture from here on is this view.")
for n in ("N:5V", "N:GND"):
    tag(d, n, True, dx=-60)
for n in ("N:D10", "N:D11", "N:GND"):
    pass
tag(d, "N:D10", True, dx=60)
tag(d, "N:D11", True, dx=60)
for n in ("D:VCC", "D:TX", "D:RX", "D:GND"):
    tag(d, n, True, dy=50)
caption(d, ["The yellow dots are the module pins you soldered (trimmed short).",
            "Pin names here are for this flipped view. Double-check against the",
            "labels printed on the Nano before you solder anything to it.",
            "DFPlayer: VCC is the corner pin nearest the SD card on the long",
            "row by the board edge; its GND pins beep to the SD card's metal case."])
frames.append(im)

# 3 rails
im, d = base("3. Two bare wires = the power rails", "A rail is just a long wire that many things can connect to.")
rail(d, "D", 2, 14, RED, True, "+5 V rail")
rail(d, "B", 2, 14, BLK, True, "GND rail")
caption(d, ["Straighten two bare wires (cut resistor legs or stripped solid wire).",
            "Lay one along column D and one along column B, rows 2-14.",
            "Solder each one to a hole pad every 3 holes (grey dots). That's it.",
            "Mark them on the top side: + for column D, - for column B."])
frames.append(im)

# 4 power jumpers
im, d = base("4. Power wires to the rails", "Use INSULATED wire: strip 3 mm at each end only.")
rail(d, "D", 2, 14, RED, True, "+5 V rail")
rail(d, "B", 2, 14, BLK, True, "GND rail")
jumper(d, [("L", 12), ("D", 12)], RED, True)
jumper(d, [("L", 14), ("B", 14)], BLK, True)
jumper(d, [("B", 24), ("A", 22), ("A", 16), ("D", 14)], RED, True)
jumper(d, [("H", 24), ("J", 22), ("J", 18), ("B", 15), ("B", 14)], BLK, True)
tag(d, "N:5V", True, dx=-60, col=RED)
tag(d, "N:GND", True, dx=-60)
tag(d, "D:VCC", True, dy=50, col=RED)
tag(d, "D:GND", True, dy=50)
caption(d, ["Red: Nano 5V -> +5 V rail, DFPlayer VCC -> +5 V rail.",
            "Black: Nano GND -> GND rail, DFPlayer GND -> GND rail.",
            "Solder each wire end onto the pin stub or straight onto the rail wire.",
            "Insulated wires may cross a rail; bare wire never may."])
frames.append(im)

# 5 data
im, d = base("5. The two data wires", "Nano D10 -> DFPlayer TX.  Nano D11 -> 1 kΩ -> DFPlayer RX.")
rail(d, "D", 2, 14, RED, True, "+5 V rail")
rail(d, "B", 2, 14, BLK, True, "GND rail")
jumper(d, [("L", 12), ("D", 12)], (240, 150, 150), True)
jumper(d, [("L", 14), ("B", 14)], (150, 150, 150), True)
jumper(d, [("B", 24), ("A", 22), ("A", 16), ("D", 14)], (240, 150, 150), True)
jumper(d, [("H", 24), ("J", 22), ("J", 18), ("B", 15), ("B", 14)], (150, 150, 150), True)
jumper(d, [("R", 3), ("P", 5), ("O", 16), ("D", 16), ("D", 24)], YEL, True)
# resistor G6-G10 (body between)
xa, ya = xy("G", 6, True)
_, yb = xy("G", 10, True)
jumper(d, [("R", 2), ("N", 1), ("H", 1), ("G", 6)], GRN, True)
d.line((xa, ya, xa, yb), fill=(150, 150, 150), width=4)
d.rounded_rectangle((xa - 16, ya + 40, xa + 16, yb - 40), 8, fill=(215, 190, 140), outline=BLK, width=2)
for k, c in enumerate([(120, 70, 20), BLK, RED]):
    yy = ya + 60 + k * 16
    d.line((xa - 16, yy, xa + 16, yy), fill=c, width=6)
d.text((xa + 50, (ya + yb) / 2), "1 kΩ", font=F(22, True), fill=BLK, anchor="lm")
jumper(d, [("G", 10), ("F", 12), ("C", 20), ("C", 24)], GRN, True)
tag(d, "N:D10", True, dx=60, col=(160, 110, 0))
tag(d, "N:D11", True, dx=60, col=GRN)
tag(d, "D:TX", True, dy=50, col=(160, 110, 0))
tag(d, "D:RX", True, dy=50, col=GRN)
caption(d, ["Yellow: D10 straight to DFPlayer TX.",
            "Green: D11 to one leg of the 1 kΩ resistor; other leg to DFPlayer RX.",
            "The resistor goes through two holes in column G (legs on the underside).",
            "Then: continuity check, +5 V rail to GND rail must NOT beep."])
frames.append(im)


GHOST = [(("L", 12), ("D", 12)), (("L", 14), ("B", 14))]


def ghosts(d):
    rail(d, "D", 2, 14, RED, True, "+5 V rail")
    rail(d, "B", 2, 14, BLK, True, "GND rail")


def part_box(d, c0, r0, c1, r1, label, col):
    xa, ya = xy(c0, r0, True)
    xb, yb = xy(c1, r1, True)
    box = (min(xa, xb) - 18, min(ya, yb) - 18, max(xa, xb) + 18, max(ya, yb) + 18)
    d.rectangle(box, outline=col, width=4)
    d.text((box[0] - 8, (box[1] + box[3]) / 2), label, font=F(20, True), fill=col, anchor="rm",
           stroke_width=3, stroke_fill="white")


def ntag(d, c, r, lbl, col, dx=60):
    x, y = xy(c, r, True)
    f = F(20, True)
    bb = d.textbbox((x + dx, y), lbl, font=f, anchor="mm")
    d.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill="white", outline=col, width=2)
    d.text((x + dx, y), lbl, font=f, fill=col, anchor="mm")


# 6 power-in + cap + LED plug
im, d = base("6. USB-C power, big capacitor, LED plug", "Parts go in from the TOP, solder underneath (outlines = parts on top).")
ghosts(d)
# cap legs D3(+) B3(-)
part_box(d, "D", 3, "B", 3, "1000 µF", (0, 90, 160))
for c in ("D", "B"):
    x, y = xy(c, 3, True)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), outline=(0, 90, 160), width=5)
# USB-C jack leads (jack already through the right wall) soldered onto the rails
xr, _ = xy("A", 1, True)
for c, r, col in (("D", 6, RED), ("B", 7, BLK)):
    x, y = xy(c, r, True)
    d.line((x, y, xr + 70, y), fill=col, width=9)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(190, 190, 195), outline=col, width=4)
_, y6 = xy("D", 6, True)
d.text((xr + 80, y6 + 22), "from the USB-C jack", font=F(20, True), fill=(120, 0, 160), anchor="lm")
d.text((xr + 80, y6 + 48), "(already in the wall)", font=F(18), fill=(120, 0, 160), anchor="lm")
# LED 3-pin header C9 C10 C11
part_box(d, "C", 9, "C", 11, "LED plug", (0, 130, 120))
jumper(d, [("C", 9), ("D", 9)], RED, True)
jumper(d, [("C", 10), ("B", 10)], BLK, True)
# 330 ohm E11-H11 on top, wire H11 -> Nano D6 (R7)
xa, ya = xy("E", 11, True)
xb, _ = xy("H", 11, True)
d.line((xa, ya, xb, ya), fill=(150, 150, 150), width=4)
lo, hi = min(xa, xb), max(xa, xb)
d.rounded_rectangle((lo + 30, ya - 14, hi - 30, ya + 14), 8, fill=(215, 190, 140), outline=BLK, width=2)
d.text(((lo + hi) / 2, ya - 34), "330 Ω", font=F(20, True), fill=BLK, anchor="mm",
       stroke_width=3, stroke_fill="white")
jumper(d, [("C", 11), ("E", 11)], (0, 130, 120), True)
jumper(d, [("H", 11), ("J", 9), ("R", 7)], (0, 130, 120), True)
ntag(d, "R", 7, "D6", (0, 130, 120))
caption(d, ["Cap: long leg (+) in D3, striped leg (-) in B3, solder each onto its rail.",
            "USB-C jack (through the right wall FIRST): red -> +5 V rail, black -> GND rail.",
            "LED plug: 3 header pins C9/C10/C11: C9 to +5 V, C10 to GND,",
            "C11 -> 330 Ω resistor (E11-H11) -> wire to Nano D6."])
frames.append(im)

# 7 sensors, motor driver, speaker
im, d = base("7. Sensors, motor driver, speaker", "Solder these wires straight on (they stay with the core).")
ghosts(d)
SIG = [("L", 4, "A0: HIT sensor OUT", (200, 60, 160)), ("L", 5, "A1: BOTTOM sensor OUT", (60, 120, 220)),
       ("L", 6, "A2: TOP sensor OUT", (20, 160, 160))]
xr, _ = xy("A", 1, True)
for c, r, lbl, col in SIG:
    x, y = xy(c, r, True)
    d.line((x, y, xr + 70, y), fill=col, width=9)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(190, 190, 195), outline=col, width=4)
    d.text((xr + 80, y), lbl, font=F(20, True), fill=col, anchor="lm")
xl, _ = xy("R", 1, True)
for c, r, lbl, col in [("R", 8, "D5: MX1508 IN1", (230, 120, 0)), ("R", 4, "D9: MX1508 IN2", (160, 100, 40))]:
    x, y = xy(c, r, True)
    d.line((x, y, xl - 70, y), fill=col, width=9)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(190, 190, 195), outline=col, width=4)
    d.text((xl - 80, y), lbl, font=F(20, True), fill=col, anchor="rm")
for c in ("G", "I"):
    x, y = xy(c, 24, True)
    d.line((x, y, x, y + 70), fill=(120, 60, 160), width=9)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(190, 190, 195), outline=(120, 60, 160), width=4)
xa, ya = xy("G", 24, True)
xb, _ = xy("I", 24, True)
d.text(((xa + xb) / 2, ya + 95), "to speaker", font=F(20, True), fill=(120, 60, 160), anchor="mm")
caption(d, ["Each SS49E has 3 wires: VCC -> +5 V rail, GND -> GND rail,",
            "OUT -> A0 (hit), A1 (bottom), A2 (top). Insulated wire may cross the rails.",
            "MX1508: + -> +5 V rail, - -> GND rail, IN1 -> D5, IN2 -> D9 (4 wires).",
            "Speaker: its two wires to DFPlayer pins 6 and 8 (either way round).",
            "Then: continuity check again, +5 V to GND must NOT beep."])
frames.append(im)

for i, f in enumerate(frames):
    f.save(f"{OUT}/perfboard_{i + 1}.png")
frames[0].save(f"{OUT}/perfboard.gif", save_all=True, append_images=frames[1:],
               duration=[3500, 4000, 4000, 4500, 5000, 5000, 5000], loop=0)
