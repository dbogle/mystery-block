# Assembly manual

Step by step, one or a few parts per step, with the hardware each step needs.
Printable version: [assembly-manual.pdf](assembly-manual.pdf) (the hardware boxes
are actual size when printed at 100 % on US Letter).

In every picture the part being added is **orange** and the red arrow shows how it
goes in. **Front** = the side with the belt housing; left / right as seen from the front.

Regenerate with `python tools/perfboard_diagram.py` (perfboard pictures) and then
`python cad/manual.py` (about 4 minutes).

## Prep: inserts and magnets

### 1. Heat-set inserts in the chassis edges

![](../images/assembly/manual/01_inserts_chassis.png)

**You need:** 8× M3 heat-set insert

Soldering iron at about 220 °C (PLA). Set an M3 insert in each of the 8 holes in the side edges of the deck, 2 per side. Push gently and straight until it is flush, then hold something flat on it for a few seconds while it cools.

> ⚠️ The walls screw into these, so keep them straight and flush.

### 2. M4 inserts under the deck

![](../images/assembly/manual/02_inserts_m4.png)

**You need:** 4× M4 heat-set insert

Turn the chassis over. Set the 4 M4 inserts in the holes near the corners of the deck's underside. These take the hit-panel guide screws.

### 3. Heat-set inserts in the hopper

![](../images/assembly/manual/03_inserts_hopper.png)

**You need:** 8× M3 heat-set insert

Same again on the hopper: one M3 insert in each of the 8 holes on the outside faces of the four corner columns, 2 per side.

### 4. Magnets in the hopper columns

![](../images/assembly/manual/04_magnets_hopper.png)

**You need:** 4× 6×3 mm magnet, 1× CA glue

Stack all 8 lid magnets into one column so they agree. Take them off the SAME end of the stack, one at a time, and press one into the pocket on top of each corner column with a drop of CA glue. Put a marker dot on the face that shows.

### 5. Magnets in the lid

![](../images/assembly/manual/05_magnets_lid.png)

**You need:** 4× 6×3 mm magnet, 1× CA glue

Lid upside down. Before gluing each lid magnet, hold it over a column magnet: it must PULL toward it. Then press it into a pocket in the lid's underside with a drop of CA.

> ⚠️ A magnet glued the wrong way round pushes the lid off. Test each one first.

### 6. Rivet caps on the lid

![](../images/assembly/manual/06_caps_lid.png)

**You need:** 4× rivet cap (printed), 1× CA glue

Lid right way up. Press a rivet cap into each of the 4 shallow holes on top, with a small drop of CA.

### 7. Magnet in the hit panel

![](../images/assembly/manual/07_magnet_hit.png)

**You need:** 1× 6×3 mm magnet, 1× CA glue

One magnet into the pocket on top of the small round post on the hit panel (the side with the four bosses). Drop of CA. Either way up.

## Chassis: sensor and speaker

### 8. Hit sensor under the deck

![](../images/assembly/manual/08_hit_sensor.png)

**You need:** 1× SS49E Hall sensor, 1× hot glue

Chassis upside down. Lay an SS49E flat in the small pocket next to the hole, branded face toward you (it faces the hit panel), and bend its legs so they go through the hole to the top. A dab of hot glue. Label its leads HIT.

### 9. Speaker in its seat

![](../images/assembly/manual/09_speaker.png)

**You need:** 1× 40 mm speaker, 1× hot glue

Chassis right way up. Drop the speaker into the round seat at the front-left of the deck, cone facing DOWN (it plays through the grille and the hit panel). Hot glue around the rim.

## Lift

### 10. Chassis up on blocks

![](../images/assembly/manual/10_blocks.png)

**You need:** 2× blocks or books, 30-40 mm tall

Stand the chassis on two blocks or books 30-40 mm tall, set in from the edges as shown. The car pokes out under the deck, the housing screws go in from below, and later the walls slide down past the blocks. Keep it on these blocks until the hit-panel steps.

### 11. Pulley onto the motor shaft

![](../images/assembly/manual/11_pulley.png)

**You need:** 1× N20 gear motor, 1× GT2 20T pulley, 3 mm bore, 1× 1.5 mm hex key

On the table. Hub (the end with the set screws) toward the motor. Turn it so a set screw sits on the FLAT of the D-shaft and snug it lightly with the small hex key. You line it up in the next step.

### 12. Motor into its cradle

![](../images/assembly/manual/12_motor.png)

**You need:** 2× small zip tie

