"""Build plate files and the print-queue table for a Bambu A1 (256 x 256 mm bed).

    python tools/make_plates.py           # write 3mf/plates/*.3mf + update docs/print-queue.md
    python tools/make_plates.py --check   # only verify every plate fits (used by CI)

Reads the STLs in /stl (run `python cad/build.py` first if you changed the CAD),
drops each part flat on the bed in its exported orientation, packs each plate
and writes one plain 3MF per single-colour plate. Bambu Studio opens these with
the parts already laid out; you only pick the filament. The multicolour wall
panels keep their own 3MFs in /3mf (body / glyph / shadow parts).

The 3MFs carry geometry only. The filament (yellow PETG, the rest PLA) comes
from the AMS: click "Sync" next to Filament in Bambu Studio and it picks up the
right preset per slot. See docs/print-queue.md.

Grams are an estimate from the mesh (3 walls / ~1 mm shell + the part's infill,
PLA 1.24 g/cm3, PETG 1.27 g/cm3). Times are the per-part estimates from docs/printing.md.
Bambu Studio's slice preview gives the real numbers.
"""
from __future__ import annotations

import argparse
import re
import struct
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STL = ROOT / "stl"
OUT = ROOT / "3mf" / "plates"
DOC = ROOT / "docs" / "print-queue.md"

BED = 256.0          # A1 bed, mm
MARGIN = 8.0         # keep-out from the bed edge (brim + purge line)
GAP = 10.0           # space between parts (brim on the tube is 5 mm)
PLA = 1.24           # g/cm3
PETG = 1.27          # g/cm3 (the yellow, slot 1)
SHELL = 0.11         # cm, ~3 walls / 4-5 top+bottom layers averaged
FIXED_DATE = (2026, 1, 1, 0, 0, 0)  # deterministic zips

SLOTS = {1: "1 Yellow PETG", 2: "2 White", 3: "3 Dark brown/black",
         4: "4 Grey", 5: "Pink (in slot 4)", 0: "Any colour"}
COLOURS = {"1": "Yellow PETG (slot 1)", "2": "White (slot 2)",
           "3": "Dark brown/black (slot 3)", "4": "Grey / internals (slot 4)",
           "5": "Pink (slot 4, after the grey plates)"}


@dataclass
class Part:
    name: str           # STL basename
    qty: int = 1
    infill: float = 0.15
    hours: float = 0.0  # per piece, from docs/printing.md


@dataclass
class Plate:
    key: str
    title: str
    slot: str
    parts: list[Part]
    notes: str
    when: str
    ready_3mf: str | None = None       # existing multicolour 3MF, not generated
    extra_g: float = 0.0               # purge / prime tower estimate
    layout: list = field(default_factory=list)


