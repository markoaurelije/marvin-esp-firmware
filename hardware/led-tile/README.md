# MarVin2 LED tile, rev 2.3

24 x 8 white 1206 LEDs, driven by one IS31FL3733 over I2C. It replaces the old tile with three MAX7221. Four short wires connect it to the ESP carrier. **It needs carrier rev 2.0 or newer**: older carriers plug into sockets, and this tile has none.

**Status: designed and checked on the computer, never built.** What was not tested is listed at the end.

![Front](renders/tile_front.png)
![Back](renders/tile_back.png)

| | New tile | Old tile |
|---|---|---|
| Size (width x height) | 85.75 x 45.6 mm, with a recess in the top edge | 89.25 x 50 mm |
| SMD parts | all on the front | both sides |
| Mounting | four open slots for 6 mm posts | none |
| Driver | 1x IS31FL3733 (I2C) | 3x MAX7221 (SPI) |
| Clock chip, supercap | none (NTP, or the clock chip on the carrier rev 2.1) | PCF8563, 0.22 F |

**The current firmware can't drive this tile.** It needs a new display driver, see [Firmware](#firmware).

**New in rev 2.3:** the four M3 holes are now open slots. The posts of the case reach through them, see [Mounting](#mounting). The upper right corner is cut off, because only 0.35 mm of board would be left beside the slot there. The pin names of NEXT PANEL moved above their pads.

**Rev 2.2:**
- The sockets IN and OUT are gone, so the boards can sit about 1.5 mm apart. The carrier's wires go to the PREV PANEL pads.
- A recess in the top edge keeps the tile away from the antenna of the ESP module. SW5 to SW12 crossed that area and now run between and below the LEDs.
- C1 is an 0805 instead of a 1206, so no part on the front should be higher than about 1.4 mm.

**Rev 2.1:** the driver changed from the IS31FL3733B (eTQFP-48) to the IS31FL3733-QFLS4-TR (QFN-48).

LEDs, wire pads, I2C address and the LED mapping are the same in all of them.

## Files
- `kicad/`: KiCad 9 project
- `fab/`: Gerbers (`marvin2_led_tile_gerbers_JLCPCB.zip`), BOM, CPL, schematic PDF, assembly drawing, ERC and DRC reports
- `generator/`: scripts that build everything above, `./generator/build.sh all`
- `layouts/`: the layout comparison, layout C was chosen

## Same as the old tile
Compared with the old Eagle file by `generator/check.py`:
- Position, angle (45 degrees) and polarity of all 192 LEDs: anode upper left, cathode lower right.
- 3.5 mm pitch and the zig-zag edges. Panels repeat every 84 mm.

## Changed
- No IN and OUT connectors. Wires go to pads on the back, see [Wires to the carrier](#wires-to-the-carrier).
- The tab at the lower right and its notch at the lower left are gone. New tiles join each other, but a new tile can't sit to the right of an old one.
- No SPI chain. More panels connect over I2C, see [More panels](#more-panels).

## Ordering
- **First print the thread test of the case** (`hardware/case/README.md`) and try the bolts in it. If the plastic threads don't hold, the fallback is a case with nuts, and that one needs rev 2.2 of this tile, with round holes.
- **Board:** 2 layers, 1.6 mm, 1 oz. Smallest features: 0.2 mm tracks, 0.145 mm spacing, vias 0.55 mm with a 0.3 mm hole. JLCPCB lists 0.10 mm tracks and spacing and 0.25/0.15 mm vias (checked 2026-12-22).
- **Surface finish: OSP** (chosen on 2026-12-23). It is flat, as U1's 0.4 mm pitch needs. ENIG (gold) is flat too. JLCPCB calls HASL not flat enough for fine pitch. OSP is a thin coating on bare copper that doesn't keep long: JLCPCB gives about 3 months for an unopened bag. After opening, its pages say anything from 24 hours to about a week (checked 2026-12-27). So open the bag only when you are ready to solder, don't touch the pads, and see step 4 of [Assembly](#assembly).
- **Solder mask:** the gaps between U1's lands are 0.20 mm wide. JLCPCB needs 0.13 mm for a mask bridge in black (0.10 mm in green), checked 2026-12-22. Openings are drawn 1:1. Order the vias **tented** (covered with mask), not plugged. Then none of the vias under U1 is open.
- **Stencil:** order one for the front, **0.10 mm** thick. 0.12 mm is at the limit for U1's narrow openings (area ratio 0.66, 0.10 mm gives 0.79). Keep the openings 1:1 to the paste layer.
- **Driver U1: IS31FL3733-QFLS4-TR**, QFN-48, 6 x 6 mm. LCSC C506251.
  - The IS31FL3733**B**-QFLS4-TR (C5362338) has the same pins and lands, so it fits too. It needs other register values, see [Firmware](#firmware).
  - Don't buy a -TQLS4 (eTQFP-48): it doesn't fit.

LCSC stock on 2026-12-22, C1 on 2026-12-23:

| Ref | Part | LCSC | Per tile | In stock |
|---|---|---|---|---|
| U1 | IS31FL3733-QFLS4-TR | C506251 | 1 | 2,072 |
| D1-D192 | White LED 1206, XL-3216UWC, 20 mA | C965828 | 192 | 202,900 |
| C1 | 22 uF 16 V, 0805, CL21A226MOQNNNE | C98190 | 1 | 1,350,170 |
| C2, C4, C6, C10 | 470 nF, 0805 | C13967 | 4 | 201,840 |
| C3, C5, C7 | 100 nF, 0805 | C28233 | 3 | 965,190 |
| C8, C9 | 1 uF, 0805 | C28323 | 2 | 1,229,290 |
| R1 | 47k 1%, 0805 | C17713 | 1 | 179,700 |
| R2, R3 | 100k, 0805 | C149504 | 2 | 1,675,600 |
| U2 | XC6206P332MR-G, 3.3 V, SOT-23 | C5446 | 1 | 692,615 |

By hand: only the four wires, for example from LCSC C5221411, see [Wires to the carrier](#wires-to-the-carrier). Samsung marks C1 as "not recommended for new designs". Any 22 uF, 0805, 10 V or more fits.

The CPL rotations of U1, U2 and the LEDs match LCSC's own footprints (checked 2026-12-22). JLCPCB's preview was not tried: look at pin 1 of U1 and the LED polarity there if they assemble the board.

## Assembly
1. Open the bag with the boards only now. Print paste with the 0.10 mm stencil and place all front parts. `fab/assembly_front.pdf` shows every reference and value.
   - LEDs: cathode to the lower right, where the bar of the small symbol on the board is. The XL-3216UWC has two green marks on top at the cathode end (datasheet p. 8). Other makers mark it differently.
   - U1: pin 1 is at the lower right. The triangle beside the chip points at it. The white corners on the board show where the body goes.
   - Check the paste on U1's lands with a magnifier before placing it. If it touches between lands, wipe it off and print again.
2. Solder on the hot plate. U1 allows 260 °C at most and wants 60-150 s above 217 °C (lead-free paste). The LEDs want less: 240 ± 5 °C for 6 s at the peak, and at most two passes (datasheet p. 11).
   - The LEDs take up moisture. Solder them within 168 hours after opening their bag, and keep them below 30 °C and 40 % humidity until then. If they were open for longer, or their bag wasn't sealed, bake them for 24 hours at 60 °C first (datasheet p. 13).
   - U1 pulls itself straight when the solder melts. If it doesn't, nudge it gently with tweezers while the solder is liquid.
3. Check U1 for bridges with a magnifier. 0.3 mm of each land is visible outside the body: remove bridges there with flux and a fine iron. Joints under the body can't be seen, so run the self-test in [Firmware](#firmware). Removing U1 needs hot air.
4. The hot plate also destroys the OSP coating of the bare pads on the back. Solder the wires and jumpers soon after it, with fresh flux. If that has to wait, tin the PREV PANEL pads thinly right away.
   - **Leave the NEXT PANEL pads bare and flat**, unless you wire a next panel there. One of the plastic rings between the boards lies on 5V and SDA, so solder on them would tilt the tile.
5. Check that 5 V and GND are not shorted.
6. Close an address jumper or solder the wires to a next panel now, if you need them. The carrier covers both places later.
7. Wire the tile to the carrier and test both **outside the case**, see [Wires to the carrier](#wires-to-the-carrier).
8. Only then put both boards into the case, see [Mounting](#mounting).

## Wires to the carrier
Four short wires go from the PREV PANEL pads on the back to the pads with the same names on the carrier:

| Pad | GND | 5V | SDA | SCL |
|---|---|---|---|---|
| x (mm, see below) | 103.60 | 106.14 | 108.68 | 111.22 |

- All pads are at y = 130.05. The carrier has a cut-out there, so you can reach them from behind while the boards lie on each other. The names above the pads stay visible in it.
- The carrier's pads sit exactly opposite, at the same x. Each wire runs straight, none cross.
- Use 28 AWG for all four, at most 1.2 mm thick with insulation. LCSC C5221411 is a cable with six colours, 200 mm long: cut off the plug.
- 5 V and GND enter the tile only here: about 0.3 A for one tile, up to 0.8 A with three.
- The I2C pull-ups are on the carrier.

**Order:** the bolts only hold in the posts of the case, so solder and test before the boards go in. Otherwise you would solder inside the plastic shell.
1. Solder the six wires of the USB module to J3 on the carrier. Cut their ends flush on the side that faces the tile, you can't reach it later.
2. Lay both boards on each other with the four plastic rings between them, upper and lower edges flush. Hold them with clothes pegs.
3. Solder the four wires through the cut-out, about 12 mm long. Then you can still open the boards a little.
4. **Before the first power-up, check 5V, GND, SDA and SCL with a meter:** each one must connect to the same name on the carrier, and none may be shorted to another.
5. Test both boards, with all LEDs on.
6. Only then put them into the case.

`hardware/case/README.md` has the full order, with the USB module and the capacitor.

## Mounting
Coordinates are those of the KiCad file, in mm: x to the right, y down, seen from the front.

- **Slots:** four, 6.5 mm wide. Their round ends sit at x 112.8 and 180.3, y 96.9 and 136.2, right in front of the carrier's 3.2 mm holes. The upper two are open to the top, the lower two to the bottom.
- **How it holds:** the front of the case has four plastic posts, 6 mm thick, with M3 threads. They reach through the slots. After soldering and testing, M3 x 5 bolts go from behind through the carrier into the posts and press carrier, rings and tile together. **Not longer:** longer bolts can push through the front of the case.
- **Distance:** about 1.5 mm between the boards. The carrier's parts face away from the tile. The back of the tile has no parts, so keep solder on jumpers and pads lower than 0.5 mm.
- **Recess:** x 120.9 to 164.9, from the top edge down to y = 100.0. The antenna of the ESP module sits behind it.
  Milling rounds its inner corners a little.
- **Rings:** one around each post, between the boards, 6.4 mm inside and 9 mm outside. `hardware/case/README.md` gives their thickness. They must be **plastic**: the lower right one lies on the bare 5V and SDA pads of NEXT PANEL, metal would short them. No solder on these two pads, unless a next panel is wired there.
- Copper other than ground stays at least 0.45 mm away from the slots, ground 0.3 mm.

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
| 1 | 0 | read 0x11 | | resets all registers. The register belongs to page 3, but the datasheet wants page 0 selected to read it (p. 9) |
| 2 | 3 | 0x0F, 0x10 | 0x07 | 32k pull-up and pull-down against ghosting |
| 3 | 1 | 0x00-0xBF | image | PWM, 0-255 per LED |
| 4 | 0 | 0x00-0x17 | 0xFF | all LEDs enabled |
| 5 | 3 | 0x01 | 0xA1 | GCC 161 = brightness of the old tile |
| 6 | 3 | 0x00 | 0x01 | normal operation |

- Step 1 was not tried on a real chip. Steps 2 to 6 set every register the display needs, so it starts correctly even if the reset does nothing.
- **Limit the brightness in a closed case:** stay at GCC 161 or lower until you have measured how warm it gets. PLA gets soft at about 55 to 60 °C.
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
- Solder the NEXT PANEL wires and the jumpers before you lay the carrier on the tile, it covers them. There are only about 1.5 mm between the boards: use thin wire, keep the joints flat and lead the wires out over the nearest side edge. The lower right ring between the boards lies on the 5V and SDA pads there, so with a next panel it needs a gap for these two joints.
- The carrier's current sensor clips at 819 mA. That is just enough for 3 panels with all LEDs on at GCC 255.

## Checked
- ERC: 0 errors, 0 warnings. DRC with schematic comparison: 0 violations, 0 open connections.
- Old tile against the new one: LED pads identical, zig-zag corners identical, two joined panels touch at the teeth without overlapping.
- Interface to the carrier (rev 2.0 and 2.1) and to the case: wire pads, slots and recess are at the agreed places. No strip of board is narrower than 1.5 mm. No part on the back. Copper stays 0.3 mm away from the recess.
- Resistance of the supply from the wire pads (calculated from the copper shapes): about 14 mOhm to U1 on 5 V and 6 mOhm on GND, 68 and 10 mOhm to the NEXT PANEL pads.
- The connections rebuilt from the final Gerber files: no short, no open, all 192 LEDs on the right pins.
- Around all four slots: ground copper at least 0.3 mm away, other copper at least 0.45 mm.
- CPL: pins of U1, U2 and all LEDs land on their pads with the pin positions of LCSC's footprints.
- 192 different SW/CS pairs, traced from each LED pad to the pins of U1. Its supply, ground, bus and setting pins match the pin table of the datasheet.
- The nine vias under U1 are covered by solder mask.

## Not tested, or assumed
- **No hardware was built.** Brightness, heat, ghosting, soldering and Wi-Fi range are untested.
- Heat was calculated for LEDs of about 3 V. The simulation was rough and is not in this folder.
- **Soldering U1 by hand** is the biggest risk: 0.4 mm pitch and joints you can't see. Its thermal pad has four openings, with paste on 70 % of each. The vias sit between them under solder mask, so they can't draw solder away.
- Some capacitors are not right at U1's supply pins, because all parts are on the front. Copper length: about 2 mm for pins 29, 37 and 38, 6 mm for pin 39 and 7 mm for pin 20. The datasheet wants them close.
- The recess follows the usual rule to keep copper and board away from the antenna. How much range it gains was not simulated or measured.
- SDA and SCL run between the LEDs from the pads at the left edge to U1, about 10 cm. If the bus has errors with several panels, use a lower I2C speed.
- The 3D model of U1 is a similar QFN-48, not the exact part.
