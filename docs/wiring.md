# Wiring

![Wiring diagram](images/wiring.png)

([SVG](images/wiring.svg), regenerate with `python tools/wiring_diagram.py`)

| From | To | Notes |
|---|---|---|
| USB-C jack VBUS | +5 V rail | 22 AWG if you have it |
| USB-C jack GND | GND rail | |
| 1000 µF capacitor | across +5 V / GND | close to the LED ring wires. Mind polarity |
| Nano 5V | +5 V rail | powering through the 5V pin bypasses the Nano's regulator (correct for a 5 V supply) |
| Nano GND | GND rail | |
| SS49E (hit) VCC / GND / OUT | +5 V / GND / **A0** | pins left→right with the printed face toward you |
| SS49E (lift bottom) VCC / GND / OUT | +5 V / GND / **A1** | lower seat on the belt housing |
| SS49E (lift top) VCC / GND / OUT | +5 V / GND / **A2** | upper seat on the belt housing |
| MX1508 **+** / **−** | +5 V / GND | the motor runs straight off the 5 V supply (HW-354 board labels; some boards say VCC/VM and GND) |
| Nano **D5** / **D9** | MX1508 **IN1** / **IN2** | IN1/IN2 drive the MOTOR-A pair. IN3/IN4 and MOTOR-B (second channel) stay empty |
| MX1508 **MOTOR-A** (2 holes) | N20 motor | either way round (some boards label these OUT1/OUT2). Solder a **100 nF** ceramic across the motor tabs |
| Nano **D6** | 330 Ω → LED ring **DIN** | resistor near the ring |
| LED ring 5V / GND | +5 V / GND rails | |
| Nano **D10** (RX) | DFPlayer **TX** | |
| Nano **D11** (TX) | 1 kΩ → DFPlayer **RX** | the resistor removes a nasty buzz |
| Nano **D4** | DFPlayer **BUSY** | optional, unused by default firmware |
| DFPlayer VCC / GND | +5 V / GND | |
| DFPlayer **SPK1 / SPK2** | speaker | direct, no amp needed (built-in 3 W) |

**Tips**

* Build it on the bench first, flash and test, *then* install.
* Use plugs (JST-XH or Dupont) for the ring, Hall sensor and USB-C jack, so the
  walls and hopper can come off without desoldering.
* Check the motor direction on the bench before closing the block: at power-up
  the car must drive **down**. If it goes up instead (and the LEDs blink red
  after 5 s), swap the two motor wires or set `MOTOR_REVERSE 1`.
* Don't power the LEDs at full white from USB: `LED_BRIGHTNESS` defaults to 80/255.
* Power the jack with a **USB-A brick + USB-A to USB-C cable**. The 2-pin jack has
  no CC resistors, so USB-C to USB-C chargers never switch on (you measure 0 V).
* Unplug the block's USB-C supply before connecting the Nano's own USB port to
  a computer for programming. Two 5 V supplies fighting each other is the one
  way to damage things here.
