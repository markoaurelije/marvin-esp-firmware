# Independent review: ESP carrier rev 1.2 (2026-12-12)

A separate reviewer checked the design without seeing my reasoning. I then re-checked the main findings against the source files.

No net, pin-swap or mirroring errors were found. The ESP straps, the LM339 shifter, the header mating with the tile (pin for pin, 63.000 mm apart), the LDR divider (A0 peaks at 0.89 V) and the BOM/CPL consistency all check out. ERC and DRC were reproduced with 0 errors.

## Fix before ordering
1. **D1 (SS34) placement rotation is probably wrong.**
   - Our CPL adds +180° to D_SMA parts, which gives 270°.
   - A JLC footprint-matching tool's reference data uses 0° correction for D_SMA diodes (C2480, C2836396). It also confirms our +180° for the SOT-223 AMS1117 (C6186).
   - A reversed D1 means no power from USB, and J4 could back-power the PC's USB port.
   - Fix: use 90° for D1, then confirm in JLC's placement preview that the cathode band is at the +5V/U2 end. Check U1, U2 and D2 in the preview as well.
2. **A socketed LM339 may hit the tile's MAX7221 (IC1).**
   - Checked against the Eagle board: IC1 sits at carrier X 110.4–121.8, Y 131.5–147.1, on the tile side facing the carrier. It overlaps U4 by about 6 x 11 mm.
   - The boards are 11 mm apart. A socketed DIP stands about 8–9.5 mm tall and the SO-24W about 2.4–2.65 mm, so there is essentially no margin.
   - Soldered directly, the LM339 is at most 5.1 mm tall, leaving more than 3 mm of clearance.
   - Fix: don't use a socket (the README currently recommends one), or move U4.
3. **Wi-Fi antenna.**
   - The tile has solid GND pours on both layers across the whole board, including 11 mm in front of the ESP antenna. Confirmed in the Eagle file.
   - On the carrier, the GND pour comes within 0.5–1.4 mm of the antenna on both sides, a +3V3 trace runs along the antenna's lower edge, and J5 (with the LDR wires) sits 5–7 mm away.
   - Fix: pull the pours back 3–5 mm, reroute the 3V3 trace, and move J5.
   - Test: before ordering, check RSSI with an ESP board held about 1 cm behind a tile.

## Worth fixing
- **Buttons and LED face the tile.** SW1/SW2 and D2 are on the side facing the tile, so you can't reach or see them. The module's auto-reset covers flashing.
- **D2 is too dim.** It is an InGaN green LED (Vf about 3 V) running from 3.3 V through 1k, which gives only about 0.2–0.5 mA. Feed it from 5 V.
- **Edges too tight.**
  - The right edge (X=184) exactly touches the inner corners of the tile's sawtooth edge.
  - The left edge is only 0.25 mm inside the tile.
  - Pull both in 0.5 mm to allow for the fab's outline tolerance.
- **Thin 5 V tracks.** They are 0.5–0.6 mm wide, which is fine at 1 A but marginal at the fuse's 2 A. There is room for 1 mm.
- **Small silkscreen text.** It is 0.8 mm, below JLC's 1.0 mm guideline. That includes the J3/J4/J5 pin labels, which matter for polarity.

## Notes (no change proposed now)
- **J4 is unprotected.** It has no fuse or reverse protection and is an unkeyed 2-pin header, so a reversed plug kills the board. Mark it clearly or use a keyed connector.
- **J3 can be plugged in backwards.** Doing so shorts USB VBUS. A blocked socket position works as a key.
- **3.3 V headroom on USB power is tight.** The SS34, fuse and cable leave the AMS1117 only about 1 V of headroom, so 3V3 sits around 3.0–3.3 V. A lower-dropout regulator would add margin.
- **The tile's J_RTC jumper.** If it is bridged to DOUT instead of SDA, the MAX7221's 5 V output drives GPIO4. A 1k series resistor would guard against this. Your tile is bridged for the RTC.
- **No mounting holes.** The USB cable levers on the headers.
- **Firmware has no `analogRead` yet,** so the light sensor does nothing until that is added.
- **Housekeeping:**
  - The schematic labels overlap in places.
  - `design.py` keeps stale PCB coordinates; `placement.py` is the file actually used.
  - Leftover USB netclasses remain.

## Could not verify
- JLC's own footprint orientation for C8678 and C72043. The JLC preview decides this.
- The tile's socket height (8.5 mm is assumed).
- The USB module's header type and its I/O voltage jumper.
- Real RF performance.
