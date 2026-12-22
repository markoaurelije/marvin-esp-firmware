# MarVin2 LED tile, rev 2.0

24 x 8 white 1206 LEDs, driven by one IS31FL3733**B** over I2C. It replaces the old tile with three MAX7221. The ESP carrier rev 1.7 plugs into the back, unchanged.

**Status: designed and checked on the computer, never built.** What was not tested is listed at the end.

![Front](renders/tile_front.png)
![Back](renders/tile_back.png)

| | New tile | Old tile |
|---|---|---|
| Size (width x height) | 85.75 x 45.6 mm | 89.25 x 50 mm |
| SMD parts | all on the front | both sides |
| M3 holes | 4 | none |
| Driver | 1x IS31FL3733B (I2C) | 3x MAX7221 (SPI) |
| Clock chip, supercap | none (the firmware uses NTP) | PCF8563, 0.22 F |

**The current firmware can't drive this tile.** It needs a new display driver, see [Firmware](#firmware).

## Files
- `kicad/`: KiCad 9 project
- `fab/`: Gerbers (`marvin2_led_tile_gerbers_JLCPCB.zip`), BOM, CPL, schematic PDF, assembly drawing, ERC and DRC reports
- `generator/`: scripts that build everything above, `./generator/build.sh all`
- `layouts/`: the layout comparison, layout C was chosen

## Same as the old tile
Compared with the old Eagle file by `generator/check.py`:
- Position, angle (45 degrees) and polarity of all 192 LEDs: anode upper left, cathode lower right.
- 3.5 mm pitch and the zig-zag edges. Panels repeat every 84 mm.
- Pin order of IN and OUT, and the distance between them.

