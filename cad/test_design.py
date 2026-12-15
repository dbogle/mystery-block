"""Design checks: run with `pytest cad`.

These are the "does it actually fit together and work" tests: printer bed,
stack-up arithmetic, part-to-part interference at rest and at full stroke,
the capsule's path into the lift and up out of the lid, and hopper capacity.
"""
import itertools
import sys
from math import cos, pi, radians, sqrt
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build123d import Box, Pos, Sphere  # noqa: E402

import model as m  # noqa: E402
from params import *  # noqa: E402,F403

TOL = 0.5  # mm^3: allowed overlap (tessellation / touching faces)


def bbox_overlap(a, b):
    A, B = a.bounding_box(), b.bounding_box()
    return (A.min.X < B.max.X and B.min.X < A.max.X and A.min.Y < B.max.Y
            and B.min.Y < A.max.Y and A.min.Z < B.max.Z and B.min.Z < A.max.Z)


def overlap(a, b):
    if not bbox_overlap(a, b):
        return 0.0
    r = a & b
    return 0.0 if r is None else r.volume


@pytest.fixture(scope="module")
def parts():
    return m.printable_parts()


# --------------------------------------------------------------------------
def test_every_part_fits_the_a1_bed(parts):
    for name, (shape, *_rest) in parts.items():
        bb = shape.bounding_box()
        assert bb.size.X <= BED - 10 and bb.size.Y <= BED - 10, name
        assert bb.size.Z <= BED - 10, name


def test_every_part_is_a_valid_solid(parts):
    for name, (shape, *_rest) in parts.items():
        assert shape.is_valid, name
        assert shape.volume > 0, name


def test_stack_up():
    # hit panel: bosses (plus O-ring) reach the deck exactly at STROKE
    assert DECK_BOT - (BOSS_TOP + PAD) == pytest.approx(STROKE)
    # guide screw: button head (2.2 mm) + washer must stay inside the panel
    head_bottom = WASHER_TOP - WASHER_T - 2.2
    assert head_bottom > PANEL_BOT, "screw head would stick out of the bottom"
    assert GUIDE_ENGAGE <= M4_INSERT_L
    # rivet screws land in the middle of the deck edge / in the column legs
    assert DECK_BOT + 2.5 < RIVET_Z[0] < DECK_TOP - 2.5
    assert HALF - COL_LEG + 3 < RIVET_U < HALF - 3
    # lift: car top below the window sill when down, so the next capsule
    # rolls straight in; at the top the dish is flush with the lid
    assert 2.0 <= WIN_BOT - CAR_TOP_DOWN <= 6.0
    assert CAR_TOP_UP == pytest.approx(S)
    # the hit panel at full stroke stays under the car
    assert CAR_BOT_DOWN > PANEL_TOP + STROKE + 1
    # idler and housing stay under the lid
    assert IDLER_Z + IDLER_FLANGE_R < LID_IN


def test_window_stays_shut_while_the_car_is_away():
    """No gate needed: once the car leaves, its side wall covers the window,
    so the next capsule waits in the hopper. The gap under the car at the
    top can't let a capsule in."""
    car_bot_up = CAR_BOT_DOWN + LIFT_TRAVEL
    assert car_bot_up - WIN_BOT < PAYLOAD_D / 8
    win_top = WIN_BOT + WIN_W + WIN_W / 2  # peaked roof
    # the car is a solid wall over the window from bottom to top of travel
    assert CAR_H > WIN_W + WIN_W / 2 + (car_bot_up - WIN_BOT)
    assert CAR_TOP_UP > win_top


def test_capsule_is_presented_above_the_lid():
    z = m.chamber_ball_z(LIFT_TRAVEL)
    assert z - S > PAYLOAD_D * 0.35  # more than 85% of the capsule is out
    lid = m.place_lid(m.make_lid())
    assert overlap(_ball(0, 0, z), lid) < TOL


STATIC_SKIP = {("car", "belt"), ("belt", "car"), ("ball_chamber", "car"), ("car", "ball_chamber")}


@pytest.mark.parametrize("lift", [0.0, LIFT_TRAVEL])
def test_nothing_collides(lift):
    parts = m.assembly(lift=lift)
    bad = []
    for (n1, s1, *_), (n2, s2, *_) in itertools.combinations(parts, 2):
        if (n1, n2) in STATIC_SKIP:
            continue
        v = overlap(s1, s2)
        if v > TOL:
            bad.append((n1, n2, round(v, 2)))
    assert not bad, bad