Lay the motor in the U-channel, shaft toward the tube, pulley in the pocket in the deck. Slide the pulley along the shaft until its teeth line up with the slot in front of the round tube socket, then tighten its set screw. Strap the motor down with two zip ties through the slots.

> ⚠️ From now on don't turn the pulley by hand: the gearbox barely turns backwards.

### 13. Magnet in the car's belt clamp

![](../images/assembly/manual/13_car_magnet.png)

**You need:** 1× 6×3 mm magnet, 1× CA glue

On the table. A drop of CA in the round pocket on the RIGHT face of the belt clamp (the end of the car's arm). Press the magnet in flush. Either way up.

### 14. Lift sensors into the belt housing

![](../images/assembly/manual/14_lift_sensors.png)

**You need:** 2× SS49E Hall sensor, 1× glue

On the table. The two pockets on the RIGHT wall of the housing take one SS49E each, slid in from above: legs UP, flat printed face against the housing. Lower = BOTTOM sensor, upper = TOP sensor. A dab of glue each, and label the leads now.

### 15. Car into the chassis

![](../images/assembly/manual/15_car.png)

Straight down into the round hole in the deck, arm to the FRONT (over the pulley). It stops when the sloped web under the arm rests in the slot in the deck.

### 16. Tube over the car

![](../images/assembly/manual/16_tube.png)

Slot to the FRONT (the arm runs in it), window to the BACK, small rib to the RIGHT. Slide it down over the car into the round socket.

### 17. Belt and pinch screw

![](../images/assembly/manual/17_belt.png)

**You need:** 1× M3×8 button head, 1× GT2 belt, 123 teeth (246 mm)

Cut the belt to 123 teeth (246 mm). Teeth toward the pulley, feed one end under the pulley and up into the clamp slot from BELOW, until you see it in the screw hole. The other end goes into the slot from ABOVE until it touches the first. Screw the M3×8 in from the LEFT until it pinches both ends (it cuts its own thread).

> ⚠️ Do this before the housing: the screw is out of reach once it is on. Longer than M3×8 hits the magnet.

### 18. Belt housing and its 2 screws

![](../images/assembly/manual/18_housing.png)

**You need:** 2× M3×14 button head

Lower the housing straight down, foot tab to the FRONT, belt loop out of the opening at the top and the arm inside. The notch in the right wall goes over the pulley hub. From under the deck, two M3×14 up into the foot tab.

> ⚠️ M3×14 (12-16 work). M3×8 is too short to get through the 10 mm deck.

### 19. Idler at the top

![](../images/assembly/manual/19_idler.png)

**You need:** 1× M3×25 socket head, 1× M3 nyloc nut, 1× GT2 20T toothless idler

Slip the idler into the top of the belt loop through the opening. Push the M3×25 in from the LEFT through the housing and the idler. Nyloc on the right, snug: the idler must still spin.

## Electronics: the perfboard

### 20. Place the Nano and DFPlayer

![](../images/assembly/manual/perfboard_1.png)

**You need:** 1× 5×7 cm perfboard, 1× Nano R4 (with header pins), 1× DFPlayer Mini

Perfboard holes are NOT connected to each other: every connection is a wire you add underneath. Set the Nano along one long edge, USB-C port hanging just over the edge. Leave a gap and put the DFPlayer below it, SD card slot facing OUT so the card can come out.

> ⚠️ Every pin of both rows must go through a hole, not onto the solid pad strip along the board edge. The Nano's right-hand row carries D5, D6, D9, D10, D11.

### 21. Solder the Nano's pins

![](../images/assembly/manual/perfboard_1.png)

**You need:** 1× solder + soldering iron

Iron at about 330 °C for leaded solder, 350-370 °C for lead-free. Solder ONE corner pin, check the Nano sits flat and square, then do the rest: heat pin and pad together for a second, feed solder into the joint (not onto the iron), stop at a small shiny cone. Solder every pin.

> ⚠️ No Nano header pins? Solder a header strip onto the Nano first. Female header sockets (optional) let you unplug the modules later.

### 22. Solder the DFPlayer's pins

![](../images/assembly/manual/perfboard_1.png)

**You need:** 1× solder

Same again for the DFPlayer: one corner pin first, check it sits flat, then all 16 pins.

### 23. Trim the pins and turn the board over

![](../images/assembly/manual/perfboard_2.png)

**You need:** 1× flush cutters

Cut every pin just above its solder cone (about 1 mm) with flush cutters, holding a finger over it so the bit doesn't fly. Then flip the board over left-to-right. All the wiring from here on is on this side.

> ⚠️ DFPlayer pins: 1 VCC, 2 RX, 3 TX, 6 + 8 speaker, 7 + 10 GND. Pin 1 and pin 16 are at the same end. The two GND pins beep (continuity) to the SD card's metal case.

### 24. Two bare wires: the power rails

![](../images/assembly/manual/perfboard_3.png)

**You need:** 2× bare wire, ~4 cm

A rail is a long bare wire many things connect to. Straighten two bare wires (cut resistor legs or stripped solid wire). Lay one along column D (+5 V) and one along column B (GND), rows 2-14, and solder each to a pad every 3 holes. Mark + and - on the top side.

### 25. Power wires to the rails

![](../images/assembly/manual/perfboard_4.png)

**You need:** 4× insulated hookup wire

INSULATED wire, stripped 3 mm at each end. Nano 5V and DFPlayer VCC to the +5 V rail; Nano GND and DFPlayer GND to the GND rail. Solder each end onto the pin stub or straight onto the rail wire.

> ⚠️ Insulated wires may cross a rail; bare wire never may. Check now: multimeter on continuity, +5 V rail to GND rail must NOT beep.

### 26. The two data wires

![](../images/assembly/manual/perfboard_5.png)

**You need:** 1× 1 kΩ resistor, 2× insulated hookup wire

Nano D10 straight to DFPlayer TX (pin 3). Nano D11 to one leg of the 1 kΩ resistor; its other leg to DFPlayer RX (pin 2). The resistor goes in from the top through two free holes, legs soldered underneath.

> ⚠️ The 1 kΩ resistor stops a buzz from the speaker.

### 27. USB-C jack through the right wall

![](../images/assembly/manual/27_usb_jack.png)

**You need:** 1× USB-C panel jack + nut, 1× right wall (round hole)

Do this BEFORE soldering the jack's leads: the jack only fits through the hole on its own. The right wall is the one with the round 12 mm hole. Push the leads through from the OUTSIDE, then the jack, nut on the inside, finger tight plus a quarter turn. The wall now stays tethered to the board.

> ⚠️ Leave the leads long (about 25 cm) so the wall can sit beside the block while you work.

### 28. USB-C power, big capacitor, LED plug

![](../images/assembly/manual/perfboard_6.png)

**You need:** 1× 1000 µF capacitor, 1× 330 Ω resistor, 3× male header pins (LED plug)

USB-C jack leads (jack already through the wall): red to +5 V, black to GND. 1000 µF capacitor: long leg to +5 V, striped leg to GND. LED plug: 3 header pins: one to +5 V, one to GND, one through the 330 Ω resistor to Nano D6.

> ⚠️ The capacitor is polarised: striped leg to GND or it can pop. It smooths the current bursts from the LEDs and motor so the Nano doesn't reset.

## Electronics: on the deck

### 29. Boards on the deck

![](../images/assembly/manual/29_boards.png)

**You need:** 1× MX1508 motor driver, 1× foam tape or zip ties

Stick the perfboard on the back half of the deck with foam tape (or zip-tie it through the hole grid), Nano USB port toward the LEFT edge. The MX1508 motor driver goes next to the motor. Keep the right wall (with the USB-C jack) beside the block.

> ⚠️ The spot shown is a suggestion: anywhere on the hole grid works.

### 30. Sensors, motor driver, speaker

![](../images/assembly/manual/perfboard_7.png)

**You need:** 1× 100 nF ceramic capacitor, 1× insulated hookup wire

Each Hall sensor: VCC to +5 V, GND to GND, OUT to A0 (hit), A1 (lift bottom) or A2 (lift top). MX1508: + to +5 V, - to GND, IN1 to D5, IN2 to D9; motor wires to its MOTOR-A outputs, 100 nF across the motor tabs. Speaker: its two wires to DFPlayer pins 6 and 8, either way round.

> ⚠️ These parts stay with the core, so solder them straight on. Full diagram: docs/wiring.md. Then continuity check again: +5 V to GND must NOT beep.

### 31. Flash and test BEFORE closing it up

![](../images/assembly/manual/29_boards.png)

**You need:** 1× microSD card, 1-32 GB, 1× USB cable for the Nano

Copy audio/sd to a FAT32 microSD card (folder 01 at the root) and put it in the DFPlayer. Flash firmware/mystery_block over the Nano's USB. Power from the USB-C jack: chime, ring shimmer, car drives DOWN. Send f in the Serial Monitor (115200): the car rises, waits, comes down. Wave a magnet under the HIT sensor: coin sound + lift.

> ⚠️ The hopper closes the electronics bay. Once it is on you can't reach the Nano or the SD card without taking a wall off, so test everything now. Never plug in the Nano's USB and the USB-C jack at the same time.

## Hopper and light

### 32. Hopper over the tube

![](../images/assembly/manual/32_hopper.png)

Thread the LED-ring lead (plug end first) up through the round wire hole at the front-right of the hopper floor. Lower the hopper over the tube and housing: the rib on the tube goes in the slot, the housing through its cutout, the four corner pegs into the holes underneath. It rests there; the walls clamp it.

> ⚠️ The wire hole is 8 mm: a Dupont plug goes through, a JST-XH plug may not.

### 33. LED collar and ring

![](../images/assembly/manual/33_collar.png)

**You need:** 1× M3×6 (optional), 1× 24-LED WS2812 ring, 1× hot glue

Slide the LED collar down onto the top of the tube, disc down, until its top is about 2 mm below the tube top. Lock it with the M3 screw in its side (or a wrap of tape). Hot glue the 24-LED ring on the disc, LEDs UP, and plug in its lead.

> ⚠️ The collar screw is not in the BOM: any short M3 (4-8 mm) works, or use tape.

## Walls and lid

### 34. Back wall

![](../images/assembly/manual/34_wall_back.png)

**You need:** 4× M3×8 button head

Hold the wall against the core and start all four M3×8 by hand through the rivet holes (two into the deck, two into the hopper) before tightening any of them. The back wall has two holes high up for wall mounting.

### 35. Right wall

![](../images/assembly/manual/35_wall_right.png)

**You need:** 4× M3×8 button head

Hold the wall against the core and start all four M3×8 by hand through the rivet holes (two into the deck, two into the hopper) before tightening any of them. The USB-C jack is already in it and wired: tuck the leads in, don't pull them.

### 36. Front wall

![](../images/assembly/manual/36_wall_front.png)

**You need:** 4× M3×8 button head

Hold the wall against the core and start all four M3×8 by hand through the rivet holes (two into the deck, two into the hopper) before tightening any of them.

### 37. Left wall

![](../images/assembly/manual/37_wall_left.png)

**You need:** 4× M3×8 button head

Hold the wall against the core and start all four M3×8 by hand through the rivet holes (two into the deck, two into the hopper) before tightening any of them. The mitred corners close with a hairline V-groove.

### 38. Rivet caps

![](../images/assembly/manual/38_wall_caps.png)

**You need:** 16× rivet cap (printed)

Press a rivet cap into each of the 16 rivet holes over the screw heads. If one is loose, a tiny dot of hot glue (it still pries off if you ever need to take a wall off).

### 39. Lid on

![](../images/assembly/manual/39_lid.png)

Lid on top, round hole over the tube. The magnets click it into place. Lift it off to load capsules.

## Hit panel

### 40. Turn it over onto the lid

![](../images/assembly/manual/40_flip.png)

Turn the whole block over so it stands on its lid, and take out the two blocks. The bottom of the deck is now on top, with the four M4 inserts.

### 41. O-rings and sleeves

![](../images/assembly/manual/41_sleeves.png)

**You need:** 4× O-ring 8 mm ID × 2 mm, 4× sleeve (printed)

Roll an O-ring onto each printed sleeve and stand one sleeve on each M4 insert. The O-ring ends up between the panel boss and the deck: it is the bumper.

### 42. Hit panel and 4 guide screws

![](../images/assembly/manual/42_hit_panel.png)

**You need:** 4× M4×30 button head, 4× M4 washer, 12 mm OD

Lay the hit panel on, bosses down over the sleeves (the magnet post goes next to the hit sensor). In each corner: washer on an M4×30, through the panel and sleeve into the insert. Tighten until snug. The sleeve is the spacer, so you can't squash anything.

### 43. Check the panel moves

![](../images/assembly/manual/43_panel_check.png)

Turn the block back up. The panel hangs 4 mm and falls back freely when you push it up. If it sticks, open the boss holes a little with an 8.5 mm drill.

## Finish

### 44. Load and test

![](../images/assembly/manual/44_load.png)

**You need:** 19× 32 mm capsules (up to)

Lid off, pour in 15-19 capsules (32 mm), lid back on. Hold the block up and tap the bottom: coin sound, gold flash, a capsule rises out of the lid and waits 8 s. Every 10th hit is a bonus.

### 45. Mount it on the wall

![](../images/assembly/manual/45_mount.png)

**You need:** 2× #8 / 4 mm wood screw + wall anchor

Head height. Mark the two holes in the back wall (56 mm apart, 143 mm above the bottom), drill and fit anchors. Lid off, capsules out, and drive the two screws from inside with a stubby screwdriver. Run the USB-C cable down from the right side.
