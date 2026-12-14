"""Step-by-step assembly manual (LEGO / IKEA style) for the whole block.

    python cad/manual.py                 # step pictures + pages + PDF
    python cad/manual.py --only 26       # re-render one step picture (by number)
    python cad/manual.py --pages-only    # rebuild pages/PDF from existing pictures

Outputs
    images/assembly/manual/NN_slug.png   one picture per step (in the repo)
    build/manual/pages/page_NN.png       one letter-size page per step
    docs/assembly-manual.pdf             all pages

Every picture shows what is already built in its real colour and the part(s)
added in that step in orange, pulled back along the way they go in, with a
red arrow. Bought hardware is drawn as simple stand-ins at the right size.
The hardware box on each page is drawn at ACTUAL SIZE when the PDF is
printed at 100 % on US Letter, so screws can be checked against the page.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from build123d import Cylinder, Pos, Rot  # noqa: E402

import lift_assembly as la  # noqa: E402
import model as m  # noqa: E402
from params import *  # noqa: E402,F403
from render import render, tris  # noqa: E402

ROOT = HERE.parent
IMG = ROOT / "images" / "assembly" / "manual"
PAGES = ROOT / "build" / "manual" / "pages"
PDF = ROOT / "docs" / "assembly-manual.pdf"

# colours
NEW = la.NEW
GREY = la.GREY
TUBE = la.TUBE
METAL = la.METAL
DARK = la.DARK
BELT = la.BELT
WHITE = la.WHITE
YELLOW = (0.98, 0.76, 0.18)
GLYPH_C = (0.97, 0.97, 0.94)
BROWN = (0.30, 0.18, 0.10)
PINK = (0.95, 0.55, 0.72)
WOOD = (0.80, 0.66, 0.46)
GREEN = (0.15, 0.50, 0.30)
BLUE = (0.20, 0.35, 0.75)

MAGNET_C = la.MAGNET
ZA = la.ZA
AXLE_Z = la.AXLE_Z
FLIP = np.diag([1.0, -1.0, -1.0])     # block upside down (180 deg about X)


# --------------------------------------------------------------------------
# extra hardware stand-ins (world coordinates, final position)
# --------------------------------------------------------------------------
def insert_along(p, axis, outward, d, L):
    """Heat-set insert whose outer face is at p, body going -outward."""
    x, y, z = p
    c = np.array(p, float) - np.array(outward, float) * L / 2
    if axis == "x":
        return Pos(*c) * Rot(0, 90, 0) * (Cylinder(d / 2, L) - Cylinder(d / 2 - 0.9, L + 1))
    if axis == "y":
        return Pos(*c) * Rot(90, 0, 0) * (Cylinder(d / 2, L) - Cylinder(d / 2 - 0.9, L + 1))
    return Pos(*c) * (Cylinder(d / 2, L) - Cylinder(d / 2 - 0.9, L + 1))


def edge_points(z):
    """Rivet-screw insert mouths on the four sides of the core at height z:
    (point, axis, outward normal)."""
    out = []
    for u in (-RIVET_U, RIVET_U):
        out.append(((u, HALF, z), "y", (0, 1, 0)))
        out.append(((u, -HALF, z), "y", (0, -1, 0)))
        out.append(((HALF, u, z), "x", (1, 0, 0)))
        out.append(((-HALF, u, z), "x", (-1, 0, 0)))
    return out


def m3_inserts(z, normal=None):
    return m.fuse([insert_along(p, a, n, 4.5, 5.0) for p, a, n in edge_points(z)
                   if normal is None or tuple(n) == tuple(normal)])


def insert_pieces(z, tag):
    """One piece per side so each gets its own arrow."""
    return [Piece(f"{tag} {n}", m3_inserts(z, n), NEW, tuple(np.array(n) * 30), final=(0.80, 0.65, 0.30))
            for n in ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))]


def m4_inserts():
    return m.fuse([m.cyl(2.9, DECK_BOT, DECK_BOT + 6.0, x, y) - m.cyl(2.0, DECK_BOT - 1, DECK_BOT + 7, x, y)
                   for x, y in m.corners(GUIDE_XY)])


def disc(x, y, z0, d=6.0, h=3.0):
    return m.cyl(d / 2, z0, z0 + h, x, y)


def hopper_magnets():
    return m.fuse([disc(x, y, COL_TOP - 3.0) for x, y in m.corners(MAGNET_XY)])


def lid_magnets():
    return m.fuse([disc(x, y, S - T) for x, y in m.corners(MAGNET_XY)])


def lid_caps():
    return m.fuse([Pos(u, v, S + 1.8) * Rot(180, 0, 0) * m.make_rivet_cap() for u, v in m.corners(RIVET_U)])


def hit_magnet():
    hx, hy = HALL_XY
    top = DECK_BOT - STROKE - HALL_GAP
    return disc(hx, hy, top - 3.0)


def hit_sensor():
    """SS49E lying flat in the pocket under the deck, legs bent up through the hole."""
    hx, hy = HALL_XY
    b = m.box(hx - 2.0, hx + 2.0, hy - 1.5, hy + 1.5, DECK_BOT + 0.1, DECK_BOT + 1.6)
    for dx in (-1.27, 0, 1.27):
        b = b + m.box(hx + dx - 0.2, hx + dx + 0.2, hy + 1.5, hy + 4.5, DECK_BOT + 0.7, DECK_BOT + 1.1)
        b = b + m.box(hx + dx - 0.2, hx + dx + 0.2, hy + 4.1, hy + 4.5, DECK_BOT + 0.7, DECK_TOP + 12)
    return b


def speaker():
    sx, sy = SPEAKER_XY
    z0 = DECK_TOP - 1.5
    return (m.cyl(20.0, z0, z0 + 4.0, sx, sy) - m.cyl(17.0, z0 + 1.0, z0 + 5, sx, sy)) \
        + m.cyl(11.0, z0 + 3.0, z0 + 18.0, sx, sy)


PERF = (-35.0, 35.0, 24.0, 73.0)        # suggested perfboard spot (x0, x1, y0, y1)
PERF_Z = DECK_TOP + 1.0                 # on foam tape


def perfboard():
    x0, x1, y0, y1 = PERF
    return m.box(x0, x1, y0, y1, PERF_Z, PERF_Z + 1.6)


def nano():
    x0, x1, y0, y1 = PERF
    xb = x0 + 4
    board = m.box(xb, xb + 45, y1 - 22, y1 - 4, PERF_Z + 4, PERF_Z + 5.6)
    usb = m.box(xb - 1.5, xb + 6, y1 - 17, y1 - 9, PERF_Z + 5.6, PERF_Z + 8.8)
    return board + usb


def dfplayer():
    x0, x1, y0, y1 = PERF
    return m.box(x1 - 24, x1 - 3, y0 + 3, y0 + 24, PERF_Z + 4, PERF_Z + 9)


def mx1508():
    return m.box(28.0, 52.0, -22.0, -1.0, DECK_TOP + 1.0, DECK_TOP + 3.0)


def led_ring():
    z = LED_COLLAR_Z + 2.5
    ring = m.cyl(33.0, z, z + 1.6) - m.cyl(26.0, z - 1, z + 3)
    from math import cos, pi, sin
    for k in range(24):
        a = 2 * pi * k / 24
        x, y = 29.5 * cos(a), 29.5 * sin(a)
        ring = ring + m.box(x - 2.5, x + 2.5, y - 2.5, y + 2.5, z + 1.6, z + 3.0)
    return ring


def collar():
    return Pos(0, 0, LED_COLLAR_Z) * m.make_led_collar()


def wire_tube(points, r=1.5):
    """A wire (bundle) through world points, as round segments."""
    from build123d import Plane, Solid, Sphere
    pts = [np.array(p, float) for p in points]
    out = None
    for a, b in zip(pts[:-1], pts[1:]):
        v = b - a
        L = float(np.linalg.norm(v))
        if L < 1e-6:
            continue
        seg = Solid.make_cylinder(r, L, Plane(origin=tuple(a), z_dir=tuple(v / L)))
        out = seg if out is None else out + seg
    for p in pts[1:-1]:
        out = out + Pos(*p) * Sphere(r)
    return out


SX = HOUSING_HX + 1.2          # lift sensors' legs (x)
SY = STRAND_Y - 2.2            # lift sensors (y)
NX = HOUSING_HX + 3.0          # down the hopper notch


def route_hit():
    hx, hy = HALL_XY
    return [(hx, hy + 4.5, DECK_TOP + 6), (hx, hy + 4.5, DECK_TOP + 12), (35.0, hy + 8, PERF_Z + 5)]


def route_bottom():
    z = ARM_MIN + 15
    return [(SX, SY, z), (NX + 1, SY, z + 2), (NX + 1, SY, DECK_TOP + 12), (NX + 1, -31, DECK_TOP + 8),
            (23, -25, DECK_TOP + 6), (24, -5, DECK_TOP + 6), (24, 26, PERF_Z + 4)]


def route_top():
    z = ARM_MAX + 15
    return [(SX, SY, z), (NX, SY, z + 2), (NX, SY, DECK_TOP + 14), (NX + 2.5, -30, DECK_TOP + 10),
            (25.5, -24, DECK_TOP + 8), (26.5, -5, DECK_TOP + 8), (26.5, 26, PERF_Z + 6)]


def hopper_notch_fill():
    """Material the notch takes out of an older hopper print."""
    orig = m.sensor_notch
    m.sensor_notch = lambda: m.box(900, 901, 900, 901, 900, 901)
    try:
        old = m.make_hopper()
    finally:
        m.sensor_notch = orig
    return old & m.sensor_notch()


def blocks():
    """Two blocks (books...) under the deck, set in from the edges."""
    return m.box(-67, -47, -45, 45, -2.0, DECK_BOT) + m.box(47, 67, -45, 45, -2.0, DECK_BOT)


# --- walls (panel local coords -> world via model.place_side) -------------
SIDES = {"back": "back", "right": "right", "front": "plain", "left": "plain"}


def wall(side):
    return m.place_side(m.make_side_panel(SIDES[side]), side)


def wall_art(side):
    return m.place_side(m.make_glyph(), side), m.place_side(m.make_shadow(), side)


def wall_screws(side):
    out = []
    for u, v in m.side_rivets():
        z_floor = T - RIVET_FLOOR
        s = m.cyl(1.5, z_floor, z_floor + 8.0, u, v) + m.cyl(2.85, z_floor - BUTTON_HEAD_H, z_floor, u, v)
        out.append(s)
    return m.place_side(m.fuse(out), side)


def wall_caps(side):
    caps = [Pos(u, v, -1.8) * m.make_rivet_cap() for u, v in m.side_rivets()]
    return m.place_side(m.fuse(caps), side)


def usb_jack():
    u, v = USB_JACK
    body = m.cyl(6.0, -4.0, T + 10.0, u, v) + m.cyl(8.0, -4.0, -0.01, u, v)
    nut = m.cyl(8.5, T + 0.2, T + 3.0, u, v) - m.cyl(6.0, T, T + 4, u, v)
    return m.place_side(body, "right"), m.place_side(nut, "right")


OUTWARD = {"back": (0, 1, 0), "right": (1, 0, 0), "front": (0, -1, 0), "left": (-1, 0, 0)}


# --- hit panel -------------------------------------------------------------
def sleeves():
    return m.fuse([Pos(x, y, WASHER_TOP) * m.make_sleeve() for x, y in m.corners(GUIDE_XY)])


def orings():
    return m.fuse([m.cyl(6.0, BOSS_TOP, BOSS_TOP + PAD, x, y) - m.cyl(4.0, BOSS_TOP - 1, BOSS_TOP + PAD + 1, x, y)
                   for x, y in m.corners(GUIDE_XY)])


def washers_and_screws():
    w, s = [], []
    for x, y in m.corners(GUIDE_XY):
        w.append(m.cyl(WASHER_D / 2, WASHER_TOP - WASHER_T, WASHER_TOP, x, y) - m.cyl(2.2, 0, 10, x, y))
        z0 = WASHER_TOP - WASHER_T
        s.append(m.cyl(2.0, z0, z0 + GUIDE_SCREW_L, x, y) + m.cyl(3.8, z0 - 2.2, z0, x, y))
    return m.fuse(w), m.fuse(s)


def capsule(lift=LIFT_TRAVEL):
    from build123d import Sphere
    return Pos(0, 0, m.chamber_ball_z(lift)) * Sphere(PAYLOAD_D / 2 - 0.3)


# --------------------------------------------------------------------------
# hardware callouts (drawn at actual size on the page)
# --------------------------------------------------------------------------
@dataclass
class HW:
    qty: int
    kind: str          # screw / socket / insert / nut / magnet / washer / oring / ziptie / sensor / text
    label: str
    size: tuple = ()   # (d, L) in mm for screws / inserts


# a shorthand table
def M3(L, qty, note=""):
    return HW(qty, "screw", f"M3×{L} {note}".strip(), (3, L))


# --------------------------------------------------------------------------
# steps
# --------------------------------------------------------------------------
@dataclass
class Piece:
    name: str
    shape: object
    color: tuple
    move: tuple = (0, 0, 0)
    final: tuple = None        # colour once installed (default: GREY if NEW else color)
    arrow: bool = True
    tri: np.ndarray = field(default=None, repr=False)


@dataclass
class Step:
    phase: str
    slug: str
    title: str
    text: list
    pieces: list = field(default_factory=list)
    hw: list = field(default_factory=list)
    note: str = None
    view: tuple = (24, -38)
    bench: bool = False          # on the table: show only this step's pieces + `show`
    show: tuple = ()             # installed parts to include in a bench step
    hide: tuple = ()             # installed parts to leave out of this picture
    remove: tuple = ()           # installed parts taken away from here on
    flip: bool = False           # block upside down
    focus: tuple = None
    labels: list = field(default_factory=list)
    image: str = None            # use an existing picture instead of rendering
    image_from: str = None       # reuse another step's picture
    lift: float = 0.0            # car height in this picture


def build_steps():
    car = m.make_car()
    pulleys, belt = m.belt_dummy()
    motor = m.motor_dummy()
    pulley = pulleys & m.box(-20, 20, -80, 0, 0, MOTOR_Z + 15)
    idler = pulleys & m.box(-20, 20, -80, 0, MOTOR_Z + 15, S)
    hs = m.housing_screw_points()
    housing_screws = m.fuse([la.screw_up(x, y, DECK_BOT, HOUSING_SCREW_L) for x, y in hs])
    pinch = la.screw_x(-5.5, STRAND_Y + 1.6, ZA, PINCH_SCREW_L, direction=1)
    axle = la.screw_x(-HOUSING_HX, BELT_Y, AXLE_Z, IDLER_SCREW_L, direction=1)
    nut = la.nyloc_x(HOUSING_HX + NYLOC_H / 2, BELT_Y, AXLE_Z)
    sensors = la.ss49e(ARM_MIN) + la.ss49e(ARM_MAX)
    chassis = m.make_chassis()
    hopper = m.make_hopper()
    lid = m.place_lid(m.make_lid())
    washers, guide_screws = washers_and_screws()
    jack, jack_nut = usb_jack()
    LIFT_FOCUS = (-36, 56, -74, 30, DECK_BOT - 1, DECK_TOP + 20)

    steps = []
    P = "Prep: inserts and magnets"
    steps += [
        Step(P, "inserts_chassis", "Heat-set inserts in the chassis edges",
             ["Soldering iron at about 220 °C (PLA). Set an M3 insert in each of the 8",
              "holes in the side edges of the deck, 2 per side.",
              "Push gently and straight until it is flush, then hold something flat on",
              "it for a few seconds while it cools."],
             [Piece("chassis", chassis, GREY)] + insert_pieces(RIVET_INSET, "m3 low"),
             hw=[HW(8, "insert", "M3 heat-set insert", (4.5, 5.0))],
             note="The walls screw into these, so keep them straight and flush.",
             labels=[((RIVET_U, -HALF - 18, RIVET_INSET + 22), "2 per side")]),
        Step(P, "inserts_m4", "M4 inserts under the deck",
             ["Turn the chassis over. Set the 4 M4 inserts in the holes near the corners",
              "of the deck's underside. These take the hit-panel guide screws."],
             [Piece("m4 inserts", m4_inserts(), NEW, (0, 0, -25))],
             hw=[HW(4, "insert", "M4 heat-set insert", (6.0, 7.0))],
             flip=True, view=(30, -38)),
        Step(P, "inserts_hopper", "Heat-set inserts in the hopper",
             ["Same again on the hopper: one M3 insert in each of the 8 holes on the",
              "outside faces of the four corner columns, 2 per side."],
             [Piece("hopper", hopper, PINK)] + insert_pieces(RIVET_Z[1], "m3 high"),
             hw=[HW(8, "insert", "M3 heat-set insert", (4.5, 5.0))],
             bench=True),
        Step(P, "magnets_hopper", "Magnets in the hopper columns",
             ["Stack all 8 lid magnets into one column so they agree. Take them off the",
              "SAME end of the stack, one at a time, and press one into the pocket on top",
              "of each corner column with a drop of CA glue.",
              "Put a marker dot on the face that shows."],
             [Piece("magnets hopper", hopper_magnets(), NEW, (0, 0, 30))],
             hw=[HW(4, "magnet", "6×3 mm magnet"), HW(1, "text", "CA glue")],
             bench=True, show=("hopper", "m3 high (0, -1, 0)", "m3 high (1, 0, 0)",
                                    "m3 high (0, 1, 0)", "m3 high (-1, 0, 0)"), view=(40, -38)),
        Step(P, "magnets_lid", "Magnets in the lid",
             ["Lid upside down. Before gluing each lid magnet, hold it over a column",
              "magnet: it must PULL toward it. Then press it into a pocket in the lid's",
              "underside with a drop of CA."],
             [Piece("lid", lid, YELLOW),
              Piece("magnets lid", lid_magnets(), NEW, (0, 0, -30))],
             hw=[HW(4, "magnet", "6×3 mm magnet"), HW(1, "text", "CA glue")],
             note="A magnet glued the wrong way round pushes the lid off. Test each one first.",
             bench=True, flip=True, view=(35, -38)),
        Step(P, "caps_lid", "Rivet caps on the lid",
             ["Lid right way up. Press a rivet cap into each of the 4 shallow holes on",
              "top, with a small drop of CA."],
             [Piece("lid caps", lid_caps(), NEW, (0, 0, 25), final=BROWN)],
             hw=[HW(4, "cap", "rivet cap (printed)"), HW(1, "text", "CA glue")],
             bench=True, show=("lid", "magnets lid"), view=(35, -38)),
        Step(P, "magnet_hit", "Magnet in the hit panel",
             ["One magnet into the pocket on top of the small round post on the hit",
              "panel (the side with the four bosses). Drop of CA. Either way up."],
             [Piece("hit panel", m.make_hit_panel(), PINK),
              Piece("hit magnet", hit_magnet(), NEW, (0, 0, 25))],
             hw=[HW(1, "magnet", "6×3 mm magnet"), HW(1, "text", "CA glue")],
             bench=True, view=(35, -38),
             labels=[((HALL_XY[0], HALL_XY[1], 60), "magnet")]),
        Step(P, "hall_pins", "Hall sensors: which leg is which",
             ["There are three SS49E Hall sensors: HIT (under the deck), lift BOTTOM",
              "and lift TOP. Hold one with the flat printed face toward you, legs down:",
              "left leg VCC, middle GND, right OUT. Give each the same colours:",
              "red = VCC, black = GND, yellow (or any other) = OUT."],
             image="images/assembly/manual/hall_1.png",
             hw=[HW(3, "sensor", "SS49E Hall sensor")]),
        Step(P, "hall_leads", "Solder leads onto the Hall sensors",
             ["Do this now, before they are glued in. Three wires per sensor: about",
              "15 cm for HIT, 20 cm for BOTTOM, 30 cm for TOP. Heat-shrink on the wire",
              "first, then solder each wire to its leg about 5 mm from the body and",
              "shrink it over the joint. Tape-label each bundle HIT / BOTTOM / TOP."],
             image="images/assembly/manual/hall_2.png",
             hw=[HW(9, "text", "hookup wire (3 red, 3 black, 3 yellow)"),
                 HW(9, "text", "heat-shrink, ~1.5 cm, 1.5-2 mm"), HW(1, "text", "solder + iron")],
             note="The legs are only 1.3 mm apart: the heat-shrink is what stops them touching. "
                  "No heat-shrink? Wrap each joint in a thin strip of electrical tape."),
    ]

    P = "Chassis: sensor and speaker"
    steps += [
        Step(P, "hit_sensor", "Hit sensor under the deck",
             ["Chassis upside down. Feed the HIT sensor's three wires through the small",
              "hole next to the pocket, then lay the sensor flat in the pocket, printed",
              "face toward you (it faces the hit panel), legs bent into the hole.",
              "A dab of hot glue. The wires come out on top, next to the perfboard spot."],
             [Piece("hit sensor", hit_sensor(), NEW, (0, 0, -25), final=DARK)],
             hw=[HW(1, "sensor", "SS49E Hall sensor"), HW(1, "text", "hot glue")],
             flip=True, view=(40, -60), focus=(-10, 75, -10, 75, DECK_BOT - 5, DECK_TOP + 5),
             labels=[((HALL_XY[0], HALL_XY[1], DECK_BOT - 18), "SS49E")]),
        Step(P, "speaker", "Speaker in its seat",
             ["Chassis right way up. Drop the speaker into the round seat at the",
              "front-left of the deck, cone facing DOWN (it plays through the grille",
              "and the hit panel). Hot glue around the rim."],
             [Piece("speaker", speaker(), NEW, (0, 0, 40), final=DARK)],
             hw=[HW(1, "text", "40 mm speaker"), HW(1, "text", "hot glue")],
             labels=[((SPEAKER_XY[0], SPEAKER_XY[1], DECK_TOP + 70), "cone down")]),
    ]

    P = "Lift"
    steps += [
        Step(P, "blocks", "Chassis up on blocks",
             ["Stand the chassis on two blocks or books 30-40 mm tall, set in from the",
              "edges as shown. The car pokes out under the deck, the housing screws",
              "go in from below, and later the walls slide down past the blocks.",
              "Keep it on these blocks until the hit-panel steps."],
             [Piece("blocks", blocks(), WOOD, (0, 0, -30), final=WOOD)],
             hw=[HW(2, "text", "blocks or books, 30-40 mm tall")],
             view=(14, -38)),
        Step(P, "pulley", "Pulley onto the motor shaft",
             ["On the table. Hub (the end with the set screws) toward the motor. Turn it",
              "so a set screw sits on the FLAT of the D-shaft and snug it lightly with",
              "the small hex key. You line it up in the next step."],
             [Piece("motor", motor, METAL, final=METAL),
              Piece("pulley", pulley, NEW, (-30, 0, 0), final=METAL)],
             hw=[HW(1, "text", "N20 gear motor"), HW(1, "text", "GT2 20T pulley, 3 mm bore"),
                 HW(1, "text", "1.5 mm hex key")],
             bench=True, view=(20, -60),
             labels=[((MOTOR_X0 + MOTOR_L / 2, BELT_Y, MOTOR_Z + 14), "N20 motor"),
                     ((-30, BELT_Y, MOTOR_Z + 17), "GT2 20T pulley")]),
        Step(P, "motor", "Motor into its cradle",
             ["Lay the motor in the U-channel, shaft toward the tube, pulley in the",
              "pocket in the deck. Slide the pulley along the shaft until its teeth line",
              "up with the slot in front of the round tube socket, then tighten its set",
              "screw. Strap the motor down with two zip ties through the slots."],
             [Piece("motor+pulley", motor + pulley, NEW, (0, 0, 35), final=METAL),
              Piece("zip ties", la.zip_ties(), WHITE, (0, 0, 70), final=WHITE)],
             hw=[HW(2, "ziptie", "small zip tie")],
             note="From now on don't turn the pulley by hand: the gearbox barely turns backwards.",
             focus=LIFT_FOCUS,
             labels=[((MOTOR_X0 + MOTOR_L - 8, BELT_Y, MOTOR_Z + 82), "zip ties")]),
        Step(P, "car_magnet", "Magnet in the car's belt clamp",
             ["On the table. A drop of CA in the round pocket on the RIGHT face of the",
              "belt clamp (the end of the car's arm). Press the magnet in flush.",
              "Either way up."],
             [Piece("car", car, GREY),
              Piece("car magnet", la.magnet(), NEW, (22, 0, 0), final=MAGNET_C)],
             hw=[HW(1, "magnet", "6×3 mm magnet"), HW(1, "text", "CA glue")],
             bench=True, view=(20, -20),
             labels=[((30, STRAND_Y - 2.2, ZA + 12), "magnet")]),
        Step(P, "lift_sensors", "Lift sensors into the belt housing",
             ["On the table. The two pockets on the RIGHT wall of the housing take one",
              "SS49E each, slid in from above: legs UP, flat printed face against the",
              "housing. Lower = BOTTOM sensor, upper = TOP sensor (check the labels).",
              "A dab of glue each. Bend the wires out to the right and let them hang down."],
             [Piece("housing", m.make_housing(), GREY),
              Piece("bottom sensor", la.ss49e(ARM_MIN), NEW, (0, 0, 22)),
              Piece("top sensor", la.ss49e(ARM_MAX), NEW, (0, 0, 22))],
             hw=[HW(2, "sensor", "SS49E Hall sensor"), HW(1, "text", "glue")],
             bench=True, view=(18, -25),
             labels=[((HOUSING_HX + 14, STRAND_Y - 2.2, ARM_MIN + 6), "BOTTOM"),
                     ((HOUSING_HX + 14, STRAND_Y - 2.2, ARM_MAX + 6), "TOP")]),
        Step(P, "car", "Car into the chassis",
             ["Straight down into the round hole in the deck, arm to the FRONT (over",
              "the pulley). It stops when the sloped web under the arm rests in the",
              "slot in the deck."],
             [Piece("car", car + la.magnet(), NEW, (0, 0, 80))],
             focus=(-60, 60, -80, 40, DECK_BOT - 20, DECK_TOP + 130)),
        Step(P, "tube", "Tube over the car",
             ["Slot to the FRONT (the arm runs in it), window to the BACK, small rib",
              "to the RIGHT. Slide it down over the car into the round socket."],
             [Piece("tube", m.make_tube(), TUBE, (0, 0, 120), final=TUBE)],
             view=(24, -38), hide=("blocks",)),
        Step(P, "belt", "Belt and pinch screw",
             ["Cut the belt to 123 teeth (246 mm). Teeth toward the pulley, feed one",
              "end under the pulley and up into the clamp slot from BELOW, until you",
              "see it in the screw hole. The other end goes into the slot from ABOVE",
              "until it touches the first. Screw the M3×8 in from the LEFT until it",
              "pinches both ends (it cuts its own thread)."],
             [Piece("belt", belt, BELT, final=BELT),
              Piece("pinch screw", pinch, NEW, (-25, 0, 0), final=METAL)],
             hw=[M3(8, 1, "button head"), HW(1, "text", "GT2 belt, 123 teeth (246 mm)")],
             note="Do this before the housing: the screw is out of reach once it is on. "
                  "Longer than M3×8 hits the magnet.",
             view=(18, -125), hide=("blocks",), focus=(-45, 25, -60, -15, 25, 160),
             labels=[((-34, STRAND_Y + 1.6, ZA + 10), "M3×8"),
                     ((0, BELT_Y - 20, IDLER_Z - 25), "belt loop stands up")]),
        Step(P, "housing", "Belt housing and its 2 screws",
             ["Lower the housing straight down, foot tab to the FRONT, belt loop out",
              "of the opening at the top and the arm inside. The notch in the right",
              "wall goes over the pulley hub. From under the deck, two M3×14 up into",
              "the foot tab."],
             [Piece("housing", m.make_housing() + sensors, NEW, (0, 0, 130)),
              Piece("housing screws", housing_screws, METAL, (0, 0, -40), final=METAL)],
             hw=[M3(14, 2, "button head")],
             note="M3×14 (12-16 work). M3×8 is too short to get through the 10 mm deck.",
             view=(14, -38),
             labels=[((0, hs[0][1], DECK_BOT - 52), "2 × M3×14 from below")]),
        Step(P, "idler", "Idler at the top",
             ["Slip the idler into the top of the belt loop through the opening. Push",
              "the M3×25 in from the LEFT through the housing and the idler. Nyloc on",
              "the right, snug: the idler must still spin."],
             [Piece("idler", idler, NEW, (0, 0, 30), final=METAL),
              Piece("axle", axle, METAL, (-35, 0, 0), final=METAL),
              Piece("nut", nut, METAL, (25, 0, 0), final=METAL)],
             hw=[HW(1, "socket", "M3×25 socket head", (3, 25)), HW(1, "nut", "M3 nyloc nut"),
                 HW(1, "text", "GT2 20T toothless idler")],
             view=(22, -60), focus=(-60, 50, -70, -20, 95, 185),
             labels=[((-46, BELT_Y, AXLE_Z + 10), "M3×25"),
                     ((38, BELT_Y, AXLE_Z + 10), "nyloc"),
                     ((0, BELT_Y, AXLE_Z + 46), "idler")]),
    ]

    P = "Electronics: the perfboard"
    PB = "images/assembly/manual/perfboard_{}.png"
    steps += [
        Step(P, "perf_layout", "Place the Nano and DFPlayer",
             ["Perfboard holes are NOT connected to each other: every connection is a",
              "wire you add underneath. Set the Nano along one long edge, USB-C port",
              "hanging just over the edge. Leave a gap and put the DFPlayer below it,",
              "SD card slot facing OUT so the card can come out."],
             image=PB.format(1),
             hw=[HW(1, "text", "5×7 cm perfboard"), HW(1, "text", "Nano R4 (with header pins)"),
                 HW(1, "text", "DFPlayer Mini")],
             note="Every pin of both rows must go through a hole, not onto the solid pad strip "
                  "along the board edge. The Nano's right-hand row carries D5, D6, D9, D10, D11."),
        Step(P, "solder_nano", "Solder the Nano's pins",
             ["Iron at about 330 °C for leaded solder, 350-370 °C for lead-free.",
              "Solder ONE corner pin, check the Nano sits flat and square, then do the",
              "rest: heat pin and pad together for a second, feed solder into the joint",
              "(not onto the iron), stop at a small shiny cone. Solder every pin."],
             image=PB.format(1),
             hw=[HW(1, "text", "solder + soldering iron")],
             note="No Nano header pins? Solder a header strip onto the Nano first. "
                  "Female header sockets (optional) let you unplug the modules later."),
        Step(P, "solder_df", "Solder the DFPlayer's pins",
             ["Same again for the DFPlayer: one corner pin first, check it sits flat,",
              "then all 16 pins."],
             image=PB.format(1),
             hw=[HW(1, "text", "solder")]),
        Step(P, "trim_flip", "Trim the pins and turn the board over",
             ["Cut every pin just above its solder cone (about 1 mm) with flush cutters,",
              "holding a finger over it so the bit doesn't fly. Then flip the board over",
              "left-to-right. All the wiring from here on is on this side."],
             image=PB.format(2),
             hw=[HW(1, "text", "flush cutters")],
             note="DFPlayer pins: 1 VCC, 2 RX, 3 TX, 6 + 8 speaker, 7 + 10 GND. Pin 1 and pin 16 are at "
                  "the same end. The two GND pins beep (continuity) to the SD card's metal case."),
        Step(P, "rails", "Two bare wires: the power rails",
             ["A rail is a long bare wire many things connect to. Straighten two bare",
              "wires (cut resistor legs or stripped solid wire). Lay one along column D",
              "(+5 V) and one along column B (GND), rows 2-14, and solder each to a pad",
              "every 3 holes. Mark + and - on the top side."],
             image=PB.format(3),
             hw=[HW(2, "text", "bare wire, ~4 cm")]),
        Step(P, "power_wires", "Power wires to the rails",
             ["INSULATED wire, stripped 3 mm at each end. Nano 5V and DFPlayer VCC to",
              "the +5 V rail; Nano GND and DFPlayer GND to the GND rail. Solder each end",
              "onto the pin stub or straight onto the rail wire."],
             image=PB.format(4),
             hw=[HW(4, "text", "insulated hookup wire")],
             note="Insulated wires may cross a rail; bare wire never may. Check now: multimeter on "
                  "continuity, +5 V rail to GND rail must NOT beep."),
        Step(P, "data_wires", "The two data wires",
             ["Nano D10 straight to DFPlayer TX (pin 3). Nano D11 to one leg of the",
              "1 kΩ resistor; its other leg to DFPlayer RX (pin 2). The resistor goes in",
              "from the top through two free holes, legs soldered underneath."],
             image=PB.format(5),
             hw=[HW(1, "text", "1 kΩ resistor"), HW(2, "text", "insulated hookup wire")],
             note="The 1 kΩ resistor stops a buzz from the speaker."),
        Step(P, "usb_jack", "USB-C jack through the right wall",
             ["Do this BEFORE soldering the jack's leads: the jack only fits through the",
              "hole on its own. The right wall is the one with the round 12 mm hole.",
              "Push the leads through from the OUTSIDE, then the jack, nut on the inside,",
              "finger tight plus a quarter turn. The wall now stays tethered to the board."],
             [Piece("right wall", wall("right"), YELLOW),
              Piece("right glyph", wall_art("right")[0], GLYPH_C),
              Piece("right shadow", wall_art("right")[1], BROWN),
              Piece("jack", jack, NEW, (60, 0, 0)), Piece("jack nut", jack_nut, NEW, (-40, 0, 0))],
             hw=[HW(1, "text", "USB-C panel jack + nut"), HW(1, "text", "right wall (round hole)")],
             note="Leave the leads long (about 25 cm) so the wall can sit beside the block while you work.",
             bench=True, view=(20, 35),
             labels=[((S / 2 + 75, -USB_JACK[0], USB_JACK[1] + 22), "jack (outside)"),
                     ((S / 2 - 45, -USB_JACK[0], USB_JACK[1] + 22), "nut (inside)")]),
        Step(P, "cap_led", "USB-C power, big capacitor, LED plug",
             ["USB-C jack leads (jack already through the wall): red to +5 V, black to",
              "GND. 1000 µF capacitor: long leg to +5 V, striped leg to GND. LED plug:",
              "3 header pins: one to +5 V, one to GND, one through the 330 Ω resistor",
              "to Nano D6."],
             image=PB.format(6),
             hw=[HW(1, "text", "1000 µF capacitor"), HW(1, "text", "330 Ω resistor"),
                 HW(3, "text", "male header pins (LED plug)")],
             note="The capacitor is polarised: striped leg to GND or it can pop. It smooths the "
                  "current bursts from the LEDs and motor so the Nano doesn't reset."),
    ]
    P = "Electronics: on the deck"
    steps += [
        Step(P, "boards", "Boards on the deck",
             ["Stick the perfboard on the back half of the deck with foam tape (or",
              "zip-tie it through the hole grid), Nano USB port toward the LEFT edge.",
              "The MX1508 motor driver goes next to the motor. Keep the right wall",
              "(with the USB-C jack) beside the block."],
             [Piece("perfboard", perfboard() + nano() + dfplayer(), NEW, (0, 0, 45), final=GREEN),
              Piece("mx1508", mx1508(), NEW, (0, 0, 45), final=BLUE)],
             hw=[HW(1, "text", "MX1508 motor driver"), HW(1, "text", "foam tape or zip ties")],
             note="The spot shown is a suggestion: anywhere on the hole grid works.",
             view=(40, -38),
             labels=[((-15, 60, PERF_Z + 40), "perfboard"), ((40, -12, DECK_TOP + 40), "MX1508")]),
        Step(P, "sensor_route", "Route the Hall sensor wires",
             ["HIT: already up through its hole, right beside the perfboard. BOTTOM and",
              "TOP: run both bundles straight down the right side of the housing, past",
              "the motor, then across the deck to the perfboard. A dab of hot glue",
              "every few cm keeps them flat and away from the belt and the car."],
             [Piece("wire hit", wire_tube(route_hit()), (0.85, 0.25, 0.65), final=(0.85, 0.25, 0.65)),
              Piece("wire bottom", wire_tube(route_bottom()), (0.25, 0.47, 0.86), final=(0.25, 0.47, 0.86)),
              Piece("wire top", wire_tube(route_top()), (0.08, 0.63, 0.63), final=(0.08, 0.63, 0.63))],
             hw=[HW(1, "text", "hot glue")],
             note="The TOP sensor's wires must hug the housing: the hopper has a notch right there "
                  "that they run down through once it is on. Nothing may touch the belt.",
             view=(18, -35), hide=("blocks",),
             labels=[((SX + 30, SY, ARM_MAX + 18), "TOP"), ((SX + 30, SY, ARM_MIN + 20), "BOTTOM"),
                     ((HALL_XY[0] + 20, HALL_XY[1] + 4, DECK_TOP + 30), "HIT"),
                     ((10, 50, PERF_Z + 30), "perfboard")]),
        Step(P, "sensor_solder", "Hall sensor wires onto the perfboard",
             ["Each sensor: red (VCC) onto the +5 V rail, black (GND) onto the GND rail,",
              "yellow (OUT) to its Nano pin: HIT to A0, BOTTOM to A1, TOP to A2.",
              "Speaker: its two wires to DFPlayer pins 6 and 8, either way round."],
             image="images/assembly/manual/perfboard_7.png",
             hw=[HW(1, "text", "solder + iron")],
             note="Mixed up BOTTOM and TOP? The car will stop at the wrong end. Swap the two "
                  "yellow wires (A1/A2)."),
        Step(P, "motor_driver", "Motor driver (MX1508)",
             ["+ to the +5 V rail, − to the GND rail. IN1 to Nano D5, IN2 to Nano D9.",
              "The motor's two wires go in the two MOTOR-A holes, either way round.",
              "IN3, IN4 and MOTOR-B stay empty. Solder the 100 nF capacitor across the",
              "motor's own two tabs."],
             image="images/assembly/manual/mx1508.png",
             hw=[HW(1, "text", "100 nF ceramic capacitor"), HW(6, "text", "insulated hookup wire")],
             note="Some MX1508 boards print OUT1/OUT2 instead of MOTOR-A: same thing. Then "
                  "continuity check again: +5 V to GND must NOT beep."),
        Step(P, "flash", "Flash and test BEFORE closing it up",
             ["Copy audio/sd to a FAT32 microSD card (folder 01 at the root) and put it",
              "in the DFPlayer. Flash firmware/mystery_block over the Nano's USB.",
              "Power the USB-C jack from a USB-A brick + A-to-C cable: chime, ring",
              "shimmer, car drives DOWN.",
              "Send f in the Serial Monitor (115200): the car rises, waits, comes down.",
              "Wave a magnet under the HIT sensor: coin sound + lift."],
             hw=[HW(1, "text", "microSD card, 1-32 GB"), HW(1, "text", "USB cable for the Nano"),
                 HW(1, "text", "USB-A brick + USB-A to USB-C cable")],
             note="The hopper closes the electronics bay. Once it is on you can't reach the "
                  "Nano or the SD card without taking a wall off, so test everything now. "
                  "Never plug in the Nano's USB and the USB-C jack at the same time. "
                  "Use a USB-A to USB-C cable: a USB-C to USB-C charger gives 0 V on this jack.",
             view=(40, -38), image_from="boards"),
    ]

    P = "Hopper and light"
    steps += [
        Step(P, "hopper_notch", "Check the notch beside the housing",
             ["Hoppers printed before Dec 14 don't have this notch, and won't go down past",
              "the TOP sensor without it. Cut it out: on the RIGHT edge of the slot the",
              "housing goes through, front end, 5 mm wide x 8 mm long, the full height.",
              "Drill a few 3-4 mm holes in a row, then clean up with a knife and file."],
             [Piece("hopper new", hopper, PINK),
              Piece("notch", hopper_notch_fill(), NEW, (0, 0, 0))],
             hw=[HW(1, "text", "drill 3-4 mm, hobby knife, small file")],
             note="New hopper prints (stl/hopper.stl from now on) already have it. The TOP "
                  "sensor's wires run down through this notch.",
             bench=True, view=(62, 70), focus=(-20, 35, -66, -18, SLAB_BOT, 112),
             labels=[((NX + 6, SY - 4, 112), "cut this out (orange)"),
                     ((0, -50, 122), "housing slot")]),
        Step(P, "hopper", "Hopper over the tube",
             ["Thread the LED-ring lead (plug end first) up through the round wire hole",
              "at the front-right of the hopper floor. Lower the hopper over the tube",
              "and housing: rib in the slot, housing through its cutout, the TOP",
              "sensor's wires sliding into the notch, the four corner pegs into the",
              "holes underneath. It rests there; the walls clamp it."],
             [Piece("hopper", hopper + m3_inserts(RIVET_Z[1]) + hopper_magnets(), NEW, (0, 0, 90), final=PINK)],
             note="The wire hole is 8 mm: a Dupont plug goes through, a JST-XH plug may not.",
             view=(24, -38)),
        Step(P, "collar", "LED collar and ring",
             ["Slide the LED collar down onto the top of the tube, disc down, until its",
              "top is about 2 mm below the tube top. Lock it with the M3 screw in its",
              "side (or a wrap of tape). Hot glue the 24-LED ring on the disc, LEDs UP,",
              "and plug in its lead."],
             [Piece("collar", collar(), NEW, (0, 0, 40), final=GREY),
              Piece("led ring", led_ring(), NEW, (0, 0, 70), final=DARK)],
             hw=[HW(1, "screw", "M3×6 (optional)", (3, 6)), HW(1, "text", "24-LED WS2812 ring"),
                 HW(1, "text", "hot glue")],
             note="The collar screw is not in the BOM: any short M3 (4-8 mm) works, or use tape.",
             view=(35, -38)),
    ]

    P = "Walls and lid"
    walls = []
    for side, title, extra in (
            ("back", "Back wall", ["The back wall has two holes high up for wall mounting."]),
            ("right", "Right wall", ["The USB-C jack is already in it and wired: tuck the leads in,",
                                     "don't pull them."]),
            ("front", "Front wall", []),
            ("left", "Left wall", ["The mitred corners close with a hairline V-groove."])):
        out = np.array(OUTWARD[side], float)
        art_g, art_s = wall_art(side)
        pcs = [Piece(f"wall {side}", wall(side), NEW, tuple(out * 70), final=YELLOW),
               Piece(f"glyph {side}", art_g, GLYPH_C, tuple(out * 70), final=GLYPH_C, arrow=False),
               Piece(f"shadow {side}", art_s, BROWN, tuple(out * 70), final=BROWN, arrow=False),
               Piece(f"screws {side}", wall_screws(side), METAL, tuple(out * 120), final=METAL)]
        if side == "right":
            pcs += [Piece("usb jack", jack + jack_nut, DARK, tuple(out * 70), final=DARK, arrow=False)]
        view = {"back": (20, 135), "right": (20, 35), "front": (20, -60), "left": (20, -140)}[side]
        walls.append(Step(P, f"wall_{side}", title,
                          ["Hold the wall against the core and start all four M3×8 by hand",
                           "through the rivet holes (two into the deck, two into the hopper)",
                           "before tightening any of them."] + extra,
                          pcs, hw=[M3(8, 4, "button head")], view=view))
    steps += [
    ] + walls + [
        Step(P, "wall_caps", "Rivet caps",
             ["Press a rivet cap into each of the 16 rivet holes over the screw heads.",
              "If one is loose, a tiny dot of hot glue (it still pries off if you ever",
              "need to take a wall off)."],
             [Piece(f"caps {s}", wall_caps(s), NEW, tuple(np.array(OUTWARD[s]) * 30), final=BROWN)
              for s in ("front", "right", "back", "left")],
             hw=[HW(16, "cap", "rivet cap (printed)")], view=(20, -38)),
        Step(P, "lid", "Lid on",
             ["Lid on top, round hole over the tube. The magnets click it into place.",
              "Lift it off to load capsules."],
             [Piece("lid all", lid + lid_magnets() + lid_caps(), NEW, (0, 0, 60), final=YELLOW)],
             view=(28, -38)),
    ]

    P = "Hit panel"
    steps += [
        Step(P, "flip", "Turn it over onto the lid",
             ["Turn the whole block over so it stands on its lid, and take out the two",
              "blocks. The bottom of the deck is now on top, with the four M4 inserts."],
             remove=("blocks",), flip=True, view=(30, -38)),
        Step(P, "sleeves", "O-rings and sleeves",
             ["Roll an O-ring onto each printed sleeve and stand one sleeve on each",
              "M4 insert. The O-ring ends up between the panel boss and the deck:",
              "it is the bumper."],
             [Piece("sleeves", sleeves(), NEW, (0, 0, -40), final=GREY),
              Piece("orings", orings(), DARK, (0, 0, -55), final=DARK)],
             hw=[HW(4, "oring", "O-ring 8 mm ID × 2 mm"), HW(4, "text", "sleeve (printed)")],
             flip=True, view=(30, -38)),
        Step(P, "hit_panel", "Hit panel and 4 guide screws",
             ["Lay the hit panel on, bosses down over the sleeves (the magnet post goes",
              "next to the hit sensor). In each corner: washer on an M4×30, through the",
              "panel and sleeve into the insert. Tighten until snug. The sleeve is the",
              "spacer, so you can't squash anything."],
             [Piece("hit panel", m.make_hit_panel() + hit_magnet(), NEW, (0, 0, -50), final=PINK),
              Piece("washers", washers, METAL, (0, 0, -90), final=METAL),
              Piece("guide screws", guide_screws, METAL, (0, 0, -120), final=METAL)],
             hw=[HW(4, "screw", "M4×30 button head", (4, 30)), HW(4, "washer", "M4 washer, 12 mm OD")],
             flip=True, view=(30, -38)),
        Step(P, "panel_check", "Check the panel moves",
             ["Turn the block back up. The panel hangs 4 mm and falls back freely when",
              "you push it up. If it sticks, open the boss holes a little with an",
              "8.5 mm drill."],
             view=(-18, -38)),
    ]

    P = "Finish"
    steps += [
        Step(P, "load", "Load and test",
             ["Lid off, pour in 15-19 capsules (32 mm), lid back on. Hold the block up",
              "and tap the bottom: coin sound, gold flash, a capsule rises out of the",
              "lid and waits 8 s. Every 10th hit is a bonus."],
             [Piece("capsule", capsule(), (0.95, 0.25, 0.55))],
             hw=[HW(19, "text", "32 mm capsules (up to)")],
             view=(24, -38), lift=LIFT_TRAVEL),
        Step(P, "mount", "Mount it on the wall",
             ["Head height. Mark the two holes in the back wall (56 mm apart, 143 mm",
              "above the bottom), drill and fit anchors. Lid off, capsules out, and",
              "drive the two screws from inside with a stubby screwdriver. Run the",
              "USB-A to USB-C cable down from the right side."],
             hw=[HW(2, "text", "#8 / 4 mm wood screw + wall anchor")],
             view=(20, 120), lift=0.0,
             labels=[((0, S / 2 + 10, 143 + 28), "2 mount holes")]),
    ]
    return steps




# --------------------------------------------------------------------------
# rendering the step pictures
# --------------------------------------------------------------------------
def tessellate(steps):
    for st in steps:
        for p in st.pieces:
            p.tri = tris(p.shape, 0.3)


def final_color(p):
    if p.final is not None:
        return p.final
    return GREY if p.color == NEW else p.color


def scenes(steps):
    """(items, moving pieces) for every step. Build steps add their pieces to
    the build; bench (on the table) steps keep theirs in a side list that only
    later bench steps can show. Sub-assemblies join the build later as one
    piece (hopper with inserts + magnets, car with magnet, ...)."""
    installed, bench = {}, {}
    out = []
    for st in steps:
        for r in st.remove:
            installed.pop(r, None)
        items, moving = [], []
        if st.bench:
            items += [bench[n] for n in st.show if n in bench]
        else:
            for name, (t, c) in installed.items():
                if name in st.hide:
                    continue
                if st.lift and name in ("car", "pinch screw"):
                    t = t + np.array([0, 0, st.lift])
                items.append((t, c))
        for p in st.pieces:
            items.append((p.tri + np.array(p.move, float), p.color))
            moving.append(p)
        out.append((items, moving))
        dest = bench if st.bench else installed
        for p in st.pieces:
            dest[p.name] = (p.tri, final_color(p))
    return out


def piece_centres(p):
    """One arrow per separate solid (4 inserts -> 4 arrows), else the centre."""
    try:
        sols = p.shape.solids()
    except AttributeError:
        sols = []
    if 1 < len(sols) <= 24:
        out = []
        for so in sols:
            bb = so.bounding_box()
            out.append(np.array([(bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2,
                                 (bb.min.Z + bb.max.Z) / 2]))
        return out
    return [p.tri.reshape(-1, 3).mean(0)]


def _flip(t):
    return t @ FLIP.T + np.array([0, 0, S])


def render_step(k, st, items, moving):
    path = IMG / f"{k + 1:02d}_{st.slug}.png"
    if st.image:
        return ROOT / st.image
    arrows = []
    for p in moving:
        if any(p.move) and p.arrow:
            mv = np.array(p.move, float)
            for c in piece_centres(p):
                arrows.append((c + mv * 0.85, c + mv * 0.25))
    labels = list(st.labels)
    bounds = None
    if st.focus:
        f = st.focus
        bounds = np.array([[x, y, z] for x in f[:2] for y in f[2:4] for z in f[4:]], float)
    if st.flip:
        items = [(_flip(t), c) for t, c in items]
        arrows = [(_flip(a[None])[0], _flip(b[None])[0]) for a, b in arrows]
        labels = [(_flip(np.array(p, float)[None])[0], s) for p, s in labels]
        if bounds is not None:
            bounds = _flip(bounds)
    elev, azim = st.view
    render(items, path, elev=elev, azim=azim, px=1100, ss=2, margin=0.07,
           arrows=arrows, labels=labels, bounds=bounds)
    return path


# --------------------------------------------------------------------------
# pages
# --------------------------------------------------------------------------
DPI = 200
PW, PH = int(8.5 * DPI), int(11 * DPI)
MM = DPI / 25.4                     # pixels per mm: hardware drawn 1:1
INK = (25, 25, 25)
ACCENT = (230, 120, 20)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default()


def draw_icon(d, x, y, hw):
    """Draw hardware at actual size with its left/centre at (x, y). Returns width."""
    k = hw.kind
    if k in ("screw", "socket"):
        dia, L = hw.size
        hh = (1.65 if dia == 3 else 2.2) * MM
        hd = (5.7 if dia == 3 else 7.6) * MM
        if k == "socket":
            hh, hd = dia * MM, 5.5 * MM
        sw = dia * MM
        if k == "socket":
            d.rectangle((x, y - hd / 2, x + hh, y + hd / 2), fill=(150, 150, 155), outline=INK, width=2)
        else:
            d.chord((x - hh, y - hd / 2, x + hh, y + hd / 2), 90, 270, fill=(150, 150, 155), outline=INK, width=2)
            d.line((x, y - hd / 2, x, y + hd / 2), fill=INK, width=2)
        x1 = x + hh + L * MM if k == "socket" else x + L * MM
        xs = x + hh if k == "socket" else x
        d.rectangle((xs, y - sw / 2, x1, y + sw / 2), fill=(190, 190, 195), outline=INK, width=2)
        p = 0.5 if dia == 3 else 0.7
        t = xs + p * MM
        while t < x1 - 1:
            d.line((t, y - sw / 2, t + p * MM / 2, y + sw / 2), fill=(90, 90, 95), width=1)
            t += p * MM
        return x1 - x + (hh if k != "socket" else 0)
    if k == "insert":
        od, L = hw.size
        d.rectangle((x, y - od / 2 * MM, x + L * MM, y + od / 2 * MM), fill=(205, 165, 70), outline=INK, width=2)
        t = x + 0.8 * MM
        while t < x + L * MM - 2:
            d.line((t, y - od / 2 * MM, t + 0.6 * MM, y + od / 2 * MM), fill=(120, 90, 30), width=2)
            t += 1.0 * MM
        return L * MM
    if k == "nut":
        r = 5.5 / 2 / np.cos(np.pi / 6) * MM
        pts = [(x + r + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 7)[:-1]]
        d.polygon(pts, fill=(170, 170, 175), outline=INK, width=2)
        d.ellipse((x + r - 1.5 * MM, y - 1.5 * MM, x + r + 1.5 * MM, y + 1.5 * MM), fill=(255, 255, 255), outline=INK)
        return 2 * r
    if k == "magnet":
        r = 3 * MM
        d.ellipse((x, y - r, x + 2 * r, y + r), fill=(200, 204, 210), outline=INK, width=2)
        d.rectangle((x + 2 * r + 8, y - 3 * MM, x + 2 * r + 8 + 3 * MM, y + 3 * MM), fill=(200, 204, 210),
                    outline=INK, width=2)
        return 2 * r + 8 + 3 * MM
    if k == "washer":
        r = 6 * MM
        d.ellipse((x, y - r, x + 2 * r, y + r), fill=(185, 185, 190), outline=INK, width=2)
        d.ellipse((x + r - 2.2 * MM, y - 2.2 * MM, x + r + 2.2 * MM, y + 2.2 * MM), fill=(255, 255, 255), outline=INK, width=2)
        return 2 * r
    if k == "oring":
        r = 6 * MM
        d.ellipse((x, y - r, x + 2 * r, y + r), fill=(40, 40, 40))
        d.ellipse((x + 2 * MM, y - 4 * MM, x + 2 * r - 2 * MM, y + 4 * MM), fill=(255, 255, 255))
        return 2 * r
    if k == "ziptie":
        d.rectangle((x, y - 1.25 * MM, x + 14 * MM, y + 1.25 * MM), fill=(240, 240, 235), outline=INK, width=2)
        d.rectangle((x - 2 * MM, y - 2.5 * MM, x + 1 * MM, y + 2.5 * MM), fill=(240, 240, 235), outline=INK, width=2)
        return 14 * MM
    if k == "sensor":
        d.rectangle((x, y - 2 * MM, x + 3 * MM, y + 2 * MM), fill=(40, 40, 45), outline=INK)
        for dy in (-1.27, 0, 1.27):
            d.line((x + 3 * MM, y + dy * MM, x + 14 * MM, y + dy * MM), fill=(150, 150, 150), width=3)
        return 14 * MM
    if k == "cap":
        r = 5 * MM
        d.ellipse((x, y - r, x + 2 * r, y + r), fill=(90, 55, 30), outline=INK, width=2)
        return 2 * r
    return 0


def hw_box(hw_list):
    """Render the 'you need' box; returns an image."""
    f = font(34, True)
    fs = font(27)
    rows = []
    for h in hw_list:
        rows.append(h)
    w = 640
    row_h = [max(80, (h.size[0] if h.kind == "insert" else 12) * MM + 30) if h.kind != "text" else 52 for h in rows]
    hgt = 70 + sum(row_h) + 20
    im = Image.new("RGB", (w, int(hgt)), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, w - 3, hgt - 3), radius=24, outline=INK, width=4, fill=(250, 247, 238))
    d.text((24, 16), "You need", font=font(30, True), fill=INK)
    y = 70
    for h, rh in zip(rows, row_h):
        cy = y + rh / 2
        if h.kind == "text":
            d.text((24, cy), f"{h.qty}×", font=f, fill=ACCENT, anchor="lm")
            d.text((105, cy), h.label, font=fs, fill=INK, anchor="lm")
        else:
            d.text((24, cy), f"{h.qty}×", font=f, fill=ACCENT, anchor="lm")
            iw = draw_icon(d, 115, cy, h)
            d.text((130 + max(iw, 60), cy), h.label, font=fs, fill=INK, anchor="lm")
        y += rh
    return im


def wrap(text, f, width, d):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) > width and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def autocrop(im, pad=20):
    a = np.asarray(im)
    mask = (a < 245).any(axis=2)
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return im
    return im.crop((max(0, xs.min() - pad), max(0, ys.min() - pad),
                    min(im.width, xs.max() + pad), min(im.height, ys.max() + pad)))


def make_page(n, total, st, pic):
    pg = Image.new("RGB", (PW, PH), (255, 255, 255))
    d = ImageDraw.Draw(pg)
    # header
    d.rectangle((0, 0, PW, 130), fill=(250, 196, 40))
    d.text((60, 65), "MYSTERY BLOCK · ASSEMBLY", font=font(34, True), fill=INK, anchor="lm")
    d.text((PW - 60, 65), st.phase, font=font(32), fill=INK, anchor="rm")
    # step number + title
    d.ellipse((60, 170, 220, 330), fill=INK)
    d.text((140, 250), str(n), font=font(84, True), fill=(255, 255, 255), anchor="mm")
    title_lines = wrap(st.title, font(56, True), PW - 320, d)
    for i, ln in enumerate(title_lines):
        d.text((260, 215 + i * 66), ln, font=font(56, True), fill=INK, anchor="lm")
    # picture
    top = 360
    box_im = hw_box(st.hw) if st.hw else None
    im = Image.open(pic).convert("RGB")
    if Path(pic).name.startswith("perfboard_"):
        im = im.crop((0, 127, im.width, 1345))   # board only: the step text replaces its captions
    im = autocrop(im)
    text_h = 50 * len(wrap(" ".join(st.text), font(36), PW - 160, d)) + (200 if st.note else 0)
    avail_h = PH - 120 - text_h - 60 - top
    if box_im is not None:
        pg.paste(box_im, (PW - box_im.width - 50, top - 10))
        # picture left of the box if it fits better there, else below it
        below_top = top + box_im.height + 10
        sc_side = min((PW - box_im.width - 140) / im.width, avail_h / im.height)
        sc_below = min((PW - 120) / im.width, (avail_h - box_im.height - 10) / im.height)
        if sc_side >= sc_below:
            sc, x0, y0 = sc_side, 60, top
        else:
            sc, x0, y0 = sc_below, None, below_top
    else:
        sc, x0, y0 = min((PW - 120) / im.width, avail_h / im.height), None, top
    sc = min(sc, 1.6)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    if x0 is None:
        x0 = (PW - im.width) // 2
    pg.paste(im, (x0, y0))
    # text
    y = max(y0 + im.height, top + (box_im.height if box_im is not None else 0)) + 30
    ft = font(36)
    for para in [" ".join(st.text)]:
        for ln in wrap(para, ft, PW - 160, d):
            d.text((80, y), ln, font=ft, fill=INK)
            y += 50
    if st.note:
        fn = font(32)
        lines = wrap(st.note, fn, PW - 300, d)
        hgt = 40 + 44 * len(lines)
        y += 20
        d.rounded_rectangle((70, y, PW - 70, y + hgt), radius=18, fill=(255, 243, 205), outline=(200, 140, 0), width=3)
        tx, ty = 130, y + hgt / 2
        d.polygon([(tx - 30, ty + 26), (tx + 30, ty + 26), (tx, ty - 28)], fill=(230, 160, 0), outline=INK)
        d.text((tx, ty + 6), "!", font=font(36, True), fill=INK, anchor="mm")
        for i, ln in enumerate(lines):
            d.text((190, y + 20 + i * 44), ln, font=fn, fill=INK)
        y += hgt
    # footer
    d.text((PW / 2, PH - 50), f"{n} / {total}", font=font(28), fill=(110, 110, 110), anchor="mm")
    if st.hw and any(h.kind != "text" for h in st.hw):
        d.text((60, PH - 50), "Hardware box shown at actual size when printed at 100 %",
               font=font(22), fill=(130, 130, 130), anchor="lm")
    return pg


def cover_page(steps, cover_pic):
    pg = Image.new("RGB", (PW, PH), (255, 255, 255))
    d = ImageDraw.Draw(pg)
    d.rectangle((0, 0, PW, 300), fill=(250, 196, 40))
    d.text((PW / 2, 120), "MYSTERY BLOCK", font=font(110, True), fill=INK, anchor="mm")
    d.text((PW / 2, 230), "Step-by-step assembly", font=font(54), fill=INK, anchor="mm")
    im = autocrop(Image.open(cover_pic).convert("RGB"))
    sc = min((PW - 300) / im.width, 1150 / im.height)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    pg.paste(im, ((PW - im.width) // 2, 360))
    y = 360 + im.height + 40
    lines = ["Orange = the part you add in that step. A red arrow shows how it goes in.",
             "Front = the side with the belt housing. Left / right as seen from the front.",
             "Total time: about 3 hours once everything is printed.",
             "Tools: soldering iron (inserts), 1.5 / 2 / 2.5 mm hex keys, 5.5 mm wrench",
             "or pliers, CA glue, hot glue, flush cutters, small screwdriver.",
             f"{len(steps)} steps. Pages 2-3: printed parts and all the hardware."]
    for ln in lines:
        d.text((100, y), ln, font=font(36), fill=INK)
        y += 56
    return pg


def parts_page():
    """Thumbnails of every printed part with quantities."""
    pg = Image.new("RGB", (PW, PH), (255, 255, 255))
    d = ImageDraw.Draw(pg)
    d.rectangle((0, 0, PW, 130), fill=(250, 196, 40))
    d.text((60, 65), "Printed parts", font=font(44, True), fill=INK, anchor="lm")
    parts = [("chassis", m.make_chassis(), 1, GREY), ("hopper", m.make_hopper(), 1, PINK),
             ("tube", m.make_tube(), 1, TUBE), ("car", m.make_car(), 1, GREY),
             ("belt housing", m.make_housing(), 1, GREY), ("hit panel", m.make_hit_panel(), 1, PINK),
             ("walls: front, left,\nback, right", m.make_side_panel("plain"), 4, YELLOW),
             ("lid", m.make_lid(), 1, YELLOW), ("LED collar", m.make_led_collar(), 1, GREY),
             ("sleeve", m.make_sleeve(), 4, GREY), ("rivet cap", m.make_rivet_cap(), 20, BROWN),
             ("capsule (optional)", m.make_capsule()[0], 1, (0.95, 0.25, 0.55))]
    cols, cw = 4, (PW - 120) // 4
    ch = cw + 90
    for i, (name, shp, q, c) in enumerate(parts):
        r, cc = divmod(i, cols)
        x0, y0 = 60 + cc * cw, 200 + r * ch
        im = render([(shp, c)], None, elev=28, azim=-50, px=480, ss=1, margin=0.08, tol=0.5)
        im = autocrop(im).resize((cw - 40, cw - 40), Image.LANCZOS)
        pg.paste(im, (x0 + 20, y0))
        d.multiline_text((x0 + cw / 2, y0 + cw - 20), f"{q}× {name}", font=font(28, True), fill=INK,
                         anchor="ma", align="center")
    return pg


def hardware_page(steps):
    pg = Image.new("RGB", (PW, PH), (255, 255, 255))
    d = ImageDraw.Draw(pg)
    d.rectangle((0, 0, PW, 130), fill=(250, 196, 40))
    d.text((60, 65), "Hardware (actual size at 100 %)", font=font(44, True), fill=INK, anchor="lm")
    rows = [
        (HW(16, "insert", "M3 heat-set insert", (4.5, 5.0)), "chassis edges 8, hopper 8"),
        (HW(4, "insert", "M4 heat-set insert", (6.0, 7.0)), "under the deck"),
        (HW(17, "screw", "M3×8 button head", (3, 8)), "walls 16, belt pinch 1"),
        (HW(2, "screw", "M3×14 button head", (3, 14)), "belt housing to deck"),
        (HW(1, "socket", "M3×25 socket head", (3, 25)), "idler axle"),
        (HW(1, "nut", "M3 nyloc nut"), "idler axle"),
        (HW(4, "screw", "M4×30 button head", (4, 30)), "hit-panel guides"),
        (HW(4, "washer", "M4 washer, 12 mm OD"), "hit-panel guides"),
        (HW(4, "oring", "O-ring 8 mm ID × 2 mm"), "hit-panel bumpers"),
        (HW(10, "magnet", "6×3 mm magnet"), "hopper 4, lid 4, hit panel 1, car 1"),
        (HW(3, "sensor", "SS49E Hall sensor"), "hit, lift bottom, lift top"),
        (HW(2, "ziptie", "small zip tie"), "motor"),
    ]
    y = 190
    f, fs, fn = font(40, True), font(32), font(26)
    for h, use in rows:
        rh = max(90, 12 * MM + 20) if h.kind in ("washer", "oring") else 100
        cy = y + rh / 2
        d.text((70, cy), f"{h.qty}×", font=f, fill=ACCENT, anchor="lm")
        iw = draw_icon(d, 200, cy, h)
        d.text((560, cy - 18), h.label, font=fs, fill=INK, anchor="lm")
        d.text((560, cy + 22), use, font=fn, fill=(100, 100, 100), anchor="lm")
        y += rh
        d.line((70, y, PW - 70, y), fill=(225, 225, 225), width=2)
    y += 30
    extra = ["Also: N20 motor + GT2 20T pulley, GT2 20T toothless idler, GT2 6 mm belt",
             "(123 teeth), 40 mm speaker, 24-LED ring, USB-C panel jack, Nano R4,",
             "DFPlayer + microSD, MX1508, perfboard, caps/resistors (see bom.md).",
             "Not in the BOM: one short M3 (4-8 mm) for the LED collar, or tape."]
    for ln in extra:
        d.text((70, y), ln, font=font(30), fill=INK)
        y += 44
    # 50 mm scale bar to check print scale
    d.line((70, PH - 120, 70 + 50 * MM, PH - 120), fill=INK, width=6)
    d.text((70, PH - 100), "50 mm: measure this to check the print scale", font=font(24), fill=INK)
    return pg


def build_pages(steps, pics):
    PAGES.mkdir(parents=True, exist_ok=True)
    cover = next(p for st, p in zip(steps, pics) if st.slug == "load")
    pages = [cover_page(steps, cover), parts_page(), hardware_page(steps)]
    for k, (st, pic) in enumerate(zip(steps, pics)):
        pages.append(make_page(k + 1, len(steps), st, pic))
    for i, pg in enumerate(pages):
        pg.save(PAGES / f"page_{i + 1:02d}.png", optimize=True)
    rgb = [p.convert("RGB") for p in pages]
    rgb[0].save(PDF, save_all=True, append_images=rgb[1:], resolution=DPI, quality=82)
    print(f"  {PDF.relative_to(ROOT)} ({len(pages)} pages)")


def pic_path(k, st, steps):
    if st.image:
        return ROOT / st.image
    if st.image_from:
        j = next(i for i, s in enumerate(steps) if s.slug == st.image_from)
        return IMG / f"{j + 1:02d}_{steps[j].slug}.png"
    return IMG / f"{k + 1:02d}_{st.slug}.png"


def write_markdown(steps):
    md = ["# Assembly manual", "",
          "Step by step, one or a few parts per step, with the hardware each step needs.",
          "Printable version: [assembly-manual.pdf](assembly-manual.pdf) (the hardware boxes",
          "are actual size when printed at 100 % on US Letter).", "",
          "In every picture the part being added is **orange** and the red arrow shows how it",
          "goes in. **Front** = the side with the belt housing; left / right as seen from the front.",
          "", "Regenerate with `python tools/perfboard_diagram.py` (perfboard pictures) and then",
          "`python cad/manual.py` (about 4 minutes).", ""]
    phase = None
    for k, st in enumerate(steps):
        if st.phase != phase:
            phase = st.phase
            md += [f"## {phase}", ""]
        md += [f"### {k + 1}. {st.title}", ""]
        pic = pic_path(k, st, steps)
        rel = Path("..") / pic.relative_to(ROOT) if not str(pic).startswith(str(ROOT / "docs")) \
            else pic.relative_to(ROOT / "docs")
        md += [f"![]({rel.as_posix()})", ""]
        if st.hw:
            md += ["**You need:** " + ", ".join(f"{h.qty}× {h.label}" for h in st.hw), ""]
        md += [" ".join(st.text), ""]
        if st.note:
            md += [f"> ⚠️ {st.note}", ""]
    (ROOT / "docs" / "assembly-manual.md").write_text("\n".join(md))
    print("  docs/assembly-manual.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", type=int, help="re-render one step picture (1-based)")
    ap.add_argument("--pages-only", action="store_true")
    a = ap.parse_args()
    steps = build_steps()
    IMG.mkdir(parents=True, exist_ok=True)
    if not a.pages_only:
        tessellate(steps)
        for k, (st, (items, moving)) in enumerate(zip(steps, scenes(steps))):
            if a.only and k + 1 != a.only:
                continue
            if st.image or st.image_from:
                continue
            render_step(k, st, items, moving)
            print(f"  {k + 1:02d} {st.slug}", flush=True)
    if a.only:
        sys.exit(0)
    pics = [pic_path(k, st, steps) for k, st in enumerate(steps)]
    build_pages(steps, pics)
    write_markdown(steps)
