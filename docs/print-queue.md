# Print queue (Bambu A1 + AMS)

Every plate in the order to print it, so the **lift can be bench tested as soon
as the motor and belt arrive** and the yellow shell prints while you wire and
test. Per-part details live in [printing.md](printing.md).

Load the AMS: **1** yellow **PETG**, **2** white, **3** dark brown/black,
**4** grey (internals), then swap **pink** into slot 4 once plates 1 and 2 are
done. Everything except the yellow is PLA. Defaults for every plate: 0.20 mm
layers, 3 walls, 15 % gyroid infill, **no supports**.

> **Filament type comes from the AMS, not the 3MF.** These files are geometry
> only. In Bambu Studio, click the **sync** icon next to *Filament* (or
> *Printer → Sync AMS*) before slicing: slot 1 becomes your PETG preset
> (from the spool's RFID) with its temperatures and speeds. If the printer
> says *"the filament type in the slicer doesn't match the AMS"*, that sync
> and a re-slice is the fix. See [Printing the yellow PETG](#printing-the-yellow-petg).

## The queue

<!-- plates:start -->
| # | Plate | File | AMS slot | ≈ g | ≈ time | When |
|---:|---|---|---|---:|---:|---|
| 1 | Lift test: car, housing, tube | [`3mf/plates/01_lift.3mf`](../3mf/plates/01_lift.3mf) | 4 Grey | 78 | 6 h 00 | First. Lift bench test |
| 2 | Chassis + sleeves + LED collar | [`3mf/plates/02_chassis.3mf`](../3mf/plates/02_chassis.3mf) | 4 Grey | 156 | 7 h 30 | Second (overnight). Lift bench test |
| 3 | Hopper | [`3mf/plates/03_hopper.3mf`](../3mf/plates/03_hopper.3mf) | Pink (in slot 4) | 164 | 8 h 00 | Third (overnight) |
| 4 | Hit panel | [`3mf/plates/04_hit_panel.3mf`](../3mf/plates/04_hit_panel.3mf) | 1 Yellow PETG | 88 | 3 h 30 | Shell |
| 5 | Front wall (multicolour) | [`3mf/panel_front_left.3mf`](../3mf/panel_front_left.3mf) | 1 Yellow PETG + 2 White + 3 Dark brown/black | 102 | 3 h 30 | Shell |
| 6 | Left wall (multicolour) | [`3mf/panel_front_left.3mf`](../3mf/panel_front_left.3mf) | 1 Yellow PETG + 2 White + 3 Dark brown/black | 102 | 3 h 30 | Shell |
| 7 | Back wall (multicolour) | [`3mf/panel_back.3mf`](../3mf/panel_back.3mf) | 1 Yellow PETG + 2 White + 3 Dark brown/black | 102 | 3 h 30 | Shell |
| 8 | Right wall (multicolour) | [`3mf/panel_right.3mf`](../3mf/panel_right.3mf) | 1 Yellow PETG + 2 White + 3 Dark brown/black | 102 | 3 h 30 | Shell |
| 9 | Lid | [`3mf/plates/09_lid.3mf`](../3mf/plates/09_lid.3mf) | 1 Yellow PETG | 86 | 3 h 00 | Shell |
| 10 | Rivet caps x20 | [`3mf/plates/10_rivets.3mf`](../3mf/plates/10_rivets.3mf) | 3 Dark brown/black | 5 | 45 min | Any time |
| 11 | Capsules x6 (optional) | [`3mf/plates/11_capsules.3mf`](../3mf/plates/11_capsules.3mf) | Any colour | 33 | 3 h 00 | Optional |
| | **Total (without capsules)** | | | **985** | **43 h 00** | |

### Plate notes

1. **Lift test: car, housing, tube.** Upright as exported, **no supports** (if Bambu Studio says the car has floating regions you have an old file: re-download this one). **5 mm brim** (tall tube). Slow outer wall for a smooth bore. Tube in grey is fine for the bench test.
2. **Chassis + sleeves + LED collar.** As exported, no supports. Chassis **20 % infill** (heat-set inserts). Sleeves: set 100 % infill on those 4 objects.
3. **Hopper.** Pink. Swap the pink spool into slot 4 once plates 1 and 2 are done. As exported, no supports. **10 % infill**, 4 top layers on the funnel.
4. **Hit panel.** PETG (see *Printing the yellow PETG* below). Textured PEI, face down as exported. **4 walls** for stiffness. Want it pink? Pink PLA works just as well: print it from slot 4 with the hopper.
5. **Front wall (multicolour).** Yellow PETG body, white PETG "?", brown/orange PLA shadow. Textured PEI, face down. Import `3mf/panel_front_left.3mf`, answer **Yes** (single object, multiple parts), set body/glyph/shadow to the yellow PETG / white PETG / brown PLA slots. **Move the prime tower**: the 160 mm panel lands in the middle of the bed, on top of the tower's default spot (slicing then fails with *Conflicts of gcode paths ... WipeTower <-> body*). In Prepare, select all (Cmd+A), drag the panel to the right edge of the bed, then drag the tower to the middle of the left edge. Bambu Studio warns *PLA and PETG filaments detected in the mixture*: expected, click through. Turn **off** *Flush into objects' infill* (PLA strands in PETG infill are weak).
6. **Left wall (multicolour).** Same file and setup as the front wall, print it a second time.
7. **Back wall (multicolour).** As above (same slots, same tower move) with `3mf/panel_back.3mf` (wall-mount holes).
8. **Right wall (multicolour).** As above (same slots, same tower move) with `3mf/panel_right.3mf` (USB-C jack hole).
9. **Lid.** PETG. Textured PEI, face down as exported. No supports.
10. **Rivet caps x20.** Face down. **0.12 mm layers** look nicer.
11. **Capsules x6 (optional).** Rim down, 0.12 mm layers, 2 walls. Only if you want printed capsules instead of / as well as the bought 32 mm ones.
<!-- plates:end -->

Grams are estimated from the meshes and times from the per-part estimates, so
treat both as ±25 %. Bambu Studio's slice preview has the real numbers.

### Filament per colour

<!-- colours:start -->
| Colour | ≈ g |
|---|---:|
| Yellow PETG (slot 1) | 560 |
| White (slot 2) | 18 |
| Dark brown/black (slot 3) | 8 |
| Grey / internals (slot 4) | 235 |
| Pink (slot 4, after the grey plates) | 164 |
<!-- colours:end -->

## Printing the yellow PETG

Use Bambu's own PETG preset (**Bambu PETG HF** or **Bambu PETG Basic**, the
one the AMS sync picks for your spool). Don't copy PLA numbers across. What
that preset gives you, and what to check:

| Setting | Yellow PETG | Why |
|---|---|---|
| Plate | **Textured PEI**, no glue | PETG welds itself to smooth PEI; textured releases when cool |
| Bed | **70 °C** | Bambu PETG range on textured PEI is 60–80 °C |
| Nozzle | ~245 °C (HF) / ~255 °C (Basic) | Leave the preset value |
| Speed | Preset volumetric limit, no overrides | PETG is slower than PLA: budget **+15–20 %** on plate times |
| Cooling | Preset (lower fan than PLA) | Better layer bonding, less warp on the big flat panels |
| Drying | 65 °C for 8 h if it strings or pops | PETG picks up moisture faster than PLA |
| Seam / ironing | No ironing on the face (it is on the bed) | The textured plate gives the face its finish |

**Walls (plates 5–8) mix PETG and PLA.** PLA does not bond to PETG (that is
why Bambu sells them as each other's support interface). So the white "?" now
has a hidden **locking flange**: 3 extra white layers just behind the face,
1 mm wider than the "?" and its shadow all round, buried in the yellow. The
yellow face layers in front of it hold the inlay in mechanically, so it can't
pop out even though it doesn't stick. It adds about 2 g of white per wall
and 3 more colour-change layers. When you slice:

* Expect the warning *"PLA and PETG filaments detected in the mixture"*. It is
  fine for this part: click through.
* Bed temperature: keep the PETG value (70 °C). PLA prints fine at that on
  textured PEI for these few thin layers.
* Move the prime tower clear of the panel (see *Multicolour walls* below).
* Turn **off** *Flush into objects' infill*: purged PLA inside PETG infill makes
  weak layers. Flushing into the prime tower costs a few grams more.

**Tolerances: no changes needed.** Checked every fit that touches a yellow
part: walls/lid around the internals (0.2 mm per side), hit panel to walls
(0.4 mm per side), hit panel on its guide sleeves (0.35 mm radial), the lid's
tube opening (0.5 mm), the lid and hit panel magnet pockets (6.2 mm for 6 mm
magnets) and the rivet-cap bores (6.4 mm for 6.2 mm pegs). PETG prints
slightly fatter than PLA and is a bit grippier, so: if a magnet won't press in,
run a 6.5 mm drill through the pocket by hand; if a rivet cap is tight, sand
the peg (they're PLA). Turn on Bambu's elephant-foot compensation (default
0.15 mm is fine) for the face-down panels so the edges meet cleanly.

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

PETG plates (4, 5–9) run roughly 15–20 % longer than the times above.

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
3. Sync the AMS (see the note at the top), set the plate's filament slot
   (table above), slice, print.

Per-object settings (right-click an object → **Add settings**):

* **Plate 1:** tube → brim 5 mm, outer wall speed ~50 mm/s.
* **Plate 2:** chassis → 20 % infill; each sleeve → 100 % infill.
* **Plate 3:** hopper → 10 % infill, 4 top layers.
* **Plate 4:** hit panel → 4 walls.
* **Plates 10, 11:** 0.12 mm layer height for the whole plate.

**Multicolour walls (5-8):** these use the existing 3MFs in `/3mf`. Import, click
**Yes** to *single object with multiple parts*, then set `body` → yellow PETG,
`glyph` → white PETG, `shadow` → brown/orange PLA (details in
[printing.md](printing.md#multicolour-wall-panels-the-important-bit)). Then
**move the prime tower** before slicing: Cmd+A, drag the panel to the right
edge of the bed, drag the tower to the middle of the left edge. Bambu Studio
centres imported parts, so the 160 mm panel always lands on the tower's
default spot and slicing fails with *Conflicts of gcode paths at layer 1
(WipeTower <-> body)*. Rotating isn't needed. The colour swaps only happen in
the first 1.2 mm, so purge is only a few grams.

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
