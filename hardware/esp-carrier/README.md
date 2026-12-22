# MarVin2 ESP Carrier, rev 1.6 (KiCad 9)

This is a 2-layer, 1.6 mm board (80 x 33.5 mm) that carries an ESP-12F.
It plugs into the MarVin2 LED tile's IN and OUT 2x3 sockets, so the two boards form a sandwich.
The whole board, every part included, stays at least 0.5 mm inside the tile's outline.

## Changes from rev 1.5
- **SMD parts are on the top side for the hot plate**, except SW1, SW2 and D2, which you solder on the back with hot air. See "Assembly: hot plate, then hot air" below.
- **Temperature sensor (U3)** moved from the back to the top, next to its capacitor C10. It now sits between the two boards, so it **reads warmer than the room** (see "Temperature sensor").
- **R3** (power LED resistor) moved to the top.
- **D2** (power LED) is now a green **0805** (C2297) next to the 5 V input, still on the back. The old 0603 part (C72043) was out of stock. "K" on the silkscreen marks the cathode side.
- SW1 (RST) and SW2 (FLASH) are unchanged.
- **Silkscreen fix:** every top-side part now has its label. A script error had left several of them out of earlier revisions.

## Changes from rev 1.4
- **Tile current sensing:**
  - U5 (INA226) measures the LED tile's supply current across R20 (0.1 ohm, 1 %, 1206). C11 (100 nF) decouples it.
  - It shares the RTC's I2C bus (GPIO4 SDA, GPIO5 SCL) at address 0x40. The RTC is at 0x51.
  - See "Tile current sensing and LED scan" below.
- **New net `TILE_5V`:** J1 pin 1 and J2 pin 1 now sit behind R20. The ESP, regulator, LM339, its pull-ups and the power LED stay on +5V, so they aren't measured.
  - The tile joins J1 pin 1 and J2 pin 1, so a wire from +5V to either one bypasses R20.
- **5 V routing:** the LM339's supply now runs along the bottom edge of the board, because the old track was part of the tile feed. SDA, SCL and 3.3 V only gained branches to U5, and every other signal is routed as in rev 1.4.
- **Generator:** it runs in Docker through `generator/build.sh` (see "Rebuilding").

## Changes from rev 1.3
- **Temperature sensor:**
  - U3 is a DS18B20Z (your own SO-8 parts) on the back side, near the top edge.
  - It sits about 20 mm from the regulator and 15 mm from the ESP, so it reads room air rather than board heat.
  - There is no ground pour around it, which keeps the board's heat from reaching it through the copper.
- **1-Wire wiring:**
  - DQ goes to GPIO2. GPIO12 isn't usable here because the firmware's hardware SPI claims it as MISO.
  - R9 changes from 10k to 4.7k. It now serves as both the 1-Wire pull-up and the GPIO2 boot pull-up.
  - C10 (100 nF) is next to it on the top side.
- U3 pinout (SO-8): 3 VDD, 4 DQ, 5 GND; 1, 2, 6, 7 and 8 are not connected.
- The ESP-12F's blue LED is also on GPIO2, so it blinks briefly during each reading. It faces the tile, so you won't see it.
- The router setup now keeps tracks 0.3 mm from the board edge, and generator/route.ses saves the final routing.
- **Back-side pin labels (silkscreen only):**
  - The TILE IN and TILE OUT tables now have one row per header row, level with its pins, laid out as name, pin number, pin number, name (for example "+5V 1 2 LOAD").
  - The J5 (light sensor) and J3 (USB-C module) labels sit in one line, each centred on its own pin.
  - Two GND stitching vias under the light-sensor header were dropped, because stitching vias now stay out of back-side part courtyards too. Signal routing is unchanged.
  - Before and after: renders/review/silk_before_after.png.

## Changes from rev 1.2 (fixes from the independent review, see REVIEW_rev1.2.md)
- **D1 rotation in the CPL:** fixed from 270 to 90. The old file would probably have had JLC place the SS34 backwards.
  - The SOT-223 still gets +180.
  - Still confirm in JLC's placement preview that D1's cathode band is at the +5V/U2 end.
- **LM339N without a socket:**
  - U4 now uses a plain DIP-14 footprint and must be soldered directly.
  - A socketed DIP would hit the tile's first MAX7221, which sits right behind it.
  - Soldered directly, it is about 5 mm tall, which leaves more than 3 mm of clearance.
