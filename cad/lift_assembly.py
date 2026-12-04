"""Step-by-step lift assembly pictures + an animated GIF for docs/assembly-lift.md.

    python cad/lift_assembly.py            # stills + GIF
    python cad/lift_assembly.py --no-gif   # stills only (faster)

Every step shows what is already assembled in its own colour and the part(s)
being added in orange, pulled back along the way they go in, with a red
arrow. Bought hardware (motor, pulleys, belt, screws, magnet, sensors) is
drawn as simple stand-ins at the right size. The chassis is cut down to the
corner around the lift so the small parts stay readable.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from build123d import Cylinder, Pos, Rot  # noqa: E402

import model as m  # noqa: E402
from params import *  # noqa: E402,F403
from render import render, tris  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "images" / "assembly" / "lift"

# colours
GREY = (0.62, 0.66, 0.72)      # printed internals
TUBE = (0.82, 0.88, 0.92)
NEW = (1.00, 0.50, 0.10)       # the part(s) being added in this step
METAL = (0.55, 0.56, 0.60)
DARK = (0.18, 0.18, 0.20)
BELT = (0.12, 0.12, 0.12)
WHITE = (0.95, 0.95, 0.92)
MAGNET = (0.80, 0.82, 0.86)

ZA = ARM_MIN                   # belt clamp centre, car down
AXLE_Z = IDLER_Z - 0.5         # the idler axle hole is screw sized


# --------------------------------------------------------------------------
# hardware stand-ins (world coordinates, final position)
# --------------------------------------------------------------------------
def screw_x(x_head, y, z, length, direction=1, head_d=5.7):
    """M3 button-head screw along X. Head outer face at x_head, shank toward
    `direction`."""
    h = BUTTON_HEAD_H
    shank = Pos(x_head + direction * (length / 2), y, z) * Rot(0, 90, 0) * Cylinder(1.5, length)
    head = Pos(x_head - direction * h / 2, y, z) * Rot(0, 90, 0) * Cylinder(head_d / 2, h)
    return shank + head


def screw_up(x, y, z_head, length, head_d=5.7):
    """M3 button-head screw pointing up, underside of the head at z_head."""
    return m.cyl(1.5, z_head, z_head + length, x, y) + m.cyl(head_d / 2, z_head - BUTTON_HEAD_H, z_head, x, y)


def nyloc_x(x, y, z):
    from build123d import RegularPolygon, extrude, Plane
    hexa = extrude(Plane.YZ * RegularPolygon(5.5 / 2 / np.cos(np.pi / 6), 6), NYLOC_H)
    return Pos(x, y, z) * (hexa - Rot(0, 90, 0) * Cylinder(1.5, 20))


def magnet():
    return Pos(5.5 - MAGNET_H / 2, STRAND_Y - 2.2, ZA) * Rot(0, 90, 0) * Cylinder(3.0, MAGNET_H - 0.2)


def ss49e(z):
    """TO-92 flat: 4 wide (Y) x 3 tall (Z) x 1.5 thick (X), legs up."""
    x0 = HOUSING_HX + 0.45
    yc = STRAND_Y - 2.2
    body = m.box(x0, x0 + 1.5, yc - 2.0, yc + 2.0, z - 2.0, z + 1.0)
    for dy in (-1.27, 0, 1.27):
        body = body + m.box(x0 + 0.55, x0 + 0.95, yc + dy - 0.2, yc + dy + 0.2, z + 1.0, z + 15.0)
    return body


def zip_ties():
    my0, my1 = BELT_Y - MOTOR_W / 2 - 0.2, BELT_Y + MOTOR_W / 2 + 0.2
    out = None
    for xx in (MOTOR_X0 + 8, MOTOR_X0 + MOTOR_L - 8):
        outer = m.box(xx - 1.6, xx + 1.6, my0 - 2.6, my1 + 2.6, DECK_BOT - 1.0, MOTOR_Z + MOTOR_H / 2 + 1.0)
        inner = m.box(xx - 2, xx + 2, my0 - 1.6, my1 + 1.6, DECK_BOT, MOTOR_Z + MOTOR_H / 2)
        tie = outer - inner
        out = tie if out is None else out + tie
    return out


def chassis_corner():
    """The chassis around the lift only (the rest isn't needed to follow)."""
    keep = m.box(-36, 56, -74, 30, DECK_BOT - 1, DECK_TOP + 20)
    return m.make_chassis() & keep


# --------------------------------------------------------------------------
# steps
# --------------------------------------------------------------------------
@dataclass
class Piece:
    name: str
    shape: object
    color: tuple
    move: tuple = (0, 0, 0)   # where it starts relative to its final place
    tri: np.ndarray = field(default=None, repr=False)


@dataclass
class Step:
    slug: str
    title: str
    caption: list
    pieces: list
    view: tuple = (24, -38)            # elev, azim for the still
    labels: list = field(default_factory=list)
    hide: tuple = ()                   # earlier pieces to leave out of this still
    focus: tuple = None                # (x0, x1, y0, y1, z0, z1) to frame on


def build_steps():
    car = m.make_car()
    pulleys, belt = m.belt_dummy()
    motor = m.motor_dummy()
    pulley = pulleys & m.box(-20, 20, -80, 0, 0, MOTOR_Z + 15)
    idler = pulleys & m.box(-20, 20, -80, 0, MOTOR_Z + 15, S)
    hs = m.housing_screw_points()
    housing_screws = None
    for x, y in hs:
        s = screw_up(x, y, DECK_BOT, HOUSING_SCREW_L)
        housing_screws = s if housing_screws is None else housing_screws + s
    pinch = screw_x(-5.5, STRAND_Y + 1.6, ZA, PINCH_SCREW_L, direction=1)
    axle = screw_x(-HOUSING_HX, BELT_Y, AXLE_Z, IDLER_SCREW_L, direction=1)
    nut = nyloc_x(HOUSING_HX + NYLOC_H / 2, BELT_Y, AXLE_Z)

    return [
        Step("01_prop_chassis", "1. Chassis up on blocks",
             ["Stand the chassis on two blocks (books, a deck of cards...) at least 20 mm tall,",
              "leaving the area under the tube free. The car pokes 14 mm out under the deck",
              "when it is down, and you need to reach the housing screws from below."],
             [Piece("chassis", chassis_corner(), GREY)], view=(24, -38)),
        Step("02_pulley", "2. Pulley onto the motor shaft",
             ["Hub (the end with the set screws) toward the motor. Turn it so a set screw",
              "sits on the FLAT of the D-shaft and snug it lightly with the small hex key.",
              "You line it up in step 3, then tighten it properly."],
             [Piece("motor", motor, METAL),
              Piece("pulley", pulley, NEW, (-30, 0, 0))],
             view=(20, -60),
             labels=[((MOTOR_X0 + MOTOR_L / 2, BELT_Y, MOTOR_Z + 14), "N20 motor"),
                     ((-30, BELT_Y, MOTOR_Z + 17), "GT2 20T pulley")]),
        Step("03_motor", "3. Motor into its cradle, 2 zip ties",
             ["Lay the motor in the U-channel, shaft toward the tube, pulley in the pocket",
              "in the deck. The pulley teeth should line up with the slot in front of the",
              "round tube socket: slide the pulley along the shaft if needed, then tighten",
              "its set screw. Strap the motor down with two zip ties through the slots."],
             [Piece("motor+pulley", motor + pulley, NEW, (0, 0, 35)),
              Piece("zip ties", zip_ties(), WHITE, (0, 0, 70))],
             labels=[((MOTOR_X0 + MOTOR_L - 8, BELT_Y, MOTOR_Z + 82), "zip ties")]),
        Step("04_magnet", "4. Magnet into the car's belt clamp",
             ["A drop of CA glue in the round pocket on the RIGHT face of the belt clamp",
              "(the arm sticking out of the car), press the 6x3 mm magnet in flush.",
              "Polarity doesn't matter."],
             [Piece("car", car, GREY, (0, 0, 0)),
              Piece("magnet", magnet(), NEW, (22, 0, 0))],
             view=(20, -20), hide=("chassis", "motor+pulley", "zip ties"),
             labels=[((30, STRAND_Y - 2.2, ZA + 12), "magnet")]),
        Step("05_sensors", "5. Lift sensors into the housing",
             ["Two SS49E Hall sensors slide into the two pockets on the RIGHT wall of the",
              "belt housing from above: legs UP, flat printed face against the housing.",
              "Lower one = BOTTOM sensor, upper one = TOP sensor. A dab of glue each."],
             [Piece("housing", m.make_housing(), GREY),
              Piece("bottom sensor", ss49e(ARM_MIN), NEW, (0, 0, 22)),
              Piece("top sensor", ss49e(ARM_MAX), NEW, (0, 0, 22))],
             view=(18, -25), hide=("chassis", "motor+pulley", "zip ties", "car", "magnet"),
             labels=[((HOUSING_HX + 14, STRAND_Y - 2.2, ARM_MIN + 6), "BOTTOM"),
                     ((HOUSING_HX + 14, STRAND_Y - 2.2, ARM_MAX + 6), "TOP")]),
        Step("06_car", "6. Car into the chassis",
             ["Drop the car straight down into the round hole in the deck, arm to the",
              "FRONT (over the pulley). It stops when the sloped web under the arm",
              "rests in the slot in the deck."],
             [Piece("car", car + magnet(), NEW, (0, 0, 80))],
             hide=("housing", "sensors")),
        Step("07_tube", "7. Tube over the car",
             ["Slot to the FRONT (the arm runs in it), window to the BACK, small rib to",
              "the right. Slide it down over the car into the round socket on the deck."],
             [Piece("tube", m.make_tube(), TUBE, (0, 0, 120))],
             hide=("housing", "sensors")),
        Step("08_belt", "8. Belt: cut 123 teeth, clamp both ends",
             ["Cut the belt to 123 teeth (246 mm). Teeth facing the pulley, feed one end",
              "under the pulley and up into the clamp slot from BELOW until you can see it",
              "through the screw hole. The other end goes into the slot from ABOVE until it",
              "touches the first. Screw the M3x8 in from the LEFT side until it pinches both."],
             [Piece("belt", belt, BELT, (0, 0, 0)),
              Piece("pinch screw", pinch, NEW, (-25, 0, 0))],
             view=(18, -125), hide=("housing", "sensors"), focus=(-45, 25, -60, -15, 25, 160),
             labels=[((-34, STRAND_Y + 1.6, ZA + 10), "M3x8"),
                     ((0, BELT_Y - 20, IDLER_Z - 25), "belt loop (stands up)")]),
        Step("09_housing", "9. Housing over the belt and arm, 2 screws",
             ["Lower the housing straight down, foot tab to the FRONT, so the belt loop",
              "comes out of the opening at the top and the arm runs inside. From under",
              "the deck, two M3x14 (12-16 also work) go up into the foot tab."],
             [Piece("housing", m.make_housing() + ss49e(ARM_MIN) + ss49e(ARM_MAX), NEW, (0, 0, 130)),
              Piece("housing screws", housing_screws, METAL, (0, 0, -40))],
             view=(14, -38),
             labels=[((0, hs[0][1], DECK_BOT - 52), "2 x M3x14 from below")]),
        Step("10_idler", "10. Idler + axle at the top",
             ["Slip the idler into the top of the belt loop through the opening. Push the",
              "M3x25 in from the LEFT through the housing, the idler and out the right side.",
              "Nyloc nut on the right: tighten until snug, the idler must still spin."],
             [Piece("idler", idler, NEW, (0, 0, 30)),
              Piece("axle", axle, METAL, (-35, 0, 0)),
              Piece("nut", nut, METAL, (25, 0, 0))],
             view=(22, -60), focus=(-60, 50, -70, -20, 95, 185),
             labels=[((-46, BELT_Y, AXLE_Z + 10), "M3x25"),
                     ((38, BELT_Y, AXLE_Z + 10), "nyloc"),
                     ((0, BELT_Y, AXLE_Z + 46), "idler")]),
    ]


# --------------------------------------------------------------------------
def tessellate(steps):
    for st in steps:
        for p in st.pieces:
            p.tri = tris(p.shape, 0.25)


BENCH = ("02_pulley", "04_magnet", "05_sensors")   # sub-assemblies done on the table


def scene(steps, k, frac=0.0, highlight=True, hide=(), car_lift=0.0):
    """Items for step k: earlier pieces in place (in their own colours),
    step k pieces `frac` of the way back along their move vector (orange)."""
    items, moving = [], []
    for i, st in enumerate(steps[: k + 1]):
        if i < k and (st.slug in BENCH or steps[k].slug in BENCH):
            continue
        for p in st.pieces:
            if i < k and p.name in hide:
                continue
            t = p.tri
            col = p.color
            if i < k or not highlight:
                col = GREY if p.color == NEW else p.color
            if p.name in ("car", "pinch screw") and car_lift:
                t = t + np.array([0, 0, car_lift])
            if i == k:
                t = t + np.array(p.move, float) * frac
                moving.append(p)
            items.append((t, col))
    return items, moving


def _final_bounds(steps):
    pts = []
    for st in steps:
        if st.slug in BENCH:
            continue
        for p in st.pieces:
            t = p.tri.reshape(-1, 3)
            pts += [t.min(0), t.max(0)]
    P = np.array(pts)
    lo, hi = P.min(0), P.max(0)
    hi[2] += 30
    return np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])