# Print order: lift bench-test parts first, then the rest of the internals,
# then the yellow shell. The lift test needs plates 1 + 2 only.
PLATES = [
    Plate("01_lift", "Lift test: car, housing, tube", "4",
          [Part("car", hours=2), Part("housing", hours=2), Part("tube", hours=2)],
          "Upright as exported, **no supports** (if Bambu Studio says the car has "
          "floating regions you have an old file: re-download this one). **5 mm brim** (tall tube). Slow outer "
          "wall for a smooth bore. Tube in grey is fine for the bench test.",
          "First. Lift bench test"),
    Plate("02_chassis", "Chassis + sleeves + LED collar", "4",
          [Part("chassis", infill=0.20, hours=6.5), Part("led_collar", hours=0.7),
           Part("sleeve", qty=4, infill=1.0, hours=0.1)],
          "As exported, no supports. Chassis **20 % infill** (heat-set inserts). "
          "Sleeves: set 100 % infill on those 4 objects.",
          "Second (overnight). Lift bench test"),
    Plate("03_hopper", "Hopper", "5",
          [Part("hopper", infill=0.10, hours=8)],
          "Pink. Swap the pink spool into slot 4 once plates 1 and 2 are done. "
          "As exported, no supports. **10 % infill**, 4 top layers on the funnel.",
          "Third (overnight)"),
    Plate("04_hit_panel", "Hit panel", "1",
          [Part("hit_panel", hours=3.5)],
          "PETG (see *Printing the yellow PETG* below). Textured PEI, face down as "
          "exported. **4 walls** for stiffness. Want it pink? Pink PLA works just as "
          "well: print it from slot 4 with the hopper.",
          "Shell"),
    Plate("05_panel_front", "Front wall (multicolour)", "1 + 2 + 3",
          [Part("panel_front_left", hours=3.5), Part("panel_glyph", infill=1.0), Part("panel_shadow", infill=1.0)],
          "Yellow PETG body, white PETG \"?\", brown/orange PLA shadow. Textured PEI, "
          "face down. Import `3mf/panel_front_left.3mf`, answer **Yes** (single object, "
          "multiple parts), set body/glyph/shadow to the yellow PETG / white PETG / "
          "brown PLA slots. **Move the prime tower**: the 160 mm panel lands in the "
          "middle of the bed, on top of the tower's default spot (slicing then fails "
          "with *Conflicts of gcode paths ... WipeTower <-> body*). In Prepare, select "
          "all (Cmd+A), drag the panel to the right edge of the bed, then drag the tower "
          "to the middle of the left edge. Bambu Studio warns *PLA and PETG filaments "
          "detected in the mixture*: expected, click through. Turn **off** *Flush into "
          "objects' infill* (PLA strands in PETG infill are weak).",
          "Shell", ready_3mf="3mf/panel_front_left.3mf", extra_g=5),
    Plate("06_panel_left", "Left wall (multicolour)", "1 + 2 + 3",
          [Part("panel_front_left", hours=3.5), Part("panel_glyph", infill=1.0), Part("panel_shadow", infill=1.0)],
          "Same file and setup as the front wall, print it a second time.",
          "Shell", ready_3mf="3mf/panel_front_left.3mf", extra_g=5),
    Plate("07_panel_back", "Back wall (multicolour)", "1 + 2 + 3",
          [Part("panel_back", hours=3.5), Part("panel_glyph", infill=1.0), Part("panel_shadow", infill=1.0)],
          "As above (same slots, same tower move) with `3mf/panel_back.3mf` (wall-mount holes).",
          "Shell", ready_3mf="3mf/panel_back.3mf", extra_g=5),
    Plate("08_panel_right", "Right wall (multicolour)", "1 + 2 + 3",
          [Part("panel_right", hours=3.5), Part("panel_glyph", infill=1.0), Part("panel_shadow", infill=1.0)],
          "As above (same slots, same tower move) with `3mf/panel_right.3mf` (USB-C jack hole).",
          "Shell", ready_3mf="3mf/panel_right.3mf", extra_g=5),
    Plate("09_lid", "Lid", "1",
          [Part("lid", hours=3)],
          "PETG. Textured PEI, face down as exported. No supports.",
          "Shell"),
    Plate("10_rivets", "Rivet caps x20", "3",
          [Part("rivet_cap", qty=20, infill=0.15, hours=0.04)],
          "Face down. **0.12 mm layers** look nicer.",
          "Any time"),
    Plate("11_capsules", "Capsules x6 (optional)", "0",
          [Part("capsule_bottom", qty=6, hours=0.25), Part("capsule_top", qty=6, hours=0.25)],
          "Rim down, 0.12 mm layers, 2 walls. Only if you want printed capsules "
          "instead of / as well as the bought 32 mm ones.",
          "Optional"),
]


# ---------------------------------------------------------------- STL / mesh
def read_stl(path: Path) -> np.ndarray:
    """Return triangles as (n, 3, 3) float array. Binary or ASCII STL."""
    data = path.read_bytes()
    if len(data) >= 84:
        n = struct.unpack_from("<I", data, 80)[0]
        if 84 + 50 * n == len(data):
            rec = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
            return np.frombuffer(data, rec, n, 84)["v"].astype(float)
    nums = re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data)
    return np.array(nums, dtype=float).reshape(-1, 3, 3)