- **Buttons and power LED moved to the back side**, so you can reach and see them once the boards are stacked. Solder them by hand: SW1 RST, SW2 FLASH, D2, R3.
- **Brighter power LED:** D2 is now fed from 5 V through 1k, about 2 mA. Before, it got about 0.3 mA from 3.3 V.
- **Antenna clearance:**
  - There is no copper pour within about 5 mm of the antenna notch, on either layer.
  - J5 (the LDR wires) moved back to the far corner, about 11 mm from the antenna.
  - A track still runs about 2 mm below the antenna area. It sits under the module's metal can, not under the antenna.
  - The tile's own ground plane is still 11 mm in front of the antenna. Test Wi-Fi range with the boards stacked.
- **Edges:** the left, right and bottom edges now sit 0.5 mm inside the tile. Rev 1.2 was flush with the tile at its bottom edge and at the inner corners of its zig-zag right edge.
- **Wider power tracks:** +5V is 0.8 mm, and the USB 5 V path (J3 to F1 to D1) is 1.0 mm.
- **Larger silkscreen:** the J4/J5 pin labels and the new back-side labels are 1.0 mm tall.
- Leftover USB netclasses are removed.

## Changes from rev 1.1
- Every resistor and capacitor is now **1206**, so it's easy to solder by hand. The LED stays 0603.
- **Light sensor input:**
  - J5 becomes "LIGHT SENSOR / EXP" with pins 1 3V3, 2 LDR, 3 GPIO12, 4 GND.
  - Plug the LDR into pins 1 and 2.
  - R18 (27k) and R19 (10k) divide the signal into A0, so it stays at or below about 0.9 V. A0 = 3.3 V x 10k / (R_LDR + 37k).
- Silkscreen fixes: "TILE IN" no longer runs over an LM339 pad, and J1 now has its label.
- Only R18 (27k, C17943) is an "Extended" part at JLC. All the other R/C are Basic.

## Changes from rev 1.0
- The 74AHCT125 is replaced by an **LM339N (DIP-14)** comparator level shifter. These are your own parts, hand-soldered.
- The CH340C, the USB-C connector, the ESD part and the DTR/RTS auto-reset transistors are removed.
- J3 is now a **1x7 female socket** for the external CH9102F USB-C module. The module has its own auto-reset.
- Nothing extends past the tile any more. The USB-C overhang is gone.

## Level shifter (LM339N)
- Each 3.3 V signal goes to IN+. It is compared with a 1.65 V reference on IN-, made by a 10k/10k divider from 3.3 V.
- The outputs are open-collector, each with a 1k pull-up to 5 V. They are non-inverting and swing 0 to 5 V.
- LOAD = GPIO16, DIN = GPIO13, CLK = GPIO14. These match `include/config.h`.
- Edges take about 1 us. That is fine for the firmware's 100 kHz SPI clock. Keep `SPI_HZ` at 200 kHz or less.
- Unused comparator: IN+ to GND, IN- to Vref, output left open.

## USB-C module (J3, 1x7, on the back side)

| J3 pin | Module pin | Carrier net |
|---|---|---|
| 1 | GND | GND |
| 2 | GO | GPIO0 |
| 3 | EN | ESP EN |
| 4 | TXD | ESP RX |
| 5 | RXD | ESP TX |
| 6 | 3.3V | not connected (the carrier has its own AMS1117) |
| 7 | 5V | 2 A polyfuse -> SS34 -> +5 V |

- The module stands at a right angle to the carrier, with its USB-C pointing away from the display (see `renders/sandwich_*.png`). That needs about 35 mm of depth behind the display.
- Set the module's I/O voltage to 3.3 V.

## Temperature sensor (U3)
- U3 is a 1-Wire DS18B20 on GPIO2, used with the OneWire and DallasTemperature libraries.
- 12-bit conversions take 750 ms, so read it every few seconds rather than continuously.
- It sits on the top side, in the gap between the boards, and the tile's third MAX7221 is below it. Expect it to read above room temperature, and more so while the display is bright. This hasn't been measured.
- To correct it, compare it with a thermometer after about an hour at your usual brightness and subtract the difference in the firmware. The difference changes with brightness, so one fixed offset is only approximate.
- There is still no ground pour around it, and its tracks are thin, to keep the board's heat away.

## Tile current sensing and LED scan (U5, R20)

**What it can find:** dead (open) LEDs, because their current is missing. The MAX7221 regulates the segment current, so an LED that is **dim, leaky or shorted still draws the normal current and looks fine** in this scan. Use the dimming checks below for those.

