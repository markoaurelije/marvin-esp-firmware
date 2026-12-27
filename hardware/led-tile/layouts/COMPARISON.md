# LED tile with one IS31FL3733: layout comparison (2026-12-22)

Sketch, to scale: `layouts.png` / `layouts.svg`, drawn and checked by `sketch.py`. Placement only, nothing is routed yet.
This replaces the earlier comparison with 3x MAX7221.

**Decision: C was chosen**, for fixing points at the top. The finished board is described in [../README.md](../README.md); where the two differ, the README is right. Changes while routing: the upper right hole lines up with the lower one (X 180.3), the upper holes sit 0.2 mm higher, the top strip is 1.6 mm wider, and the CS numbers of the right half are different.

**Rev 2.1:** layout C now carries the QFN-48 chip of column B (IS31FL3733-QFLS4-TR), because the eTQFP-48 was out of stock at LCSC. The board size did not change.

**Rev 2.2:** no sockets any more, wires connect the carrier. The top edge has a recess for the ESP antenna, so the SW lines left the top strip. The sketches below still show the sockets.

**Rev 2.3:** the four holes are open slots now, for the posts of the case.

| | A: eTQFP-48 | B: QFN-48 | C: A plus a top strip | Today |
|---|---|---|---|---|
| Size (height x width) | **39.5 x 85.75 mm** | 38 x 85.75 mm | 45.6 x 85.75 mm | 50 x 89.25 mm |
| Chip | IS31FL3733**B**-TQLS4-TR | IS31FL3733-QFLS4-TR | as A | 3x MAX7221 |
| All SMD on the LED side | yes | yes | yes | no |
| M3 holes | 2, shared with the carrier | 2, shared with the carrier | 4 (2 shared, 2 tile only) | none |

**Recommendation: A.** Routing may still add up to about 1 mm to any of the three heights.

37.3 mm is the lower limit for any chip: the IN and OUT pins must clear the last LED row, and the carrier's holes and bottom edge sit 3.7 mm and 7 mm below pin 1.

## Chip package

| | eTQFP-48 (A, C) | QFN-48 (B) |
|---|---|---|
| Body, height | 7 x 7 mm (9 mm over the legs), 1.2 mm max | 6 x 6 mm, 0.8 mm max |
| Pin pitch, land width | 0.5 mm, 0.30 mm | 0.4 mm, 0.20 mm |
| Checking the joints | every leg visible | mostly hidden, only the pad ends show at the edge |
| Fixing a bad joint | soldering iron | usually hot air or the hot plate again, which reheats the LEDs |
| Thermal pad | 4.1 mm, hidden | 4.6 mm, hidden |
| LCSC (2026-12-22) | C17348851: **out of stock**, $2.91 listed | C506251: 2,072 in stock, $1.47 |
| Elsewhere | DigiKey: 2,942 in stock, $2.81 | |
| PWM frequency | selectable, 26.7 kHz is above hearing | fixed at about 7-8 kHz, the capacitors may hum |

- Heat is a suspect in the LED failures, so a joint that can be fixed without reheating the LEDs is worth 1.5 mm and a second order. That is the reason for A.
- IS31FL3733B-QFLS4-TR (C5362338) is also out of stock at LCSC.
- With either package the chip can report open and short LEDs itself, which also tests its own matrix joints after soldering.

## Common to A, B and C
- **LEDs:** same positions, 3.5 mm pitch, 45 degree angle and polarity (anode upper left).
- **Zig-zag edges:** unchanged, panels repeat every 84 mm, with a nominal gap of 0 at the teeth as today. The tab at the lower right and its notch at the lower left are gone, because the IN socket moves up into the notch. New tiles join each other, but a new tile can't sit to the right of an old one.
- **Sockets:** IN and OUT keep their pin order and their position relative to each other and to the carrier. Relative to the LEDs they move up by 10 mm (A, C) or 11.5 mm (B), and the carrier moves with them. Leaving them where they are would keep the board about 50 mm high.
- **Holes:** the carrier's two lower holes go through both boards. Its two upper holes fall between the LEDs, where the largest free circle is 1.1 mm across.
- **Front:** the chip is lower than the old MAX7221 (2.65 mm). The tallest parts in the strip are now the 22 uF capacitor and the screw heads.
- **By hand:** only the IN and OUT sockets, on the back.

## Circuit
- 5 V from IN pin 1 and OUT pin 1 feeds PVCC, AVCC and DVCC. Capacitors as in the datasheet: 0.47 uF + 0.1 uF at each PVCC pin and at AVCC/DVCC, 0.47 uF at VIO, 22 uF bulk.
- 3.3 V for VIO and SDB: XC6206P332MR-G (C5446, SOT-23, 692,615 in stock, $0.13), 6 V maximum input, 1 uF in and out. SDB is pulled up to 3.3 V. IICRST goes to GND, INTB and SYNC stay open.
- **LED current: R_ISET = 47k (recommended).** I = 840 / R_ISET gives 17.9 mA peak, 1.4 mA average per LED at full brightness, and about 270 mA with all LEDs on.
  - That is 1.6 times the old tile's maximum (0.88 mA average, calculated for 74k). A global current setting (GCC) of about 161 gives the old brightness.
  - The peak stays under 20 mA, a common continuous rating for 1206 white LEDs (assumed, the LED type is unknown), so a stuck scan can't overload an LED.
  - Chip heat is about 0.5 W with all LEDs on (3.0 V LEDs assumed).
- **MarVin3** has the same chip in eTQFP-48. Its pin connections match the October 2024 datasheet, so it is a usable reference. It was never built, uses 30k (28 mA peak) and has fewer capacitors than the datasheet asks for.

## LED mapping (12 x 16 chip, 24 x 8 display)
Column c = 0-23 from the left, row r = 0-7 from the top, seen from the front:

| | SW (cathodes) | CS (anodes) |
|---|---|---|
| Left half, c = 0-11 | c + 1 | r + 9 |
| Right half, c = 12-23 | 24 - c | r + 1 |

- All 192 LEDs get a unique pair (checked by script). It is the same scheme as MarVin3.
- The two columns of each SW line meet at the chip in the middle. The numbers may be swapped among themselves while routing; the README will hold the final table.
- The old wiring can't be reused as it is: it has 24 row lines and 24 column lines, the new one 16 and 12.

## More panels
- Four solder pads on the back at each side edge: 5V, GND, SCL, SDA. No DOUT chain. Only the first panel needs a carrier.
- ADDR2 is fixed to GND. ADDR1 has a resistor to GND and three solder jumpers (SCL, SDA, 3.3 V): addresses 0x50, 0x51, 0x52 and 0x53, so up to 4 panels.
- The carrier's current sensor clips at 819 mA, which is 3 panels with everything on at 47k. Run the bus at 100 kHz with several panels, because of the 4.7k pull-ups.

## Effects elsewhere (nothing changed there)
- **Firmware:** the current firmware can't drive this tile. It needs a new I2C display driver.
- **Carrier:** its level shifter (U4, R11-R13, R16, R17, C9) has no job with this tile and can be left unfitted. It doesn't hurt if fitted.

## Calculated, read or assumed
- Calculated: sizes, part overlaps, screw-head clearance, edge fit of two panels, currents.
- Read from the Lumissil datasheets (3733 Rev. G, 3733B Rev. E, both 2024-10-29): pins, lands, current formula, addresses, registers.
- Stock and prices: LCSC and DigiKey pages on 2026-12-22.
- Assumed: 2 layers are enough. The LED type and its forward voltage are unknown.
