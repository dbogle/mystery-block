"""Hand-drawn style diagrams for the manual: SS49E Hall sensor leads and the
HW-354 (MX1508) motor driver.

    python tools/hall_sensor_diagram.py [out_dir]   # default images/assembly/manual

Writes hall_1.png (which leg is which), hall_2.png (soldering a lead with
heat-shrink) and mx1508.png (motor driver connections).
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "images" / "assembly" / "manual"
OUT.mkdir(parents=True, exist_ok=True)

RED, BLK, YEL = (215, 35, 35), (35, 35, 35), (235, 175, 0)
METAL = (175, 175, 180)
SHRINK = (60, 60, 70)


def F(s, b=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf", s)


def label(d, x, y, text, col=BLK, size=30, anchor="mm"):
    d.text((x, y), text, font=F(size, True), fill=col, anchor=anchor, stroke_width=4, stroke_fill="white")


def sensor(d, cx, top, w=150, h=110, legs=330, text=True, pitch=48):
    """SS49E seen from its flat printed face, legs down."""
    d.polygon([(cx - w / 2, top + 22), (cx - w / 2 + 22, top), (cx + w / 2 - 22, top), (cx + w / 2, top + 22),
               (cx + w / 2, top + h), (cx - w / 2, top + h)], fill=(40, 40, 45), outline=BLK)
    if text:
        d.text((cx, top + h / 2 - 12), "49E", font=F(30, True), fill=(210, 210, 210), anchor="mm")
        d.text((cx, top + h / 2 + 24), "flat face", font=F(18), fill=(170, 170, 170), anchor="mm")
    xs = [cx - pitch, cx, cx + pitch]
    for x in xs:
        d.rectangle((x - 6, top + h, x + 6, top + h + legs), fill=METAL, outline=(110, 110, 110))
    return xs


# ---------------------------------------------------------------------------
# 1. which leg is which
W, H = 1400, 1000
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
xs = sensor(d, 420, 140, w=300, h=170, legs=420, pitch=105)
for x, (name, col, to) in zip(xs, [("VCC", RED, "+5 V rail"), ("GND", BLK, "GND rail"),
                                     ("OUT", YEL, "Nano A0 / A1 / A2")]):
    d.ellipse((x - 16, 600, x + 16, 632), fill=col, outline=BLK, width=2)
    label(d, x, 680, name, col if col != YEL else (170, 120, 0), 34)
d.text((420, 80), "Flat printed face toward you, legs down", font=F(32, True), fill=BLK, anchor="mm")
d.line((240, 760, 600, 760), fill=BLK, width=3)
d.polygon([(600, 760), (580, 750), (580, 770)], fill=BLK)
d.text((420, 790), "left  →  right", font=F(28), fill=BLK, anchor="mm")
rows = [("Left leg", "VCC", "red wire", "+5 V rail", RED),
        ("Middle leg", "GND", "black wire", "GND rail", BLK),
        ("Right leg", "OUT", "yellow wire", "Nano pin (below)", (170, 120, 0))]
y = 180
for leg, nm, wire, to, col in rows:
    d.text((760, y), f"{leg} = {nm}", font=F(32, True), fill=col)
    d.text((760, y + 44), f"{wire} → {to}", font=F(28), fill=BLK)
    y += 120
y += 20
d.text((760, y), "OUT goes to:", font=F(30, True), fill=BLK)
for i, (s, p) in enumerate((("HIT sensor (under the deck)", "A0"), ("lift BOTTOM sensor", "A1"),
                            ("lift TOP sensor", "A2"))):
    d.text((780, y + 50 + i * 44), f"{p}  {s}", font=F(28), fill=BLK)
im.save(OUT / "hall_1.png")

# ---------------------------------------------------------------------------
# 2. soldering one lead, 4 panels
W, H = 1600, 1000
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
panels = ["1. Shrink on first", "2. Tin both", "3. Solder side by side", "4. Shrink over the joint"]
for k, title in enumerate(panels):
    x0 = 30 + k * 395
    d.rounded_rectangle((x0, 30, x0 + 370, H - 30), 20, outline=(200, 200, 200), width=3)
    d.text((x0 + 185, 75), title, font=F(28, True), fill=BLK, anchor="mm")
    cx = x0 + 185
    sensor(d, cx, 130, w=120, h=80, legs=240, text=False)
    legx = cx + 40      # right leg: the one we wire in this picture
    leg_end = 130 + 80 + 240
    joint_top = leg_end - 70
    wire_top = joint_top if k >= 2 else leg_end + 70
    # wire: insulation below, bare tip at the top
    d.rectangle((legx - 9, wire_top + 40, legx + 9, H - 190), fill=YEL, outline=BLK)
    d.rectangle((legx - 5, wire_top, legx + 5, wire_top + 40), fill=(205, 120, 50))
    if k >= 1:
        for yy in ((joint_top + 5, leg_end) if k == 1 else ()):
            pass
        d.rectangle((legx - 6, joint_top, legx + 6, leg_end), fill=(200, 200, 205), outline=(120, 120, 120))
    if k in (0, 1, 2):     # heat-shrink parked down the wire
        d.rectangle((legx - 14, H - 330, legx + 14, H - 250), fill=SHRINK)
        label(d, legx - 20, H - 290, "heat-shrink", SHRINK, 20, anchor="rm")
    if k == 2:
        d.ellipse((legx - 22, joint_top + 10, legx + 22, joint_top + 70), outline=RED, width=4)
        label(d, legx - 30, joint_top + 40, "iron here", RED, 20, anchor="rm")
    if k == 3:
        d.rectangle((legx - 14, joint_top - 10, legx + 14, wire_top + 70), fill=SHRINK)
        label(d, legx - 22, joint_top + 30, "shrunk", SHRINK, 20, anchor="rm")
    notes = {0: ["Slide 1.5 cm of heat-shrink", "onto the wire BEFORE", "soldering."],
             1: ["Strip 5 mm. Put a little", "solder on the wire tip", "and on the leg."],
             2: ["Hold them side by side,", "joint ~5 mm from the", "sensor body. 1-2 s."],
             3: ["Slide the shrink up over", "the joint, heat it with the", "side of the iron."]}[k]
    for i, ln in enumerate(notes):
        d.text((x0 + 185, H - 140 + i * 30), ln, font=F(22), fill=BLK, anchor="mm")
im.save(OUT / "hall_2.png")

# ---------------------------------------------------------------------------
# 3. HW-354 / MX1508 motor driver
W, H = 1500, 1000
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
bx0, by0, bx1, by1 = 450, 180, 1000, 800
d.rounded_rectangle((bx0, by0, bx1, by1), 18, fill=(200, 40, 45), outline=BLK, width=3)
d.text(((bx0 + bx1) / 2, by0 - 40), "MX1508 board (HW-354), parts side up", font=F(30, True), fill=BLK, anchor="mm")
d.rectangle((630, 430, 750, 740), fill=(30, 30, 30))
for cx, cy in ((700, 300), (860, 300)):
    d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(205, 205, 210), outline=BLK, width=2)


def pad(x, y, name, side, col, to, used=True):
    if to:
        x2 = x - 330 if side == "L" else x + 330
        d.line((x, y, x2, y), fill=col, width=10)
    d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(235, 215, 120) if used else (230, 230, 230), outline=BLK, width=3)
    d.text((x + (34 if side == "L" else 34), y), name, font=F(26, True), fill="white", anchor="lm")
    if to:
        d.text((x2 + (-14 if side == "L" else 14), y), to, font=F(26, True), fill=col if col != YEL else (170, 120, 0),
               anchor="rm" if side == "L" else "lm")


d.line((500, 250, 150, 250), fill=RED, width=10)
d.line((500, 330, 150, 330), fill=BLK, width=10)
pad(500, 250, "+", "R", RED, None)
pad(500, 330, "−", "R", BLK, None)
d.text((140, 250), "+5 V rail", font=F(26, True), fill=RED, anchor="rm")
d.text((140, 330), "GND rail", font=F(26, True), fill=BLK, anchor="rm")
for i, (name, to) in enumerate((("IN1", "Nano D5"), ("IN2", "Nano D9"), ("IN3", None), ("IN4", None))):
    pad(540, 470 + i * 90, name, "L", (30, 110, 200), to, used=to is not None)
    if to is None:
        d.text((150, 470 + i * 90), "empty", font=F(24), fill=(140, 140, 140), anchor="rm")
for i, (name, to) in enumerate((("MOTOR-A", "motor wire"), ("MOTOR-A", "motor wire"),
                                ("MOTOR-B", None), ("MOTOR-B", None))):
    y = 470 + i * 90
    x = 920
    d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(235, 215, 120) if to else (230, 230, 230), outline=BLK, width=3)
    d.text((x - 34, y), name, font=F(22, True), fill="white", anchor="rm")
    if to:
        d.line((x, y, 1180, y), fill=(130, 60, 170), width=10)
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(235, 215, 120), outline=BLK, width=3)
    else:
        d.text((1010, y), "empty", font=F(24), fill=(140, 140, 140), anchor="lm")
# motor
d.rounded_rectangle((1180, 440, 1300, 610), 14, fill=(210, 210, 220), outline=BLK, width=3)
d.text((1240, 525), "M", font=F(44, True), fill=BLK, anchor="mm")
d.text((1240, 640), "N20 motor", font=F(24, True), fill=BLK, anchor="mm")
d.text((1240, 672), "100 nF across", font=F(20), fill=BLK, anchor="mm")
d.text((1240, 698), "its two tabs", font=F(20), fill=BLK, anchor="mm")
cap = ["Motor wires go in the two MOTOR-A holes, either way round (= OUT1/OUT2).",
       "Car goes UP at power-on instead of down? Swap those two wires,",
       "or set MOTOR_REVERSE 1 in the firmware. IN3, IN4 and MOTOR-B stay empty."]
for i, ln in enumerate(cap):
    d.text((60, 860 + i * 40), ln, font=F(26), fill=BLK)
im.save(OUT / "mx1508.png")
print("wrote hall_1.png, hall_2.png, mx1508.png to", OUT)