| | Value |
|---|---|
| Resolution | 25 uA per bit (2.5 uV across 0.1 ohm) |
| Full scale | 819 mA |
| Drop across R20 | 19 mV at 190 mA, 0.1 V at 1 A |
| One LED, intensity 15 | about 0.88 mA average, or 35 counts, if the tile's R1–R3 are 74k |
| All 192 LEDs, intensity 15 | about 190 mA if R1–R3 are 74k |

These currents are calculated, not measured.

**First test: which R1–R3 does the tile have?** Turn all LEDs on at intensity 15, on a 2 A supply. About 190 mA means 74k. A reading stuck at 819 mA means the sensor is clipped and the resistors are nearer 10k. The single-LED scan still works then, at several mA per LED.

### Scan procedure
1. Wait about 5 minutes after power-up, so the RTC's supercap has finished charging through the tile's 5 V.
2. Stop the normal display updates. Set intensity 15 and keep the scan limit at all 8 digits, because the MAX7221 allows less segment current when it scans 3 digits or fewer.
3. Write 0x4739 to register 0x00. This starts one shunt-only measurement: 64 averages of 8.244 ms, about 0.53 s.
4. Wait until bit 3 (CVRF) of register 0x06 is set, then read register 0x01 (signed, 25 uA per bit).
5. Read with all LEDs off, then LED 1 on, all off, LED 2 on, and so on, ending with all off. Start each measurement only after the display has been updated.
6. For each LED, take its reading minus the mean of the two "off" readings around it. This removes the MAX7221s' own supply current and slow drift.
7. Compare each LED with the median of all 192. Below half the median, treat it as open and measure it again. Save the first good scan as a baseline.

A full scan takes 385 readings, about 3.5 minutes. In a simulation with sensor noise and the MAX7221's 500–1300 Hz scan rate, a 74k tile read 0.85–0.90 mA per good LED, so an open LED (near 0) stands out clearly. This hasn't been tried on hardware.

If the current is normal but the LED looks dark, it is probably shorted.

### Finding dim LEDs
- **Phone photo (simplest):** turn all LEDs on at one fixed intensity and take a photo in a dark room, from the same spot each time. Lock focus and exposure, avoid overexposure, and use 1/25 s or slower so the display's scanning doesn't show as bands. Dim LEDs stand out from their neighbours, and photos can be compared over time.
- **Light sensor (automatic, no new parts):** hold the J5 LDR at a fixed spot facing the display in the dark. Light one LED at a time, read A0, and compare it with a saved baseline from the same setup. Each LED needs its own baseline, because its distance to the sensor differs. Far LEDs may need the sensor moved.

### What the firmware needs (not written yet)
- An INA226 driver on the existing `Wire` bus, about 3 registers (0x00, 0x01, 0x06).
- A scan mode that pauses the clock display, uses `setPixel`, `flush` and `setIntensity(15)`, and restores the saved brightness at the end.
- Polling the ready bit instead of a 0.5 s `delay()`, so Wi-Fi and the web page keep working.
- A baseline of 192 values in flash, and a way to start the scan and show the result.

## Light sensor (J5)
- Connect any common LDR (for example GL5528) between J5 pin 1 (3V3) and pin 2 (LDR), on short wires so it can see the room.
- `analogRead(A0)` reads about 1023 x V/1.0 V:
  - about 900 in bright light
  - about 700 in a lit room (LDR ~10k)
  - close to 0 in the dark
- GPIO12 stays free on pin 3.

## Mechanics
- The header positions come from `LED_module/MarVin2_LED.brd`: IN pin 1 is at (7.246, 57.5) and OUT pin 1 at (70.246, 57.5).
- The custom footprint `MarVin2:Tile_Header_2x03_Mirrored` mates pin N on the carrier with pin N on the tile.
- With the tile's 8.5 mm sockets, the boards sit about 11 mm apart.
- The tallest part on the side facing the tile is the DIP-14, about 5 mm when soldered directly.
  - The tile's MAX7221s on that side are up to 2.65 mm tall.
  - **Do not use a socket.** It would add about 3–4 mm and hit IC1.
- The new parts U5, R20 and C11 are on the side facing the tile. They are lower than the ESP module and the DIP-14, and about 19 mm or more from the antenna notch.
- On the back side: J3, J4 (5V IN), J5 (LIGHT SENSOR / EXP), and the SMD parts SW1 (RST), SW2 (FLASH) and D2 (power LED).

