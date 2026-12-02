# Print queue (Bambu A1 + AMS)

Every plate in the order to print it, so the **lift can be bench tested as soon
as the motor and belt arrive** and the yellow shell prints while you wire and
test. Per-part details live in [printing.md](printing.md).

Load the AMS once and leave it: **1** yellow, **2** white, **3** dark
brown/black, **4** grey (internals). Defaults for every plate: PLA, 0.20 mm
layers, 3 walls, 15 % gyroid infill, **no supports**.

## The queue

<!-- plates:start -->
| # | Plate | File | AMS slot | ≈ g | ≈ time | When |
|---:|---|---|---|---:|---:|---|
| 1 | Lift test: car, housing, tube | [`3mf/plates/01_lift.3mf`](../3mf/plates/01_lift.3mf) | 4 Grey | 78 | 6 h 00 | First. Lift bench test |
| 2 | Chassis + sleeves + LED collar | [`3mf/plates/02_chassis.3mf`](../3mf/plates/02_chassis.3mf) | 4 Grey | 156 | 7 h 30 | Second (overnight). Lift bench test |
| 3 | Hopper | [`3mf/plates/03_hopper.3mf`](../3mf/plates/03_hopper.3mf) | 4 Grey | 164 | 8 h 00 | Third (overnight) |
| 4 | Hit panel | [`3mf/plates/04_hit_panel.3mf`](../3mf/plates/04_hit_panel.3mf) | 1 Yellow | 86 | 3 h 30 | Shell |
| 5 | Front wall (multicolour) | [`3mf/panel_front_left.3mf`](../3mf/panel_front_left.3mf) | 1 Yellow + 2 White + 3 Dark brown/black | 97 | 3 h 30 | Shell |
| 6 | Left wall (multicolour) | [`3mf/panel_front_left.3mf`](../3mf/panel_front_left.3mf) | 1 Yellow + 2 White + 3 Dark brown/black | 97 | 3 h 30 | Shell |
| 7 | Back wall (multicolour) | [`3mf/panel_back.3mf`](../3mf/panel_back.3mf) | 1 Yellow + 2 White + 3 Dark brown/black | 97 | 3 h 30 | Shell |
| 8 | Right wall (multicolour) | [`3mf/panel_right.3mf`](../3mf/panel_right.3mf) | 1 Yellow + 2 White + 3 Dark brown/black | 97 | 3 h 30 | Shell |
| 9 | Lid | [`3mf/plates/09_lid.3mf`](../3mf/plates/09_lid.3mf) | 1 Yellow | 84 | 3 h 00 | Shell |
| 10 | Rivet caps x20 | [`3mf/plates/10_rivets.3mf`](../3mf/plates/10_rivets.3mf) | 3 Dark brown/black | 5 | 45 min | Any time |
| 11 | Capsules x6 (optional) | [`3mf/plates/11_capsules.3mf`](../3mf/plates/11_capsules.3mf) | Any colour | 33 | 3 h 00 | Optional |
| | **Total (without capsules)** | | | **960** | **43 h 00** | |

### Plate notes

1. **Lift test: car, housing, tube.** Upright as exported, **no supports** (if Bambu Studio says the car has floating regions you have an old file: re-download this one). **5 mm brim** (tall tube). Slow outer wall for a smooth bore. Tube in grey is fine for the bench test.
2. **Chassis + sleeves + LED collar.** As exported, no supports. Chassis **20 % infill** (heat-set inserts). Sleeves: set 100 % infill on those 4 objects.
3. **Hopper.** As exported, no supports. **10 % infill**, 4 top layers on the funnel.
4. **Hit panel.** Textured PEI, face down as exported. **4 walls** for stiffness.
5. **Front wall (multicolour).** Textured PEI, face down. Import `3mf/panel_front_left.3mf`, answer **Yes** (single object, multiple parts), set body/glyph/shadow to slots 1/2/3.
6. **Left wall (multicolour).** Same file as the front wall, print it a second time.
7. **Back wall (multicolour).** As above with `3mf/panel_back.3mf` (wall-mount holes).
8. **Right wall (multicolour).** As above with `3mf/panel_right.3mf` (USB-C jack hole).
9. **Lid.** Textured PEI, face down as exported. No supports.
10. **Rivet caps x20.** Face down. **0.12 mm layers** look nicer.
11. **Capsules x6 (optional).** Rim down, 0.12 mm layers, 2 walls. Only if you want printed capsules instead of / as well as the bought 32 mm ones.
<!-- plates:end -->

Grams are estimated from the meshes and times from the per-part estimates, so
treat both as ±25 %. Bambu Studio's slice preview has the real numbers.

### Filament per colour

<!-- colours:start -->
| Colour | ≈ g |
|---|---:|
| Yellow (slot 1) | 543 |
| White (slot 2) | 10 |
| Dark brown/black (slot 3) | 8 |
| Grey / internals (slot 4) | 399 |
<!-- colours:end -->

## Suggested schedule

About 43 h of printing, so roughly 3 days if you keep the printer busy and put
the long plates on overnight.

| When | Plates | Why |
|---|---|---|
| Tonight | 1 (lift parts) | Shortest path to a bench test |
| Day 1, morning | 2 (chassis) | Last part the bench test needs |
| Day 1, overnight | 3 (hopper) | 8 h, longest plate |
| Day 2 | 4, 5 (hit panel, front wall), 6 overnight | Shell. Bench test the lift once the motor and belt are here |
| Day 3 | 7, 8 (back, right wall), 9 lid overnight | Shell |
| Any gap | 10 (rivets), 11 (capsules, optional) | Short fillers |

The bench test only needs plates **1 and 2** (see
[assembly.md, step 4](assembly.md#4-lift)). If the car binds in the tube, fix
it in CAD before printing the hopper, which is built around the same tube.

## Opening a plate

**Single-colour plates (1-4, 9-11):** in Bambu Studio, **File → Import →
`3mf/plates/NN_*.3mf`**.

1. If it asks *"Load these files as a single object with multiple parts?"*,
   click **No**. These are separate parts.
2. The parts land already laid out on the plate. If anything looks off, press
   **A** (Arrange).
3. Set the plate's filament slot (table above), slice, print.

Per-object settings (right-click an object → **Add settings**):

* **Plate 1:** tube → brim 5 mm, outer wall speed ~50 mm/s.
* **Plate 2:** chassis → 20 % infill; each sleeve → 100 % infill.
* **Plate 3:** hopper → 10 % infill, 4 top layers.
* **Plate 4:** hit panel → 4 walls.
* **Plates 10, 11:** 0.12 mm layer height for the whole plate.

**Multicolour walls (5-8):** these use the existing 3MFs in `/3mf`. Import, click
**Yes** to *single object with multiple parts*, then set `body` → 1,
`glyph` → 2, `shadow` → 3 (details in
[printing.md](printing.md#multicolour-wall-panels-the-important-bit)). The
colour swaps only happen in the first 1.2 mm, so purge is only a few grams.

## Optional: glowing tube

The tube prints in grey on plate 1 so the bench test isn't waiting on anything.
For the glow, reprint `stl/tube.stl` on its own in translucent PLA/PETG at the
end (~2 h, ~25 g) and swap it in. It slides out from the top.

## Regenerating

The plates are built from `/stl`, so after any CAD change:

```bash
python cad/build.py --no-render   # re-export the STLs
python tools/make_plates.py       # re-pack the plates, refresh the tables above
```

CI runs `python tools/make_plates.py --check`, which fails if a part no longer
fits the 256 mm bed.
