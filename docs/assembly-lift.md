# Lift assembly (bench test)

Printed parts from plates 1 and 2 (car, tube, belt housing, chassis) plus the
lift hardware. About 30 minutes. In every picture the part being added is
**orange** and the red arrow shows how it goes in.

![Lift assembly](../images/assembly/lift/lift_assembly.gif)

**Front** = the side with the belt housing (-Y in the CAD). **Left / right**
are as seen from the front.

## What you need

| Qty | Part |
|---:|---|
| 1 | N20 gear motor + GT2 20T pulley (3 mm bore) |
| 1 | GT2 20T toothless idler (3 mm bore) |
| 1 | GT2 6 mm belt, cut to **123 teeth (246 mm)** |
| 2 | **M3×14** (12-16 also work): housing to deck, from underneath |
| 1 | M3×25 + M3 nyloc nut: idler axle |
| 1 | 6×3 mm magnet |
| 2 | SS49E Hall sensors |
| 2 | small zip ties |

Tools: 1.5 / 2 / 2.5 mm hex keys, 5.5 mm wrench or pliers, CA glue, flush cutters.

> **Why these screws?** The earlier BOM said M3×8 for the housing. An M3×8
> doesn't get through the 10 mm deck. `pytest cad` now checks this.
>
> **No belt screw any more.** The first car pinched the belt with an M3 screw
> that only gripped each end by about 1.5 mm, and its magnet pocket cut into
> the belt slot. The car now has a toothed clamp: the belt ends slide in from
> the left and printed ridges sit in the belt's teeth.

## 1. Chassis up on blocks

![](../images/assembly/lift/01_prop_chassis.png)

The car sticks 14 mm out under the deck when it is down, and you need to reach
under the deck for the housing screws. Two books or blocks ≥ 20 mm tall under
the edges, the area under the tube free.

## 2. Pulley onto the motor (on the table)

![](../images/assembly/lift/02_pulley.png)

Hub (set-screw end) toward the motor, set screw on the **flat** of the D-shaft,
snug only.

## 3. Motor into the cradle

![](../images/assembly/lift/03_motor.png)

Shaft toward the tube, pulley in the pocket in the deck. Slide the pulley along
the shaft until its teeth line up with the slot in front of the tube socket
(that's where the belt runs), then tighten the set screw. Two zip ties through
the slots, over the motor.

**Don't turn the pulley by hand** from now on: the gearbox barely turns
backwards and you can strip it.

## 4. Magnet into the belt clamp (on the table)

![](../images/assembly/lift/04_magnet.png)

Drop of CA in the round pocket on the **right** face of the clamp at the end of
the car's arm, press the magnet in flush. Either way up.

## 5. Lift sensors into the housing (on the table)

![](../images/assembly/lift/05_sensors.png)

The two pockets on the **right** wall of the housing take one SS49E each, slid
in from above: **legs up**, flat printed face against the housing. Lower =
**bottom** sensor (A1), upper = **top** sensor (A2). A dab of glue, and label
the leads now. Wiring: [wiring.md](wiring.md).

## 6. Car into the chassis

![](../images/assembly/lift/06_car.png)

Straight down into the round hole in the deck, arm to the front (over the
pulley), until the sloped web under the arm sits in the deck slot.

## 7. Tube over the car

![](../images/assembly/lift/07_tube.png)

Slot to the front (the arm runs in it), window to the back, small rib to the
right. Down over the car into the socket.

## 8. Belt into the clamp (no screw)

![](../images/assembly/lift/08_belt.png)

![](../images/assembly/lift/08_clamp.png)

The clamp on the end of the car's arm is a slot that is open on the **left**
side, with small ridges on its front wall. The ridges sit in the gaps between
the belt's teeth, so the belt is held by its teeth and can't slip.

1. Cut the belt to **123 teeth**. The idler has no tension adjustment, so the
   length sets the tension (about 2 mm of slack, which is fine).
2. Lift the car about 3 cm by its arm (it slides freely in the tube).
3. **First end:** teeth to the **front** (toward the pulley), slide it into the
   clamp **sideways from the left**, in the **lower half**, with the rest of
   the belt hanging down. Push until the belt's edge touches the closed right
   side of the slot, and line the end up with the middle of the clamp.
4. Feed the free end down past the pulley on the car side, under the pulley,
   and up the front.
5. Bring it round in a loop over the top and down. **Second end:** teeth to the
   front, slide it into the **upper half** from the left until it meets the
   first end.
6. Lower the car back down. The top of the loop stays floppy until the idler
   goes in (step 10).

If a ridge doesn't want to go into a tooth gap, slide the end up or down by
half a tooth; it drops in. Once the housing is on, its left wall stops the
ends from walking out sideways.

## 9. Housing and its two screws

![](../images/assembly/lift/09_housing.png)

Lower the housing straight down, foot tab to the front, with the belt loop
coming out of the opening at the top and the arm inside. The notch at the
bottom of the right wall goes over the pulley hub. From under the deck, two
**M3×14** up through the deck into the foot tab.

## 10. Idler at the top

![](../images/assembly/lift/10_idler.png)

Push the idler into the top of the belt loop through the opening, line up its
bore with the holes, push the **M3×25** through from the **left**, nyloc on the
right. Snug: the idler must still spin.

## Done

| Car down (loading) | Car up 75 mm |
|---|---|
| ![](../images/assembly/lift/11_done_down.png) | ![](../images/assembly/lift/12_done_up.png) |

## Bench test

Wire the motor driver and the two lift sensors as in [wiring.md](wiring.md),
then power up. The car drives down to the bottom sensor (homing). Send `f` in
the Serial Monitor: the car rises, waits 8 s, and comes back down.

- Red blinking right after power-up: motor runs the wrong way. Swap the motor
  wires or set `MOTOR_REVERSE 1`.
- Belt slips in the clamp, or the car jerks at the turnarounds (too much
  slack): note what you see. A housing with a real tension slot and a small
  printed belt joiner are the planned fix.

Regenerate the pictures with `python cad/lift_assembly.py` (≈2 min).