def volume_area(tri: np.ndarray) -> tuple[float, float]:
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    vol = abs(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6.0
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1).sum() / 2.0
    return vol / 1000.0, area / 100.0  # cm3, cm2


def grams(tri: np.ndarray, infill: float, density: float = PLA) -> float:
    vol, area = volume_area(tri)
    shell = min(vol, area * SHELL)
    return (shell + (vol - shell) * infill) * density


# ---------------------------------------------------------------- layout
def pack(sizes: list[tuple[float, float]]) -> list[tuple[float, float]] | None:
    """Shelf-pack rectangles (w, d) on the bed, largest first, then centre the
    whole layout. Returns the min-corner of each rectangle or None if it won't fit."""
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i][1])
    usable = BED - 2 * MARGIN
    pos: dict[int, tuple[float, float]] = {}
    x = y = shelf_d = 0.0
    for i in order:
        w, d = sizes[i]
        if x > 0 and x + w > usable:
            x, y, shelf_d = 0.0, y + shelf_d + GAP, 0.0
        if x + w > usable or y + d > usable:
            return None
        pos[i] = (x, y)
        x += w + GAP
        shelf_d = max(shelf_d, d)
    xs = [pos[i][0] + sizes[i][0] for i in pos]
    ys = [pos[i][1] + sizes[i][1] for i in pos]
    ox = (BED - max(xs)) / 2
    oy = (BED - max(ys)) / 2
    return [(pos[i][0] + ox, pos[i][1] + oy) for i in range(len(sizes))]


def layout(plate: Plate, meshes: dict[str, np.ndarray]):
    items = []  # (label, tri on bed)
    for p in plate.parts:
        for k in range(p.qty):
            label = p.name if p.qty == 1 else f"{p.name}_{k + 1}"
            items.append((label, p.name))
    sizes = []
    for _, name in items:
        t = meshes[name]
        lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
        sizes.append((hi[0] - lo[0], hi[1] - lo[1]))
    spots = pack(sizes)
    if spots is None:
        raise SystemExit(f"plate {plate.key}: parts do not fit on a {BED:.0f} mm bed")
    out = []
    for (label, name), (x, y) in zip(items, spots):
        t = meshes[name]
        lo = t.reshape(-1, 3).min(0)
        out.append((label, t - lo + np.array([x, y, 0.0])))
    return out


def check_layout(placed) -> None:
    boxes = []
    for label, t in placed:
        lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
        assert lo[2] == 0.0, label
        assert lo[0] >= MARGIN - 1e-6 and lo[1] >= MARGIN - 1e-6, f"{label} off bed"
        assert hi[0] <= BED - MARGIN + 1e-6 and hi[1] <= BED - MARGIN + 1e-6, f"{label} off bed"
        for other, (olo, ohi) in boxes:
            sep = (lo[0] >= ohi[0] or hi[0] <= olo[0] or lo[1] >= ohi[1] or hi[1] <= olo[1])
            assert sep, f"{label} overlaps {other}"
        boxes.append((label, (lo, hi)))


# ---------------------------------------------------------------- 3MF
CT = ('<?xml version="1.0" encoding="UTF-8"?>\n'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
      '</Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')


def mesh_xml(t: np.ndarray) -> str:
    v, idx = np.unique(np.round(t.reshape(-1, 3), 4), axis=0, return_inverse=True)
    f = idx.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    vs = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in v)
    ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in f)
    return f"<mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh>"


