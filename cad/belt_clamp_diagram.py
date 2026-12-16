"""Close-up pictures of the screwless belt clamp on the lift car: how the
two belt ends slide in from the left.

    python cad/belt_clamp_diagram.py

Writes images/assembly/manual/19_belt_clamp.png (used by the manual, step
"Belt into the clamp") and a copy for the lift guide.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import model as m  # noqa: E402
from params import *  # noqa: E402,F403
from render import render  # noqa: E402

ROOT = HERE.parent
OUTS = [ROOT / "images" / "assembly" / "manual" / "19_belt_clamp.png",
        ROOT / "images" / "assembly" / "lift" / "08_clamp.png"]
CAR = (1.00, 0.50, 0.10)
BELT = (0.15, 0.15, 0.15)
METAL = (0.55, 0.56, 0.60)
MAGNET = (0.80, 0.82, 0.86)
ZA = ARM_MIN


def belt_piece(z0, z1):
    """Straight GT2 strip on the strand, teeth toward -Y, teeth lined up with
    the clamp's ridges (the ridges sit in the belt's tooth gaps)."""
    y_back = STRAND_Y + BELT_T / 2
    b = m.box(-BELT_W / 2, BELT_W / 2, y_back - 0.63, y_back, z0, z1)
    zr = ZA - CLAMP_H / 2 + 0.15 + BELT_RIDGE_H     # top of the first ridge
    z = zr + (BELT_PITCH - 1.1) / 2 - BELT_PITCH * 20
    while z < z1:
        lo, hi = max(z, z0), min(z + 1.1, z1)
        if hi > lo:
            b = b + m.box(-BELT_W / 2, BELT_W / 2, STRAND_Y - BELT_T / 2, y_back - 0.6, lo, hi)
        z += BELT_PITCH
    return b


def main():
    car = m.make_car()
    mag = m.Pos(MAGNET_FACE_X - MAGNET_H / 2, MAGNET_Y, ZA) * m.Rot(0, 90, 0) * m.Cylinder(3.0, MAGNET_H - 0.2)
    clamp = car & m.box(-12, 12, STRAND_Y - 8, STRAND_Y + 9, ZA - 14, ZA + 7)
    lower = belt_piece(ZA - 14, ZA - 0.1)
    upper = belt_piece(ZA + 0.1, ZA + 14)
    view = dict(elev=18, azim=-150, tol=0.05, px=640)
    bounds = [(-22, STRAND_Y - 8, ZA - 14), (9, STRAND_Y + 6, ZA + 14)]
    panels = []

    p = Path("/tmp/belt_clamp_1.png")
    render([(clamp, CAR), (mag, MAGNET), (m.Pos(-12, 0, 0) * lower, BELT)], p, bounds=bounds,
           arrows=[((-20, STRAND_Y, ZA - 8), (-9, STRAND_Y, ZA - 8))],
           caption=["1. First end, teeth to the FRONT:", "slide it in from the LEFT, lower half,",
                    "belt hanging down, all the way in"], **view)
    panels.append(p)

    p = Path("/tmp/belt_clamp_2.png")
    render([(clamp, CAR), (mag, MAGNET), (lower, BELT), (m.Pos(-12, 0, 0) * upper, BELT)], p,
           bounds=bounds, arrows=[((-20, STRAND_Y, ZA + 8), (-9, STRAND_Y, ZA + 8))],
           caption=["2. Belt under the pulley, up the front,", "over the top. Second end in from",
                    "the LEFT, upper half, till it meets"], **view)
    panels.append(p)

    p = Path("/tmp/belt_clamp_3.png")
    render([(clamp, CAR), (mag, MAGNET), (lower, BELT), (upper, BELT)], p, bounds=bounds,
           caption=["3. Done. Ridges sit in the teeth,", "so the belt can't slip. The housing's",
                    "left wall keeps the ends in."], **view)
    panels.append(p)

    ims = [Image.open(q).convert("RGB") for q in panels]
    w, h = sum(i.width for i in ims), max(i.height for i in ims)
    sheet = Image.new("RGB", (w, h), "white")
    x = 0
    for i in ims:
        sheet.paste(i, (x, 0))
        x += i.width
    for out in OUTS:
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out, optimize=True)
        print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