def test_car_travel_is_free():
    """Car (with its capsule) at many heights against every fixed part."""
    fixed = [(n, s) for n, s, *_ in m.assembly(with_balls=False)
             if n not in ("car", "belt", "hit_panel")]
    car = m.make_car()
    steps = 9
    for i in range(steps + 1):
        lift = LIFT_TRAVEL * i / steps
        c = m.place_car(lift, car)
        b = _ball(0, 0, m.chamber_ball_z(lift))
        for n, s in fixed:
            assert overlap(c, s) < TOL, (round(lift, 1), "car", n)
            assert overlap(b, s) < TOL, (round(lift, 1), "capsule", n)


@pytest.mark.parametrize("dz", [5, 30, 60, 100])
def test_assembly_order(dz):
    """The car goes in first (it rests in the deck), then the belt housing and
    the tube are lowered straight down over it. Nothing may block that path."""
    asm = {n: s for n, s, *_ in m.assembly(with_balls=False)}
    housing = Pos(0, 0, dz) * asm["housing"]
    for n in ("car", "chassis", "motor", "pulleys"):
        assert overlap(housing, asm[n]) < TOL, ("housing", n)
    tube = Pos(0, 0, dz) * asm["tube"]
    for n in ("car", "chassis", "housing"):
        assert overlap(tube, asm[n]) < TOL, ("tube", n)


def test_belt_clamp_clears_pulley_and_idler():
    pulleys, _ = m.belt_dummy()
    car = m.make_car()
    for lift in (0.0, LIFT_TRAVEL):
        assert overlap(m.place_car(lift, car), pulleys) < TOL, lift


def test_lift_sensors_line_up_with_the_magnet():
    (bx, by, bz), (tx, ty, tz) = m.lift_sensor_points()
    assert bz == pytest.approx(ARM_MIN) and tz == pytest.approx(ARM_MAX)
    assert tz - bz == pytest.approx(LIFT_TRAVEL)
    assert bx - MAGNET_FACE_X < 6.0  # magnet face to sensor face, SS49E range


def test_hopper_goes_down_over_the_housing_and_sensor_seats():
    """The hopper is lowered straight down over the finished lift, so nothing
    on the housing (incl. the lift-sensor seats on its +X wall) may sit in the
    hopper's vertical path. Extrude the housing up and down and check."""
    hb = m.make_housing().bounding_box()
    hopper = m.make_hopper()
    # the sensor seats' outline, swept over the full height
    seats = m.box(HOUSING_HX - 0.01, HOUSING_HX + 2.6, STRAND_Y - 6.0, STRAND_Y + 1.4, 0, S)
    assert overlap(hopper, seats) < TOL
    assert overlap(hopper, m.box(-HOUSING_HX, HOUSING_HX, hb.min.Y, hb.max.Y, 0, S)) < TOL


def test_hit_panel_full_stroke_is_free():
    up = m.assembly(panel_lift=STROKE, with_balls=False)
    panel = [s for n, s, *_ in up if n == "hit_panel"][0]
    bad = [(n, round(overlap(panel, s), 2)) for n, s, *_ in up
           if n != "hit_panel" and overlap(panel, s) > TOL]
    assert not bad, bad


def _ball(x, y, z):
    return Pos(x, y, z) * Sphere(PAYLOAD_D / 2)


def test_ball_rolls_in_through_the_window():
    """Capsule rolls from the hopper floor over the sill into the car dish.
    For each step toward the tube axis find the lowest height where it fits
    (where it would rest): that must only ever go down, and end in the dish."""
    solids = [m.make_tube(), m.make_hopper(), m.place_car(0.0)]
    r = PAYLOAD_D / 2
    z_dish = m.chamber_ball_z(0)

    def fits(y, z):
        b = _ball(0, y, z)
        return all(overlap(b, s) < TOL for s in solids)

    def rest_z(y, hi):
        lo = z_dish - 0.5
        if fits(y, lo):
            return lo
        assert fits(y, hi), y
        for _ in range(10):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if fits(y, mid) else (mid, hi)
        return hi

    y0 = R_OUT + r + 2
    z = m.floor_height(0, y0) + r / cos(radians(FLOOR_SLOPE)) + 1.0
    prev = z
    for i in range(9):
        y = y0 * (1 - i / 8)
        z = rest_z(y, prev + 0.2)
        assert z <= prev + 0.2, f"capsule would have to climb at y={y:.1f}"
        prev = z
    assert prev <= z_dish + 0.2