def write_3mf(path: Path, placed, title: str) -> None:
    objs, items = [], []
    for i, (label, t) in enumerate(placed, start=1):
        objs.append(f'<object id="{i}" name="{label}" type="model">{mesh_xml(t)}</object>')
        items.append(f'<item objectid="{i}"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<metadata name="Title">{title}</metadata>'
             f'<metadata name="Application">mystery-block tools/make_plates.py</metadata>'
             f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in (("[Content_Types].xml", CT), ("_rels/.rels", RELS),
                           ("3D/3dmodel.model", model)):
            z.writestr(zipfile.ZipInfo(name, FIXED_DATE), text, zipfile.ZIP_DEFLATED)


# ---------------------------------------------------------------- table
def fmt_h(h: float) -> str:
    hh, mm = int(h), int(round((h - int(h)) * 60 / 15) * 15)
    if mm == 60:
        hh, mm = hh + 1, 0
    return f"{hh} h {mm:02d}" if hh else f"{mm} min"


def table(rows) -> str:
    out = ["| # | Plate | File | AMS slot | ≈ g | ≈ time | When |",
           "|---:|---|---|---|---:|---:|---|"]
    tot_g = tot_h = 0.0
    for n, (pl, g, h) in enumerate(rows, start=1):
        f = pl.ready_3mf or f"3mf/plates/{pl.key}.3mf"
        slot = " + ".join(SLOTS[int(s)] for s in pl.slot.split("+"))
        out.append(f"| {n} | {pl.title} | [`{f}`](../{f}) | {slot} | {g:.0f} | "
                   f"{fmt_h(h)} | {pl.when} |")
        if pl.key != "11_capsules":
            tot_g += g
            tot_h += h
    out.append(f"| | **Total (without capsules)** | | | **{tot_g:.0f}** | "
               f"**{fmt_h(tot_h)}** | |")
    out += ["", "### Plate notes", ""]
    for n, (pl, _, _) in enumerate(rows, start=1):
        out.append(f"{n}. **{pl.title}.** {pl.notes}")
    return "\n".join(out)


def per_colour(rows, meshes) -> str:
    acc = {v: 0.0 for v in COLOURS.values()}
    for pl, g, _ in rows:
        if pl.key == "11_capsules":
            continue
        if pl.ready_3mf:
            # g was computed at PETG density for the whole panel; close enough
            gl, sh = grams(meshes["panel_glyph"], 1.0), grams(meshes["panel_shadow"], 1.0)
            acc[COLOURS["2"]] += gl
            acc[COLOURS["3"]] += sh
            acc[COLOURS["1"]] += g - gl - sh
        else:
            acc[COLOURS[pl.slot]] += g
    lines = ["| Colour | ≈ g |", "|---|---:|"]
    lines += [f"| {k} | {v:.0f} |" for k, v in acc.items()]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="verify only, write nothing")
    args = ap.parse_args()

    names = {p.name for pl in PLATES for p in pl.parts}
    meshes = {n: read_stl(STL / f"{n}.stl") for n in sorted(names)}

    rows = []
    for pl in PLATES:
        dens = PETG if pl.slot.startswith("1") else PLA
        g = pl.extra_g + sum(p.qty * grams(meshes[p.name], p.infill, dens) for p in pl.parts)
        h = sum(p.qty * p.hours for p in pl.parts)
        rows.append((pl, g, h))
        if pl.ready_3mf:
            assert (ROOT / pl.ready_3mf).exists(), pl.ready_3mf
            continue
        placed = layout(pl, meshes)
        check_layout(placed)
        if not args.check:
            write_3mf(OUT / f"{pl.key}.3mf", placed, pl.title)
            print(f"  3mf/plates/{pl.key}.3mf  ({len(placed)} objects)")
    if args.check:
        print(f"all {len(PLATES)} plates fit a {BED:.0f} mm bed")
        return

    text = DOC.read_text()
    for tag, body in (("plates", table(rows)), ("colours", per_colour(rows, meshes))):
        text, n = re.subn(rf"(<!-- {tag}:start -->).*?(<!-- {tag}:end -->)",
                          lambda m: f"{m.group(1)}\n{body}\n{m.group(2)}", text, flags=re.S)
        if n != 1:
            sys.exit(f"{DOC} is missing the <!-- {tag}:start/end --> markers")
    DOC.write_text(text)
    print(f"  {DOC.relative_to(ROOT)} updated")


if __name__ == "__main__":
    main()