_CUT_HOUSING = None


def run_items(steps, lift):
    """Finished lift with the housing's front wall cut away, car in orange."""
    global _CUT_HOUSING
    if _CUT_HOUSING is None:
        cut = m.box(-HOUSING_HX - 5, HOUSING_HX + 5, -80, BELT_Y - 9.5, DECK_TOP + 4.5, S + 10)
        _CUT_HOUSING = (tris(m.make_housing() - cut, 0.25),
                        tris(ss49e(ARM_MIN) + ss49e(ARM_MAX), 0.25))
    items = []
    for st in steps:
        if st.slug in BENCH:
            continue
        for p in st.pieces:
            if p.name in ("housing",):
                continue
            t = p.tri
            col = TUBE if p.name == "tube" else (GREY if p.color == NEW else p.color)
            if p.name in ("motor+pulley", "idler"):
                col = METAL
            if p.name in ("car", "pinch screw"):
                t = t + np.array([0, 0, lift])
                col = NEW if p.name == "car" else col
            items.append((t, col))
    items.append((_CUT_HOUSING[0], GREY))
    items.append((_CUT_HOUSING[1], DARK))
    return items


def _box_pts(f):
    if f is None:
        return None
    return np.array([[x, y, z] for x in f[:2] for y in f[2:4] for z in f[4:]], float)