def test_hopper_holds_enough_capsules():
    hopper = m.make_hopper()
    tube = m.make_tube()
    fill_to = LED_COLLAR_Z - 2
    space = Pos(0, 0, (SLAB_BOT + fill_to) / 2) * Box(INNER, INNER, fill_to - SLAB_BOT)
    free = space - hopper - tube - m.make_housing()
    free_v = free.volume
    ball_v = 4 / 3 * pi * (PAYLOAD_D / 2) ** 3
    capsules = int(free_v * 0.5 / ball_v)  # ~0.5 packing incl. wall effects
    print(f"hopper free volume {free_v / 1000:.0f} cm3 -> ~{capsules} capsules")
    assert capsules >= 15


def test_floor_slope_rolls_everywhere():
    """Steepest-descent check on the analytic floor: everywhere at least the
    design slope, i.e. no flat spots that could strand a ball."""
    for x in range(-60, 61, 15):
        for y in range(-60, 61, 15):
            d = sqrt(x * x + (y - R_OUT) ** 2)
            if d < R_OUT + 1:
                continue
            h1 = m.floor_height(x, y)
            h2 = m.floor_height(x * 0.99, R_OUT + (y - R_OUT) * 0.99)
            assert h1 > h2


def test_car_web_rests_in_the_deck_slot():
    """The sloped web under the car arm (what lets the car print without
    supports) must stay above the deck slot floor with the car down, so the
    car rests in its slot before the belt is fitted."""
    y_wall = -(CAR_R + 0.8)                     # where the deck slot meets the car hole
    z_web = ARM_MIN - CLAMP_H / 2 - (y_wall - CLAMP_WEB_Y) * tan(radians(CLAMP_WEB_ANGLE))
    assert z_web > DECK_BOT + 1.0 + 1.0
    assert CLAMP_WEB_ANGLE >= 35.0              # steeper overhangs sag on PLA


# --------------------------------------------------------------------------
# lift hardware: the bought screws and belt fit the printed parts
# --------------------------------------------------------------------------
def test_housing_screws_reach_the_housing_foot():
    """M3 from under the deck: through the 10 mm deck and into the foot tab."""
    tip = DECK_BOT + HOUSING_SCREW_L
    assert tip - DECK_TOP >= 2.5, "screw too short to bite in the housing foot"
    assert tip - (DECK_TOP + 4.0) <= 2.5, "screw sticks far out of the foot"


def _belt_end(z0, z1, teeth=True):
    """A straight belt piece on the strand: backing only, or the full 1.4 mm."""
    y0 = STRAND_Y + BELT_T / 2 - (BELT_T if teeth else 0.63)
    return m.box(-BELT_W / 2, BELT_W / 2, y0, STRAND_Y + BELT_T / 2, z0, z1)


def test_belt_seat_holds_the_belt_by_its_teeth():
    """Both belt ends sit in the clamp seat: the backing is free (the seat is
    a little wider than the belt), the printed ridges reach into the tooth
    gaps but not through the backing, and each end gets >= 2 ridges."""
    car, za = m.make_car(), ARM_MIN
    zb, zt = za - CLAMP_H / 2, za + CLAMP_H / 2
    assert overlap(car, _belt_end(zb - 3, zt + 3, teeth=False)) < TOL
    assert 0.5 <= BELT_RIDGE_H < 0.75                    # GT2 tooth depth
    assert BELT_RIDGE_H + BELT_SEAT_CLEAR < 0.75 + 0.2   # can't jump a ridge
    for lo, hi in ((zb, za), (za, zt)):                  # ends butt in the middle
        seat = m.box(-BELT_W / 2, BELT_W / 2, STRAND_Y - BELT_T / 2 - BELT_SEAT_CLEAR / 2 + 0.01,
                     STRAND_Y + BELT_T / 2 - 0.63, lo, hi)
        n = (car & seat).volume / (0.5 * BELT_RIDGE_H ** 2 * BELT_W)
        assert n > 1.9, (lo, hi, n)


def test_belt_slides_in_from_the_left():
    """The seat is open on the -X side: sweep a belt end in from the left
    (teeth in line with the ridges, i.e. the belt's own tooth gaps are where
    the ridges are) and it never hits the car."""
    car, za = m.make_car(), ARM_MIN
    gaps = car & m.box(-20, 20, STRAND_Y - BELT_T / 2, STRAND_Y + BELT_T / 2, za - 10, za + 10)
    belt = _belt_end(za - CLAMP_H / 2 - 3, za + CLAMP_H / 2 + 3) - gaps.moved(Pos(0, 0, 0))
    for dx in (-12.0, -8.0, -4.0, 0.0):
        b = Pos(dx, 0, 0) * belt
        # only the ridges may be in the belt's tooth gaps: the belt minus the
        # ridge volume (as seen at its seated position) slides along X freely
        assert overlap(car, b - (Pos(dx, 0, 0) * gaps + gaps)) < TOL, dx


