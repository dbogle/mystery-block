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

### 8. Hall sensors: which leg is which

![](../images/assembly/manual/hall_1.png)

**You need:** 3× SS49E Hall sensor

There are three SS49E Hall sensors: HIT (under the deck), lift BOTTOM and lift TOP. Hold one with the flat printed face toward you, legs down: left leg VCC, middle GND, right OUT. Give each the same colours: red = VCC, black = GND, yellow (or any other) = OUT.

### 9. Solder leads onto the Hall sensors

![](../images/assembly/manual/hall_2.png)

**You need:** 9× hookup wire (3 red, 3 black, 3 yellow), 9× heat-shrink, ~1.5 cm, 1.5-2 mm, 1× solder + iron

Do this now, before they are glued in. Three wires per sensor: about 15 cm for HIT, 20 cm for BOTTOM, 30 cm for TOP. Heat-shrink on the wire first, then solder each wire to its leg about 5 mm from the body and shrink it over the joint. Tape-label each bundle HIT / BOTTOM / TOP.

> ⚠️ The legs are only 1.3 mm apart: the heat-shrink is what stops them touching. No heat-shrink? Wrap each joint in a thin strip of electrical tape.

## Chassis: sensor and speaker

### 10. Hit sensor under the deck

![](../images/assembly/manual/10_hit_sensor.png)

**You need:** 1× SS49E Hall sensor, 1× hot glue

Chassis upside down. Feed the HIT sensor's three wires through the small hole next to the pocket, then lay the sensor flat in the pocket, printed face toward you (it faces the hit panel), legs bent into the hole. A dab of hot glue. The wires come out on top, next to the perfboard spot.

### 11. Speaker in its seat

![](../images/assembly/manual/11_speaker.png)

**You need:** 1× 40 mm speaker, 1× hot glue

Chassis right way up. Drop the speaker into the round seat at the front-left of the deck, cone facing DOWN (it plays through the grille and the hit panel). Hot glue around the rim.

## Lift

### 12. Chassis up on blocks

![](../images/assembly/manual/12_blocks.png)

**You need:** 2× blocks or books, 30-40 mm tall

Stand the chassis on two blocks or books 30-40 mm tall, set in from the edges as shown. The car pokes out under the deck, the housing screws go in from below, and later the walls slide down past the blocks. Keep it on these blocks until the hit-panel steps.

### 13. Pulley onto the motor shaft

![](../images/assembly/manual/13_pulley.png)

**You need:** 1× N20 gear motor, 1× GT2 20T pulley, 3 mm bore, 1× 1.5 mm hex key

On the table. Hub (the end with the set screws) toward the motor. Turn it so a set screw sits on the FLAT of the D-shaft and snug it lightly with the small hex key. You line it up in the next step.

### 14. Motor into its cradle

![](../images/assembly/manual/14_motor.png)

**You need:** 2× small zip tie

Lay the motor in the U-channel, shaft toward the tube, pulley in the pocket in the deck. Slide the pulley along the shaft until its teeth line up with the slot in front of the round tube socket, then tighten its set screw. Strap the motor down with two zip ties through the slots.

> ⚠️ From now on don't turn the pulley by hand: the gearbox barely turns backwards.

### 15. Magnet in the car's belt clamp

![](../images/assembly/manual/15_car_magnet.png)

**You need:** 1× 6×3 mm magnet, 1× CA glue