## Changed
- IN and OUT sit 10 mm higher relative to the LEDs, so the carrier does too.
- The tab at the lower right and its notch at the lower left are gone. New tiles join each other, but a new tile can't sit to the right of an old one.
- No SPI chain. More panels connect over I2C, see [More panels](#more-panels).

| Pin | IN | OUT |
|---|---|---|
| 1 | 5 V | 5 V |
| 2 | not used (LOAD on the carrier) | not used |
| 3 | not used (DIN on the carrier) | SCL |
| 4 | not used | SDA (was DOUT) |
| 5 | not used (CLK on the carrier) | not used |
| 6 | GND | GND |

## Ordering
- **Board:** 2 layers, 1.6 mm, 1 oz. Smallest features: 0.2 mm tracks, 0.145 mm spacing, vias 0.55 mm with a 0.3 mm hole. JLCPCB lists 0.10 mm tracks and spacing and 0.25/0.15 mm vias (checked 2026-12-22).
- **Stencil:** order one for the front. The driver has 0.5 mm pitch.
- **Driver U1: IS31FL3733B-TQLS4-TR**, eTQFP-48. LCSC C17348851 was **out of stock** on 2026-12-22. DigiKey had 2,942 at $2.81.
  - Don't buy the version without B: some registers differ. Don't buy the QFN (-QFLS4): it doesn't fit.

LCSC stock on 2026-12-22:

| Ref | Part | LCSC | Per tile | In stock |
|---|---|---|---|---|
| D1-D192 | White LED 1206, XL-3216UWC, 20 mA | C965828 | 192 | 202,900 |
| C1 | 22 uF 25 V, 1206 | C12891 | 1 | 648,120 |
| C2, C4, C6, C10 | 470 nF, 0805 | C13967 | 4 | 201,840 |
| C3, C5, C7 | 100 nF, 0805 | C28233 | 3 | 965,190 |
| C8, C9 | 1 uF, 0805 | C28323 | 2 | 1,229,290 |
| R1 | 47k 1%, 0805 | C17713 | 1 | 179,700 |
| R2, R3 | 100k, 0805 | C149504 | 2 | 1,675,600 |
| U2 | XC6206P332MR-G, 3.3 V, SOT-23 | C5446 | 1 | 692,615 |

By hand: two 2x3 female sockets, 2.54 mm, 8.5 mm high, for IN and OUT. They have no LCSC number here.

The CPL rotations of U1, U2 and the LEDs match LCSC's own footprints (checked 2026-12-22). JLCPCB's preview was not tried: look at pin 1 of U1 and the LED polarity there if they assemble the board.

## Assembly
1. Print paste with a 0.12 mm stencil and place all front parts. `fab/assembly_front.pdf` shows every reference and value.
   - LEDs: cathode to the lower right, where the bar of the small symbol on the board is. Check the cathode mark in the LED's datasheet, it differs between makers.
   - U1: pin 1 is at the lower right, at the triangle.
2. Solder on the hot plate. U1 allows 260 °C at most and wants 60-150 s above 217 °C (lead-free paste). Check the LED's own limit, it may be lower.
   - The XL-3216UWC has moisture level 3. Use a freshly opened bag or dry the LEDs first.
3. Check U1's legs for bridges and fix them with an iron. The LEDs don't need to be reheated for that.
4. Solder IN and OUT on the **back**, by hand.
5. Before plugging in the carrier, check that 5 V and GND are not shorted.

## Mounting
- The two lower holes line up with the carrier's two lower holes: 11 mm spacers between the boards.
- The two upper holes are for the tile alone. The carrier's upper holes stay hidden behind the LEDs.
- Hole spacing is 67.5 mm across and 39.3 mm up. Screw heads and spacers up to 6.4 mm across fit, so normal 5.5 mm hex spacers do. Standard 7 mm washers don't.
- Within 3.7 mm of each hole's centre there is only ground copper. Keep wires and solder on the NEXT PANEL pads away from the spacer in the lower right hole.
- The smallest free gap between the boards is 7.4 mm (3D models, outside the sockets).

![Stack](renders/sandwich_side.png)

## LED current
R1 = 47k gives 840 / 47k = 17.9 mA peak per LED. All values calculated:

| | GCC 255 | GCC 161 |
|---|---|---|
| Average per LED at full PWM | 1.4 mA | 0.88 mA, like the old tile |
| All 192 LEDs on | about 270 mA | about 170 mA |

- Heat in U1 is about 0.5 W with all LEDs on at GCC 255. Its pad then gets about 50 °C warmer than the room (rough simulation, if the pad is soldered).
- The LEDs run on the tile's 5 V, so the carrier's current sensor still measures them. The 3.3 V regulator feeds only VIO and SDB.

## LED mapping
Column c = 0-23 from the left, row r = 0-7 from the top, seen from the front.

| | SW (cathodes) | CS (anodes) |
|---|---|---|
| Left half, c = 0-11 | c + 1 | r + 9 |
| Right half, c = 12-23 | 24 - c | (r + 4) % 8 + 1 |

| Row r | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| CS, left half | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
| CS, right half | 5 | 6 | 7 | 8 | 1 | 2 | 3 | 4 |

- PWM register (page 1): `(SW - 1) * 16 + (CS - 1)`
- On/off, open and short registers (page 0): byte `(SW - 1) * 2 + (CS > 8)`, bit `(CS - 1) % 8`
- Reference on the board: `D(24 * r + c + 1)`

## Firmware
I2C address **0x50** (7 bit). Use 400 kHz at most: the chip can do 1 MHz, but the carrier's 4.7k pull-ups are too weak for that. With several panels use 100 kHz. The carrier's current sensor stays at 0x40.

Before every page change write 0xC5 to register 0xFE, then the page number to 0xFD.

Start-up (from the 3733B datasheet, Rev. E):

| Step | Page | Register | Value | Meaning |
|---|---|---|---|---|
| 1 | 3 | read 0x11 | | resets all registers. Then select page 3 again: the reset may set the page back to 0 |
| 2 | 3 | 0x0F, 0x10 | 0x07 | 32k pull-up and pull-down against ghosting |
| 3 | 1 | 0x00-0xBF | image | PWM, 0-255 per LED |
| 4 | 0 | 0x00-0x17 | 0xFF | all LEDs enabled |
| 5 | 3 | 0x01 | 0xA1 | GCC 161 = brightness of the old tile |
| 6 | 3 | 0x00 | 0x11 | PWM at 26.7 kHz (above hearing), normal operation |

- If unlit LEDs glow, write 0x01 to registers 0x0F and 0x10 (0.5k), or 0x01 to register 0x00 (PWM at 8.4 kHz, may be audible).
- For each new image write only page 1. Write 0x00 to register 0x01 on page 3 for a dark display.
- **Self-test after soldering:** all LEDs enabled, GCC = 0x01, then register 0x00 on page 3 from 0x11 to 0x15. Wait 4 ms and read page 0: 0x18-0x2F shows open LEDs, 0x30-0x47 shorted ones. Clear the bit (0x11) before the next test.

## More panels
- Join four pads on the back: GND, 5V, SDA and SCL of NEXT PANEL to the same names on PREV PANEL of the next tile. Only the first tile gets a carrier.
- Every tile needs its own address. Close **one** jumper on the back, or none:

| Jumper | none | JP1 | JP2 | JP3 |
|---|---|---|---|---|
| Address | 0x50 | 0x51 | 0x52 | 0x53 |

- **0x51 is also the address of the old clock chip**, and the current firmware writes to it (`src/Rtc.cpp`). Remove that code before you use JP1.
- Joined panels touch at the tips of the teeth without a gap, as on the old tile. Milling rounds the inner corners, so the tips may need light filing.
- Solder wires and jumpers before plugging in the carrier, it covers them.
- The carrier's current sensor clips at 819 mA. That is just enough for 3 panels with all LEDs on at GCC 255.

## Effects on the carrier
Nothing has to change. Its level shifter (U4, R11-R13, R16, R17, C9) has no job with this tile and can be left unfitted.

## Checked
- ERC: 0 errors, 0 warnings. DRC with schematic comparison: 0 violations, 0 open connections.
- Old tile against the new one: LED pads identical, zig-zag corners identical, two joined panels touch at the teeth without overlapping.
- Carrier against tile: all 12 socket pins and both shared holes meet.
- Around all four holes: no copper other than ground within 3.7 mm of the centre.
- CPL: pins of U1, U2 and all LEDs land on their pads with the pin positions of LCSC's footprints.
- 192 different SW/CS pairs, traced from each LED pad to the pins of U1.

## Not tested, or assumed
- **No hardware was built.** Brightness, heat, ghosting, soldering and Wi-Fi range are untested.
- Heat was calculated for LEDs of about 3 V. The simulation was rough and is not in this folder.
- Paste covers 85 % of U1's thermal pad. The 16 vias in the pad can still draw solder away, so part of it may stay unsoldered. U1 then runs hotter, but its ground pins still connect it.
- Some capacitors are far from U1's supply pins, because all parts are on the front: about 3 mm for pins 29, 37 and 38, but 9 mm of copper for pin 20 and 10 mm for pin 39. The datasheet wants them close.
- SDA and SCL run between the LEDs to the pads at the left edge. If the bus has errors with several panels, use a lower I2C speed.
- The body height in the 3D model of U1 comes from a similar TQFP-48.