def stills(steps, only=None):
    OUT.mkdir(parents=True, exist_ok=True)
    for k, st in enumerate(steps):
        if only and not st.slug.startswith(only):
            continue
        items, moving = scene(steps, k, 1.0, hide=st.hide)
        arrows = []
        for p in moving:
            if any(p.move):
                c = p.tri.reshape(-1, 3).mean(0)
                mv = np.array(p.move, float)
                arrows.append((c + mv * 0.85, c + mv * 0.25))
        elev, azim = st.view
        render(items, OUT / f"{st.slug}.png", elev=elev, azim=azim, title=st.title,
               px=900, ss=2, margin=0.08, arrows=arrows, labels=st.labels, caption=st.caption,
               bounds=_box_pts(st.focus))
        print(f"  {OUT.relative_to(ROOT)}/{st.slug}.png")

    if only and not only.startswith(("11", "12")):
        return
    # finished lift, down and up: cut in half through the belt (x = 0)
    keep = m.box(0, 80, -90, 40, 0, S + 40)
    for lift, name, title in ((0.0, "11_done_down", "Done: car down (loading)"),
                              (LIFT_TRAVEL, "12_done_up", "Done: car up 75 mm (capsule out of the lid)")):
        items = []
        for st in steps:
            if st.slug in BENCH:
                continue
            for p in st.pieces:
                shp = p.shape
                col = TUBE if p.name == "tube" else (GREY if p.color == NEW else p.color)
                if p.name in ("motor+pulley", "idler"):
                    col = METAL
                if p.name == "car":
                    shp, col = Pos(0, 0, lift) * shp, NEW
                if p.name == "pinch screw":
                    shp = Pos(0, 0, lift) * shp
                if p.name == "housing":
                    col = GREY
                cut = shp & keep
                if cut is not None and cut.volume > 1e-3:
                    items.append((cut, col))
        render(items, OUT / f"{name}.png", elev=10, azim=-160, title=title,
               px=900, ss=2, margin=0.08, tol=0.25,
               labels=[((0, BELT_Y, IDLER_Z + 22), "idler"),
                       ((0, STRAND_Y - 2, ARM_MIN + lift + 14), "belt clamp"),
                       ((0, BELT_Y - 22, MOTOR_Z - 4), "pulley")],
               caption=["Everything cut in half through the belt, seen from the left.",
                        "The magnet in the clamp passes the BOTTOM / TOP sensor at each end."])
        print(f"  {OUT.relative_to(ROOT)}/{name}.png")