On the table. A drop of CA in the round pocket on the RIGHT face of the belt clamp (the end of the car's arm). Press the magnet in flush. Either way up.

### 16. Lift sensors into the belt housing

![](../images/assembly/manual/16_lift_sensors.png)

**You need:** 2× SS49E Hall sensor, 1× glue

On the table. The two pockets on the RIGHT wall of the housing take one SS49E each, slid in from above: legs UP, flat printed face against the housing. Lower = BOTTOM sensor, upper = TOP sensor (check the labels). A dab of glue each. Bend the wires out to the right and let them hang down.

### 17. Car into the chassis

![](../images/assembly/manual/17_car.png)

Straight down into the round hole in the deck, arm to the FRONT (over the pulley). It stops when the sloped web under the arm rests in the slot in the deck.

### 18. Tube over the car

![](../images/assembly/manual/18_tube.png)

Slot to the FRONT (the arm runs in it), window to the BACK, small rib to the RIGHT. Slide it down over the car into the round socket.

### 19. Belt into the clamp (no screw)

![](../images/assembly/manual/19_belt_clamp.png)

**You need:** 1× GT2 belt, 123 teeth (246 mm)

Cut the belt to 123 teeth (246 mm). Lift the car about 3 cm by its arm. Teeth to the FRONT, slide one end into the clamp from the LEFT, in the lower half, belt hanging down, until it stops against the far side. Feed the free end down past the pulley on the car side, under the pulley and up the front. Loop it over the top and slide that end into the upper half from the LEFT until it meets the first. Lower the car.

> ⚠️ The ridges in the clamp sit in the belt's teeth, so it can't slip. Push each end all the way in: the belt edge touches the closed side.

### 20. Belt housing and its 2 screws

![](../images/assembly/manual/20_housing.png)

**You need:** 2× M3×14 button head

Lower the housing straight down, foot tab to the FRONT, belt loop out of the opening at the top and the arm inside. The notch in the right wall goes over the pulley hub. From under the deck, two M3×14 up into the foot tab.

> ⚠️ M3×14 (12-16 work). M3×8 is too short to get through the 10 mm deck.

### 21. Idler at the top

![](../images/assembly/manual/21_idler.png)

**You need:** 1× M3×25 socket head, 1× M3 nyloc nut, 1× GT2 20T toothless idler

Slip the idler into the top of the belt loop through the opening. Push the M3×25 in from the LEFT through the housing and the idler. Nyloc on the right, snug: the idler must still spin.

## Electronics: the perfboard

### 22. Place the Nano and DFPlayer

![](../images/assembly/manual/perfboard_1.png)

**You need:** 1× 5×7 cm perfboard, 1× Nano R4 (with header pins), 1× DFPlayer Mini

Perfboard holes are NOT connected to each other: every connection is a wire you add underneath. Set the Nano along one long edge, USB-C port hanging just over the edge. Leave a gap and put the DFPlayer below it, SD card slot facing OUT so the card can come out.

> ⚠️ Every pin of both rows must go through a hole, not onto the solid pad strip along the board edge. The Nano's right-hand row carries D5, D6, D9, D10, D11.

### 23. Solder the Nano's pins

![](../images/assembly/manual/perfboard_1.png)

**You need:** 1× solder + soldering iron

Iron at about 330 °C for leaded solder, 350-370 °C for lead-free. Solder ONE corner pin, check the Nano sits flat and square, then do the rest: heat pin and pad together for a second, feed solder into the joint (not onto the iron), stop at a small shiny cone. Solder every pin.

> ⚠️ No Nano header pins? Solder a header strip onto the Nano first. Female header sockets (optional) let you unplug the modules later.

### 24. Solder the DFPlayer's pins

![](../images/assembly/manual/perfboard_1.png)

**You need:** 1× solder

Same again for the DFPlayer: one corner pin first, check it sits flat, then all 16 pins.

### 25. Trim the pins and turn the board over

![](../images/assembly/manual/perfboard_2.png)

**You need:** 1× flush cutters

Cut every pin just above its solder cone (about 1 mm) with flush cutters, holding a finger over it so the bit doesn't fly. Then flip the board over left-to-right. All the wiring from here on is on this side.

> ⚠️ DFPlayer pins: 1 VCC, 2 RX, 3 TX, 6 + 8 speaker, 7 + 10 GND. Pin 1 and pin 16 are at the same end. The two GND pins beep (continuity) to the SD card's metal case.

### 26. Two bare wires: the power rails

![](../images/assembly/manual/perfboard_3.png)

**You need:** 2× bare wire, ~4 cm

A rail is a long bare wire many things connect to. Straighten two bare wires (cut resistor legs or stripped solid wire). Lay one along column D (+5 V) and one along column B (GND), rows 2-14, and solder each to a pad every 3 holes. Mark + and - on the top side.

### 27. Power wires to the rails

![](../images/assembly/manual/perfboard_4.png)

**You need:** 4× insulated hookup wire

INSULATED wire, stripped 3 mm at each end. Nano 5V and DFPlayer VCC to the +5 V rail; Nano GND and DFPlayer GND to the GND rail. Solder each end onto the pin stub or straight onto the rail wire.

> ⚠️ Insulated wires may cross a rail; bare wire never may. Check now: multimeter on continuity, +5 V rail to GND rail must NOT beep.

### 28. The two data wires

![](../images/assembly/manual/perfboard_5.png)

**You need:** 1× 1 kΩ resistor, 2× insulated hookup wire

Nano D10 straight to DFPlayer TX (pin 3). Nano D11 to one leg of the 1 kΩ resistor; its other leg to DFPlayer RX (pin 2). The resistor goes in from the top through two free holes, legs soldered underneath.

> ⚠️ The 1 kΩ resistor stops a buzz from the speaker.

### 29. USB-C jack through the right wall

![](../images/assembly/manual/29_usb_jack.png)

**You need:** 1× USB-C panel jack + nut, 1× right wall (round hole)

Do this BEFORE soldering the jack's leads: the jack only fits through the hole on its own. The right wall is the one with the round 12 mm hole. Push the leads through from the OUTSIDE, then the jack, nut on the inside, finger tight plus a quarter turn. The wall now stays tethered to the board.

> ⚠️ Leave the leads long (about 25 cm) so the wall can sit beside the block while you work.

### 30. USB-C power, big capacitor, LED plug

![](../images/assembly/manual/perfboard_6.png)

**You need:** 1× 1000 µF capacitor, 1× 330 Ω resistor, 3× male header pins (LED plug)

USB-C jack leads (jack already through the wall): red to +5 V, black to GND. 1000 µF capacitor: long leg to +5 V, striped leg to GND. LED plug: 3 header pins: one to +5 V, one to GND, one through the 330 Ω resistor to Nano D6.

> ⚠️ The capacitor is polarised: striped leg to GND or it can pop. It smooths the current bursts from the LEDs and motor so the Nano doesn't reset.

## Electronics: on the deck

### 31. Boards on the deck

![](../images/assembly/manual/31_boards.png)

**You need:** 1× MX1508 motor driver, 1× foam tape or zip ties

Stick the perfboard on the back half of the deck with foam tape (or zip-tie it through the hole grid), Nano USB port toward the LEFT edge. The MX1508 motor driver goes next to the motor. Keep the right wall (with the USB-C jack) beside the block.

> ⚠️ The spot shown is a suggestion: anywhere on the hole grid works.

### 32. Route the Hall sensor wires

![](../images/assembly/manual/32_sensor_route.png)

**You need:** 1× hot glue

HIT: already up through its hole, right beside the perfboard. BOTTOM and TOP: run both bundles straight down the right side of the housing, past the motor, then across the deck to the perfboard. A dab of hot glue every few cm keeps them flat and away from the belt and the car.

> ⚠️ The TOP sensor's wires must hug the housing: the hopper has a notch right there that they run down through once it is on. Nothing may touch the belt.

### 33. Hall sensor wires onto the perfboard

![](../images/assembly/manual/perfboard_7.png)

**You need:** 1× solder + iron

Each sensor: red (VCC) onto the +5 V rail, black (GND) onto the GND rail, yellow (OUT) to its Nano pin: HIT to A0, BOTTOM to A1, TOP to A2. Speaker: its two wires to DFPlayer pins 6 and 8, either way round.

> ⚠️ Mixed up BOTTOM and TOP? The car will stop at the wrong end. Swap the two yellow wires (A1/A2).

### 34. Motor driver (MX1508)

![](../images/assembly/manual/mx1508.png)

**You need:** 1× 100 nF ceramic capacitor, 6× insulated hookup wire

+ to the +5 V rail, − to the GND rail. IN1 to Nano D5, IN2 to Nano D9. The motor's two wires go in the two MOTOR-A holes, either way round. IN3, IN4 and MOTOR-B stay empty. Solder the 100 nF capacitor across the motor's own two tabs.

> ⚠️ Some MX1508 boards print OUT1/OUT2 instead of MOTOR-A: same thing. Then continuity check again: +5 V to GND must NOT beep.

### 35. Flash and test BEFORE closing it up

![](../images/assembly/manual/31_boards.png)

**You need:** 1× microSD card, 1-32 GB, 1× USB cable for the Nano, 1× USB-A brick + USB-A to USB-C cable

Copy audio/sd to a FAT32 microSD card (folder 01 at the root) and put it in the DFPlayer. Flash firmware/mystery_block over the Nano's USB. Power the USB-C jack from a USB-A brick + A-to-C cable: chime, ring shimmer, car drives DOWN. Send f in the Serial Monitor (115200): the car rises, waits, comes down. Wave a magnet under the HIT sensor: coin sound + lift.

> ⚠️ The hopper closes the electronics bay. Once it is on you can't reach the Nano or the SD card without taking a wall off, so test everything now. Never plug in the Nano's USB and the USB-C jack at the same time. Use a USB-A to USB-C cable: a USB-C to USB-C charger gives 0 V on this jack.

## Hopper and light

### 36. Check the notch beside the housing

![](../images/assembly/manual/36_hopper_notch.png)

**You need:** 1× drill 3-4 mm, hobby knife, small file

Hoppers printed before Dec 14 don't have this notch, and won't go down past the TOP sensor without it. Cut it out: on the RIGHT edge of the slot the housing goes through, front end, 5 mm wide x 8 mm long, the full height. Drill a few 3-4 mm holes in a row, then clean up with a knife and file.

> ⚠️ New hopper prints (stl/hopper.stl from now on) already have it. The TOP sensor's wires run down through this notch.

### 37. Hopper over the tube

![](../images/assembly/manual/37_hopper.png)

Thread the LED-ring lead (plug end first) up through the round wire hole at the front-right of the hopper floor. Lower the hopper over the tube and housing: rib in the slot, housing through its cutout, the TOP sensor's wires sliding into the notch, the four corner pegs into the holes underneath. It rests there; the walls clamp it.

> ⚠️ The wire hole is 8 mm: a Dupont plug goes through, a JST-XH plug may not.

### 38. LED collar and ring

![](../images/assembly/manual/38_collar.png)

**You need:** 1× M3×6 (optional), 1× 24-LED WS2812 ring, 1× hot glue

Slide the LED collar down onto the top of the tube, disc down, until its top is about 2 mm below the tube top. Lock it with the M3 screw in its side (or a wrap of tape). Hot glue the 24-LED ring on the disc, LEDs UP, and plug in its lead.

> ⚠️ The collar screw is not in the BOM: any short M3 (4-8 mm) works, or use tape.

## Walls and lid

### 39. Back wall

![](../images/assembly/manual/39_wall_back.png)

**You need:** 4× M3×8 button head

Hold the wall against the core and start all four M3×8 by hand through the rivet holes (two into the deck, two into the hopper) before tightening any of them. The back wall has two holes high up for wall mounting.

### 40. Right wall

![](../images/assembly/manual/40_wall_right.png)

**You need:** 4× M3×8 button head

Hold the wall against the core and start all four M3×8 by hand through the rivet holes (two into the deck, two into the hopper) before tightening any of them. The USB-C jack is already in it and wired: tuck the leads in, don't pull them.

### 41. Front wall

![](../images/assembly/manual/41_wall_front.png)

**You need:** 4× M3×8 button head

Hold the wall against the core and start all four M3×8 by hand through the rivet holes (two into the deck, two into the hopper) before tightening any of them.

### 42. Left wall

![](../images/assembly/manual/42_wall_left.png)

**You need:** 4× M3×8 button head

Hold the wall against the core and start all four M3×8 by hand through the rivet holes (two into the deck, two into the hopper) before tightening any of them. The mitred corners close with a hairline V-groove.

### 43. Rivet caps

![](../images/assembly/manual/43_wall_caps.png)

**You need:** 16× rivet cap (printed)

Press a rivet cap into each of the 16 rivet holes over the screw heads. If one is loose, a tiny dot of hot glue (it still pries off if you ever need to take a wall off).

### 44. Lid on

![](../images/assembly/manual/44_lid.png)

Lid on top, round hole over the tube. The magnets click it into place. Lift it off to load capsules.

## Hit panel

### 45. Turn it over onto the lid

![](../images/assembly/manual/45_flip.png)

Turn the whole block over so it stands on its lid, and take out the two blocks. The bottom of the deck is now on top, with the four M4 inserts.

### 46. O-rings and sleeves

![](../images/assembly/manual/46_sleeves.png)

**You need:** 4× O-ring 8 mm ID × 2 mm, 4× sleeve (printed)

Roll an O-ring onto each printed sleeve and stand one sleeve on each M4 insert. The O-ring ends up between the panel boss and the deck: it is the bumper.

### 47. Hit panel and 4 guide screws

![](../images/assembly/manual/47_hit_panel.png)

**You need:** 4× M4×30 button head, 4× M4 washer, 12 mm OD

Lay the hit panel on, bosses down over the sleeves (the magnet post goes next to the hit sensor). In each corner: washer on an M4×30, through the panel and sleeve into the insert. Tighten until snug. The sleeve is the spacer, so you can't squash anything.

### 48. Check the panel moves

![](../images/assembly/manual/48_panel_check.png)

Turn the block back up. The panel hangs 4 mm and falls back freely when you push it up. If it sticks, open the boss holes a little with an 8.5 mm drill.

## Finish

### 49. Load and test

![](../images/assembly/manual/49_load.png)

**You need:** 19× 32 mm capsules (up to)

Lid off, pour in 15-19 capsules (32 mm), lid back on. Hold the block up and tap the bottom: coin sound, gold flash, a capsule rises out of the lid and waits 8 s. Every 10th hit is a bonus.

### 50. Mount it on the wall

![](../images/assembly/manual/50_mount.png)

**You need:** 2× #8 / 4 mm wood screw + wall anchor

Head height. Mark the two holes in the back wall (56 mm apart, 143 mm above the bottom), drill and fit anchors. Lid off, capsules out, and drive the two screws from inside with a stubby screwdriver. Run the USB-A to USB-C cable down from the right side.