def test_belt_clamp_fits_the_housing_and_the_wall_keeps_the_belt_in():
    """The car turns a little in the tube (arm 6 mm in a 7.2 mm slot), so the
    clamp needs that much clearance to the housing walls. The open side faces
    the housing's left wall, close enough that the belt can't walk out."""
    play = (ARM_W + 1.2 - ARM_W) / 2
    wall_in = HOUSING_HX - 1.6
    assert -CLAMP_JAW_X0 + play + 0.2 <= wall_in
    assert MAGNET_FACE_X + play + 0.2 <= wall_in
    # the arm side has to pass the housing's +-6 mm assembly slot
    assert -CLAMP_X0 <= 6.0 - 0.5 and CLAMP_X1 <= 6.0 - 0.5
    # even pushed against the wall, most of the belt stays under the ridges
    edge = -(wall_in + play)                       # belt's left edge, worst case
    assert (edge + BELT_W) - CLAMP_JAW_X0 >= 0.7 * BELT_W
    assert (edge + BELT_W) - CLAMP_X0 >= 0.5 * BELT_W   # and behind the back wall


def test_lift_magnet_misses_the_belt():
    """The old clamp's magnet pocket cut into the belt slot (0.7 mm)."""
    za = ARM_MIN
    magnet = Pos(MAGNET_FACE_X - MAGNET_H / 2, MAGNET_Y, za) * m.Rot(0, 90, 0) * m.Cylinder(MAGNET_D / 2 - 0.1, MAGNET_H)
    assert overlap(magnet, _belt_end(za - 5, za + 5)) < TOL
    assert MAGNET_FACE_X - MAGNET_H - (BELT_W / 2 + 0.3) >= 0.3   # wall between them


def test_idler_axle_length():
    need = 2 * HOUSING_HX + NYLOC_H
    assert need <= IDLER_SCREW_L <= need + 4


def test_belt_length_leaves_a_little_slack():
    """The idler axle has no tensioning travel (the slot is screw sized), so
    the belt is cut to length: its ends butt in the middle of the clamp."""
    axle_z = IDLER_Z - 0.5                        # centre of the axle hole
    loop = 2 * (axle_z - MOTOR_Z) + pi * PULLEY_PD
    slack = BELT_TEETH * 2.0 - loop
    assert 0.5 <= slack <= 3.0, f"belt slack {slack:.1f} mm"


def test_inlay_is_locked_into_the_wall():
    """PLA inlays don't bond to a PETG wall, so the '?' carries a hidden flange
    that is wider than the visible inlay and buried behind the yellow face."""
    glyph, shadow = m.make_glyph(), m.make_shadow()
    lock = m.make_glyph_lock()
    face = m.fuse(m.glyph_cells()) + m.fuse(m.glyph_cells(SHADOW, -SHADOW))
    # inlay pieces and every wall body are disjoint and fill the blank exactly
    assert overlap(glyph, shadow) < TOL
    for kind in ("plain", "back", "right"):
        body = m.make_side_panel(kind)
        assert overlap(body, glyph) < TOL and overlap(body, shadow) < TOL
    # flange is hidden: nothing of it within GLYPH_DEPTH of the face
    bb = lock.bounding_box()
    assert bb.min.Z >= GLYPH_DEPTH - 0.02
    assert bb.max.Z <= T - RIVET_FLOOR  # stays well inside the 6 mm wall
    # and it overhangs the visible inlay on every side (the mechanical key)
    fb = face.bounding_box()
    for a in "XY":
        assert getattr(bb.min, a) <= getattr(fb.min, a) - GLYPH_LOCK + 0.05
        assert getattr(bb.max, a) >= getattr(fb.max, a) + GLYPH_LOCK - 0.05
    # flange area exceeds the face opening by the overhang ring
    assert lock.volume / GLYPH_LOCK_T > face.volume / GLYPH_DEPTH * 1.15
    # and misses the rivet bores
    for c in m._rivet_bores(m.side_rivets()):
        assert overlap(lock, c) < TOL
