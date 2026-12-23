# MarVin2 LED tile, rev 2.1

24 x 8 white 1206 LEDs, driven by one IS31FL3733 over I2C. It replaces the old tile with three MAX7221. The ESP carrier rev 1.7 plugs into the back, unchanged.

**Status: designed and checked on the computer, never built.** What was not tested is listed at the end.

![Front](renders/tile_front.png)
![Back](renders/tile_back.png)

| | New tile | Old tile |
|---|---|---|
| Size (width x height) | 85.75 x 45.6 mm | 89.25 x 50 mm |
| SMD parts | all on the front | both sides |
| M3 holes | 4 | none |
| Driver | 1x IS31FL3733 (I2C) | 3x MAX7221 (SPI) |
| Clock chip, supercap | none (the firmware uses NTP) | PCF8563, 0.22 F |

**The current firmware can't drive this tile.** It needs a new display driver, see [Firmware](#firmware).

**New in rev 2.1:** the driver is the IS31FL3733-QFLS4-TR (QFN-48), because LCSC had it in stock. Rev 2.0 used the IS31FL3733B in eTQFP-48. Only the area around the chip changed. LEDs, outline, holes, sockets, wire pads and the LED mapping are the same.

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
- **Surface finish:** ENIG (gold) is better than HASL here. U1 has 0.4 mm pitch, and JLCPCB calls HASL not flat enough for fine pitch. HASL can work, but expect more bridges.
- **Solder mask:** the gaps between U1's lands are 0.20 mm wide. JLCPCB needs 0.13 mm for a mask bridge in black (0.10 mm in green), checked 2026-12-22. Openings are drawn 1:1. Order the vias **tented** (covered with mask), so none of the vias under U1 is open.
- **Stencil:** order one for the front, **0.10 mm** thick. 0.12 mm is at the limit for U1's narrow openings (area ratio 0.66, 0.10 mm gives 0.79). Keep the openings 1:1 to the paste layer.
- **Driver U1: IS31FL3733-QFLS4-TR**, QFN-48, 6 x 6 mm. LCSC C506251.
  - The IS31FL3733**B**-QFLS4-TR (C5362338) has the same pins and lands, so it fits too. It needs other register values, see [Firmware](#firmware).
  - Don't buy a -TQLS4 (eTQFP-48): it doesn't fit rev 2.1.

LCSC stock on 2026-12-22:

| Ref | Part | LCSC | Per tile | In stock |
|---|---|---|---|---|
| U1 | IS31FL3733-QFLS4-TR | C506251 | 1 | 2,072 |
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
1. Print paste with the 0.10 mm stencil and place all front parts. `fab/assembly_front.pdf` shows every reference and value.
   - LEDs: cathode to the lower right, where the bar of the small symbol on the board is. Check the cathode mark in the LED's datasheet, it differs between makers.
   - U1: pin 1 is at the lower right, at the triangle. The white corners on the board show where the body goes.
   - Check the paste on U1's lands with a magnifier before placing it. If it touches between lands, wipe it off and print again.
2. Solder on the hot plate. U1 allows 260 °C at most and wants 60-150 s above 217 °C (lead-free paste). Check the LED's own limit, it may be lower.
   - The XL-3216UWC has moisture level 3. Use a freshly opened bag or dry the LEDs first.
   - U1 pulls itself straight when the solder melts. If it doesn't, nudge it gently with tweezers while the solder is liquid.
3. Check U1 for bridges with a magnifier. 0.3 mm of each land is visible outside the body: remove bridges there with flux and a fine iron. Joints under the body can't be seen, so run the self-test in [Firmware](#firmware). Removing U1 needs hot air.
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

Start-up (from the IS31FL3733 datasheet, Rev. G):

| Step | Page | Register | Value | Meaning |
|---|---|---|---|---|
| 1 | 3 | read 0x11 | | resets all registers. Then select page 3 again: the reset may set the page back to 0 |
| 2 | 3 | 0x0F, 0x10 | 0x07 | 32k pull-up and pull-down against ghosting |
| 3 | 1 | 0x00-0xBF | image | PWM, 0-255 per LED |
| 4 | 0 | 0x00-0x17 | 0xFF | all LEDs enabled |
| 5 | 3 | 0x01 | 0xA1 | GCC 161 = brightness of the old tile |
| 6 | 3 | 0x00 | 0x01 | normal operation |

- The PWM rate is fixed: the chip shows the whole matrix about 610 times per second (calculated from the scan times). That is an audible frequency, so the capacitors may hum quietly.
- If unlit LEDs glow, try smaller values in registers 0x0F and 0x10: 0x06 is 16k, 0x05 8k, 0x04 4k, 0x03 2k, 0x02 1k, 0x01 0.5k.
- **Never write other values than 0x00 to 0xE1-0xE3 on page 3.** They are test registers, and the datasheet warns of permanent changes.
- For each new image write only page 1. Write 0x00 to register 0x01 on page 3 for a dark display.
- **Self-test after soldering:** all LEDs enabled, GCC = 0x01, then register 0x00 on page 3 from 0x01 to 0x05. Wait 4 ms and read page 0: 0x18-0x2F shows open LEDs, 0x30-0x47 shorted ones. Clear the bit (0x01) before the next test.

Differences with the 3733**B**, if you ever fit that one:

| | 3733 (this tile) | 3733B |
|---|---|---|
| Register 0x00 on page 3 | bits 3-5 unused, write 0 | bits 3-5 set the PWM rate. 0x11 is the fastest and can't be heard as easily |
| Registers 0x0F and 0x10 | 0.5k to 32k, active only between two rows | other values, some active all the time |
| Test registers 0xE0-0xE3 | documented | not in its datasheet |

Pins, addresses, LED current, PWM and open/short registers are the same.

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
- 192 different SW/CS pairs, traced from each LED pad to the pins of U1. Its supply, ground, bus and setting pins match the pin table of the datasheet.
- The nine vias under U1 are covered by solder mask.

## Not tested, or assumed
- **No hardware was built.** Brightness, heat, ghosting, soldering and Wi-Fi range are untested.
- Heat was calculated for LEDs of about 3 V. The simulation was rough and is not in this folder.
- **Soldering U1 by hand** is the biggest risk: 0.4 mm pitch and joints you can't see. Its thermal pad has four openings, with paste on 70 % of each. The vias sit between them under solder mask, so they can't draw solder away.
- Some capacitors are not right at U1's supply pins, because all parts are on the front. Copper length: about 2 mm for pins 29, 37 and 38, 6 mm for pin 39 and 7 mm for pin 20. The datasheet wants them close.
- SDA and SCL run between the LEDs to the pads at the left edge. If the bus has errors with several panels, use a lower I2C speed.
- The 3D model of U1 is a similar, slightly thinner QFN-48.