def gif(steps, px=560):
    frames = []
    B = _final_bounds(steps)
    elev, azim = 22, -40
    n_move, n_hold = 7, 5
    for k, st in enumerate(steps):
        if st.slug in BENCH:
            continue  # bench-top sub-assemblies: stills only
        for f in range(n_move + n_hold):
            frac = max(0.0, 1 - f / (n_move - 1))
            frac = frac * frac * (3 - 2 * frac)
            items, _ = scene(steps, k, frac)
            frames.append(render(items, None, elev=elev, azim=azim, title=st.title, px=px,
                                 ss=1, margin=0.04, bounds=B))
    # run: car up and down
    from math import cos, pi
    for f in range(28):
        lift = LIFT_TRAVEL * (1 - cos(2 * pi * f / 28)) / 2
        items = run_items(steps, lift)
        frames.append(render(items, None, elev=elev, azim=azim, title="Bench test: up and down",
                             px=px, ss=1, margin=0.04, bounds=B))
    pal = [fr.convert("P", palette=Image.ADAPTIVE, colors=128) for fr in frames]
    durations = []
    for i in range(len(pal)):
        durations.append(110)
    pal[0].save(OUT / "lift_assembly.gif", save_all=True, append_images=pal[1:],
                duration=durations, loop=0, optimize=True)
    print(f"  {OUT.relative_to(ROOT)}/lift_assembly.gif ({len(frames)} frames)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--only", help="render just this step slug (still)")
    a = ap.parse_args()
    steps = build_steps()
    tessellate(steps)
    if a.only:
        stills([s for s in steps], only=a.only)
    else:
        stills(steps)
        if not a.no_gif:
            gif(steps)