## Assembly: hot plate, then hot air
1. Order the PCB with a **top-side stencil** (0.1–0.12 mm). The back has only three SMD parts, so put paste on their pads by hand.
2. **Top, hot plate:** print the paste and place 32 SMD parts: the ones in `fab/JLCPCB_BOM.csv` plus your own U3 (DS18B20Z). Every part has its label on the board, and `fab/assembly_top.pdf` shows them with their values.
   - Check the direction of U1, U2, U3, U5 (pin 1 at the small triangle) and D1 (cathode band toward U5).
   - Do this before fitting anything on the back, because the board has to lie flat.
3. Check U5 with a magnifier for solder bridges. Its pins are only 0.5 mm apart.
4. **Back, hot air:** solder SW1, SW2 and D2 **before the through-hole headers**, so the air can't melt their plastic.
   - D2's cathode (green corner mark on the LED) goes to the pad marked "K".
   - Support the board by its edges, use low airflow and stop once the solder flows. Soldered parts sit on the other side: U5 and C11 behind SW2, R19 behind SW1, and R3 next to D2.
5. **By hand:** solder the through-hole parts in `fab/hand_solder_parts.csv`:
   - Top side: U4 (LM339N, directly, with **no socket**), J1 and J2.
   - Back side: J3, and J4 and J5 if you want them.

## Ordering at JLCPCB
1. PCB: upload `fab/marvin2_esp_carrier_gerbers_JLCPCB.zip`. Use 2 layers, 1.6 mm.
2. Parts: `fab/JLCPCB_BOM.csv` lists every top-side SMD part except U3 with its LCSC number. The 1206 parts are C17902 10k, C4410 1k, C17936 4.7k, C17943 27k, C188071 0.1 ohm 1 %, C24497 100nF and C12891 22uF. U5 is C49851.
   - Back side, not in that file: SW1 and SW2 are C318884 (TS-1187A), D2 is C2297 (KT-0805G).
   - I checked these numbers on lcsc.com on 2026-12-22, and all of them were in stock.
3. If you want JLC to place the SMD parts instead, also upload `fab/JLCPCB_CPL.csv`. JLC then places 31 parts, all on the top side, and you add U3, SW1, SW2 and D2 yourself. Check part rotation in the placement preview.
   - C49851, C188071 and C17943 are "Extended" parts at JLC, which usually adds a small fee for each.

## Before ordering
- **Wi-Fi:** hold an ESP board about 1 cm behind a lit tile and check `WiFi.RSSI()` at the clock's real location.
- **Placement preview (only if JLC places the parts):** check D1's cathode band (at the +5V/U2 end), U1's antenna (pointing into the notch), U2's tab, and **U5's pin 1**, which must be at the silkscreen triangle next to D1. U5's rotation in the CPL comes from a public JLC rotation table and hasn't been confirmed in JLC's preview.

## Checks
- ERC: 0 errors, 0 warnings.
- DRC with schematic parity: 0 errors. Two cosmetic warnings remain. Both come from the ESP module's own outline crossing the antenna notch.
- R20's sense pads (2 and 3) are joined to its main pads on purpose, inside the custom footprint `MarVin2:R_1206_Shunt_Kelvin`.
- R6, R12, R17 and R18 have their labels between their pads. You can read them while placing parts, but the part covers them afterwards.

## Rebuilding
`generator/` holds the scripts that make the schematic, board, fab files and renders. They run in Docker with KiCad 9.0.9, so nothing is installed on the Mac.
- `generator/build.sh all` rebuilds everything. `sch`, `board`, `fab` and `render` run one step each.
- `design.py` holds the parts and nets, `placement.py` the positions, and `tracks.json` the routing.
- After moving parts, `generator/build.sh route` lets Freerouting fill in whatever `tracks.json` leaves open. It writes a new `tracks.json` to the scratch folder; check it, then copy it to `generator/`.
- Scratch files stay outside the repository, in `$TMPDIR/marvin2-esp-carrier-*`. Set `MARVIN2_TMP` to use another folder.
- `route.ses`, `route.sh`, `reimport.sh`, `mksch.sh` and `full.sh` are the rev 1.4 versions and are no longer used.

## 3D sandwich
`assembly-3d/` holds a board used only for the render. It combines three things:
- the carrier;
- the tile, rebuilt from the Eagle file and exported as `marvin2_tile.step`;
- a simple box model of the USB-C module.

Render it with `generator/build.sh render`, or open it in KiCad's 3D viewer. F1 shows no body because KiCad has no 3D model for it.
