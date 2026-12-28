# MarVin2 ESP Carrier, rev 2.1 (KiCad 9)

This 2-layer, 1.6 mm board (81.1 x 45.6 mm) carries an ESPC3-12 (ESP32-C3, with Bluetooth) or an ESP-12F (ESP8266), and powers the MarVin2 LED tile.

It is made for a thin clock: with the [new LED tile](../led-tile/README.md) (rev 2.3) the boards sit about 1.5 mm apart, joined by four wires and held by four bolts. It still takes the headers for the old tile (MAX7221).

**Status: designed and checked on the computer, never built.**

![Parts side](renders/carrier_parts_side.png)
![Both boards from the back](renders/stack_back.png)

## Changes from rev 2.0
- **Clock chip added:** U6 (RX8111CE) keeps the time during a power cut, also without Wi-Fi. A 1 F capacitor in the foot of the case feeds it. See "Clock chip".
- New parts: U6, C12, C13, R23 and the wire pads J8 and J9.
- C8 is 1 uF instead of 100 nF, so that esptool's auto-reset works reliably. Same size, no change to the board.
- J6 (spare pin) moved up, below the ESP module, to make room for the wires.
- The outline, the holes and all other parts are where they were.

## Changes from rev 1.8
- **Turned around:** all SMD parts, buttons and the power LED are on one side, which faces the back of the clock. The bare side faces the tile. Everything is soldered in one go on the hot plate.
- **12.1 mm taller**, so all four holes line up with the tile's holes.
- **ESP module moved to the top edge.** Its antenna stands 1.4 mm above the board, in front of a recess in the tile.
- **J7, new:** four pads for the wires to the new tile, next to a cut-out that leaves the tile's pads open.
- **IN and OUT (J1, J2) stay** at the same places with the same pins, for the old tile. They go on the bare side.
- **J3** (USB-C module) can take six wires instead of a socket.
- **J5** is now two pads for the light sensor (LDR). It lies in a cut-out of the top edge.
- **J6, new:** three pads with the spare pin: GPIO12 on the ESP-12F, GPIO4 on the ESPC3-12. **J4** (second 5 V input) is gone.
- The electronics are otherwise the same as on rev 1.8.

## What to fit

| | New tile (rev 2.3) | Old tile (MAX7221) |
|---|---|---|
| U4, R11, R12, R13, R16, R17, C9 (level shifter) | leave empty | fit |
| J1, J2 (headers IN and OUT) | leave empty | fit, on the bare side |
| J7 | 4 wires to the tile's PREV PANEL pads | leave empty |
| J3 | 6 wires | socket or wires |
| J8, J9 | 2 wires to the 1 F capacitor | the same |
| Distance between the boards | about 1.5 mm | about 11 mm |

- The parts files leave out what only the old tile needs. That is in `fab/old_tile_parts.csv`.
- With the new tile, **nothing on the bare side may stick out more than 0.5 mm.** Cut the wire ends at J3 flush.
- The old tile has no recess, so it covers the antenna, as it did with rev 1.8.

## Which module to fit

| | Clock only | With Xiaomi sensors |
|---|---|---|
| U1 | ESP-12F (C82891) | ESPC3-12-N4 (C19949072) |
| Strap resistor | R10 | R21 |
| Leave empty | **R21** | **R10** |
| Parts and placement files | `JLCPCB_BOM.csv`, `JLCPCB_CPL.csv` | `JLCPCB_BOM_ESP32.csv`, `JLCPCB_CPL_ESP32.csv` |

All other parts are the same. With the wrong resistor, or both, the module may not start or may refuse to flash over serial.

| U1 pad | Signal | ESP8266 | ESP32-C3 |
|---|---|---|---|
| 1 | not used | RST | GPIO0 |
| 2 | Light sensor (analog) | A0 | GPIO1 |
| 3 | EN, reset button | EN | EN |
| 4 | LOAD (old tile) | GPIO16 | GPIO2 |
| 5 | CLK (old tile) | GPIO14 | GPIO3 |
| 6 | Spare, J6 pin 2 | GPIO12 | GPIO4 |
| 7 | DIN (old tile) | GPIO13 | GPIO5 |
| 16 | Boot strap (R10 or R21) | GPIO15 | GPIO8 |
| 17 | Temperature sensor U3 | GPIO2 | GPIO10 |
| 18 | FLASH button, GO | GPIO0 | GPIO9 |
| 19 | SDA | GPIO4 | GPIO18 |
| 20 | SCL | GPIO5 | GPIO19 |
| 21 / 22 | RX / TX | RX / TX | GPIO20 / GPIO21 |

### What the ESP32-C3 firmware needs (not written yet)
- The current firmware is ESP8266 only. The C3 needs its own PlatformIO environment, the pin numbers above, and the ESP32 versions of the Wi-Fi, web server, mDNS and update libraries.
- **The new tile needs its own display driver** (IS31FL3733 over I2C), see its [README](../led-tile/README.md#firmware). LOAD, DIN and CLK are only for the old tile.
- GPIO18 and GPIO19 are the C3's USB pins. Here they are the I2C bus, so keep USB CDC off and use the UART (J3) for flashing and the serial monitor.
- The light sensor reads differently: the C3's ADC is 12-bit and covers more than 1 V, so its brightness limits need new values.
- Listening to the sensors needs a Bluetooth LE scan (for example with NimBLE-Arduino). No pairing is needed.
- **Xiaomi LYWSD03MMC:** its original firmware encrypts the readings, so you need its key ("bindkey"). With the free pvvx firmware on the sensor, it can send them unencrypted.
- Wi-Fi and Bluetooth share one antenna and need more flash, so the partition table must leave room for web updates (4 MB total).

## Wires to the new tile (J7)

| J7 pin | Signal | Tile pad |
|---|---|---|
| 1 | SCL | SCL |
| 2 | SDA | SDA |
| 3 | 5V (measured by U5) | 5V |
| 4 | GND | GND |

Each J7 pad sits exactly above its tile pad, so the four wires run straight and none cross. **Solder them before the boards go into the case.** The bolts only hold in the case's posts, so bolting first would mean soldering inside the plastic. The case's README has the full order.
1. Solder the six wires at J3 first and cut them flush on the bare side. That side is covered afterwards.
2. Lay both boards together with the four plastic rings between them, edges flush, and hold them with two clothes pegs.
3. Solder the four wires through the cut-out, about 12 mm long, so that the boards can still be opened a little. Use fresh flux: the tile's pads have been on the hot plate without solder paste.
4. **Check with a meter before the first power-up:** no short between 5V, GND, SDA and SCL, and each J7 pad connects to the same name on the tile. 5 V on SDA can destroy the LED driver.
5. Don't scratch the solder mask next to the tile's pads. There are vias of the LED lines about 1 mm above them.

The tile's I2C address is 0x50, U5's is 0x40, U6's is 0x32. For all twelve wires in the clock use 28 AWG, at most 1.2 mm thick outside, because there is little room behind the board. A ready cable with six colours, 20 cm long, is C5221411 at LCSC: cut the plug off. One is enough for a clock.

## Clock chip (U6, J8, J9)
U6 keeps the time while the power is off. The LEDs and the ESP are off then. The crystal is built in.

| | Value |
|---|---|
| Backup current of U6 | 0.11 uA typical, 0.45 uA at most (datasheet) |
| Keeps the time down to | 1.1 V |
| Running time on the 1 F capacitor | about 1 to 2 weeks (estimated: the capacitor's own leakage decides, and its datasheet gives no figure) |
| Charging time | about 1 to 2 hours through R23 (calculated) |
| Accuracy | +/-23 ppm, about 1 minute per month |

- **Capacitor:** CDA CE5R5105HF-ZJ, 1 F, 5.5 V (C30768635), 19 mm across and 6 mm high. It lies in the foot of the case. **Watch the polarity:** `+` is printed at J8 and `-` at J9, and the capacitor's datasheet shows which leg is which. Don't connect a coin cell here: U6 would charge it.
- The pads are 16.5 mm apart, one on each side of the capacitor, so both wires run straight down into the foot. The capacitor's flat side is bare metal: cover it with insulating tape, because J2's holes are right in front of it.
- **Clean off the flux** around U6, R23 and J8. A film of it can leak more current than U6 needs and drain the capacitor.
- R23 (1k) limits the charging current to 3.3 mA. C13 (1 uF) is required at VOUT.
- U6 doesn't clash with the old tile's clock chip (0x51).

### What the firmware needs (not written yet)
The current firmware only knows the PCF8563 at 0x51, so U6 needs its own driver. It uses the same two I2C pins.
1. After power-up wait 40 ms and read any register once (ignore an error). Then read registers 0x1E and 0x32. The stored time is good only if bit 1 (VLF) of 0x1E is 0 **and** 0x32 reads 0xC0.
2. **If not, reset the chip by software.** The chip's own power-on reset needs a supply that rises slowly, at 0.1 ms/V or more. Here 3.3 V rises in about 0.02 ms/V (calculated), so the chip may start in an undefined state.
   - Write 0x00 to 0x32, 0x80 to 0x3F, 0x6C to 0xD0, 0x03 to 0xD1, 0x10 to 0xD2 and 0x20 to 0xD3, in this order, then wait more than 2 ms (Epson's manual ETM61E-04, section 10.3). Never write to 0xD0-0xD3 or set bit 7 of 0x3F for anything else.
   - Clear VLF, wait at least 300 ms and check that it stays 0. Then set up all registers and wait for the internet time.
   - Don't do this when the stored time is good, it may be lost.
3. **Write 0xC0 to register 0x32** (INIEN and CHGEN) during that setup. Without this, the capacitor is never charged. The chip clears it when VLF gets set.
4. Write 0xCA to register 0x1D. This stops the 32 kHz output, which isn't connected, and sets the unused functions as the manual asks. The setup order is in section 14.9 of the manual.
5. The time is in registers 0x10 to 0x16 in BCD: seconds, minutes, hours, weekday (one bit per day), day, month, year.
6. Correct the chip from internet time regularly, as the firmware already does with the PCF8563.

## Level shifter (LM339N), old tile only
- Each 3.3 V signal goes to IN+. It is compared with a 1.65 V reference on IN-, made by a 10k/10k divider from 3.3 V.
- The outputs are open-collector, each with a 1k pull-up to 5 V. They are non-inverting and swing 0 to 5 V.
- On the ESP8266, LOAD = GPIO16, DIN = GPIO13 and CLK = GPIO14. These match `include/config.h`. For the ESP32-C3, see "Which module to fit".
- Edges take about 1 us. That is fine for the firmware's 100 kHz SPI clock. Keep `SPI_HZ` at 200 kHz or less.
- Unused comparator: IN+ to GND, IN- to Vref, output left open.

## USB-C module (J3)

| J3 pin | Module pin | Carrier net |
|---|---|---|
| 1 | GND | GND |
| 2 | GO | GPIO0 (ESP32-C3: GPIO9) |
| 3 | EN | ESP EN |
| 4 | TXD | ESP RX |
| 5 | RXD | ESP TX |
| 6 | 3.3V | not connected (the carrier has its own regulator, U2) |
| 7 | 5V | 2 A polyfuse -> SS34 -> +5 V |

**Two boards fit here:** our own [USB-C module](../usb-module/README.md) with the PL2303HXD, made for this case, or a bought CH9102F module. Both have the same seven pads.

- Use six wires (all but 3.3V), 28 AWG, about 3 cm long in the thin clock. Solder them from the parts side and cut them flush on the bare side. The holes also take a 1x7 socket (C2832270), 8.5 mm high.
- **CH9102F only:** set its I/O voltage to 3.3 V, and connect the wires by name, not by position. Its pin order hasn't been checked on a real one.
- Use a USB supply with 1 A or more. The tile can take 270 mA and the ESP32-C3 more than 400 mA in short peaks (module manual, p. 7), together more than a 500 mA USB port promises.

## Temperature sensor (U3)
- U3 is a 1-Wire DS18B20 on GPIO2 (ESP32-C3: GPIO10), used with the OneWire and DallasTemperature libraries.
- 12-bit conversions take 750 ms, so read it every few seconds rather than continuously.
- It sits at the top edge, away from the regulator, with no ground pour around it. In a closed case it will still read above room temperature, more so while the display is bright. This hasn't been measured.
- To correct it, compare it with a thermometer after about an hour at your usual brightness and subtract the difference in the firmware. The difference changes with brightness, so one fixed offset is only approximate.

## Tile current sensing and LED scan (U5, R20)

This section is about the old tile. The new tile's driver finds open and shorted LEDs by itself. There, U5 only measures the tile's total current (about 270 mA with everything on at full brightness, calculated).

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
- **Light sensor (automatic, no new parts):** hold an LDR, on wires to the J5 pads, at a fixed spot facing the display in the dark. Light one LED at a time, read A0, and compare it with a saved baseline from the same setup. Each LED needs its own baseline, because its distance to the sensor differs. Far LEDs may need the sensor moved.

### What the firmware needs (not written yet)
- An INA226 driver on the existing `Wire` bus, about 3 registers (0x00, 0x01, 0x06).
- A scan mode that pauses the clock display, uses `setPixel`, `flush` and `setIntensity(15)`, and restores the saved brightness at the end.
- Polling the ready bit instead of a 0.5 s `delay()`, so Wi-Fi and the web page keep working.
- A baseline of 192 values in flash, and a way to start the scan and show the result.

## Light sensor (J5)
- Solder an LDR (for example GL5528) to the two J5 pads and lay it in the cut-out of the top edge, looking up.
- On the ESP8266, `analogRead(A0)` reads about 1023 x V/1.0 V:
  - about 900 in bright light
  - about 700 in a lit room (LDR ~10k)
  - close to 0 in the dark

## Mechanics
Seen from the parts side, in mm from the upper left corner of the board, y down.

| | Place |
|---|---|
| Holes, 3.2 mm for M3 | (3.2, 3.0), (70.7, 3.0), (3.2, 42.3), (70.7, 42.3) |
| Antenna | x 32.6 to 48.6, y -1.4 to 5.9 |
| Notch around the antenna | x 31.1 to 50.1, down to y 5.7 |
| LDR cut-out | x 10.4 to 17.4, down to y 4.5 |
| Cut-out over the tile's wire pads | x 70.8 to 80, y 33.5 to 37.25 |
| Wider edge beside J7 | x 80 to 81.1, y 28.1 to 33.5 |
| RST, FLASH | (15.8, 15.1), (15.8, 23.1) |
| Power LED | (76.4, 11.7) |
| Capacitor wires | plus J8 (25.0, 43.0), minus J9 (8.5, 43.0) |

- **In the thin clock:** the front of the case has four plastic posts with M3 threads. They reach through the open slots of the tile (rev 2.3). **M3 x 5** bolts go through the carrier's holes into the posts. Longer ones can push through the front. The case's README has a check for their length.
- **Between the boards:** a 1.4 mm thick ring around each post, up to 9 mm across. It lies on signal tracks (under solder mask), so it must be **plastic**.
- Bolt heads and anything made of metal can be up to 6.4 mm across. Inside that circle there is only ground copper under the solder mask. Standard 7 mm M3 washers are too wide.
- Tallest part with the new tile: the ESP module, 3.2 mm. With the old tile: U4 (about 5 mm) and the J3 socket (8.5 mm).
- Keep metal away from the antenna, about 15 mm or more. The nearest hole is 22 mm away.
- J1 and J2 fit the old tile's sockets: `MarVin2:Tile_Header_2x03_Mirrored` mates pin N on the carrier with pin N on the tile. The positions were compared with rev 1.8 pin by pin.

## Assembly
1. Order the PCB with a **top-side stencil** (0.10 mm, because of U5).
2. **Hot plate:** print the paste and place all SMD parts from `fab/JLCPCB_BOM_ESP32.csv` (or `JLCPCB_BOM.csv` for the ESP-12F), plus your own U3. **Leave R21 empty for the ESP-12F, or R10 for the ESPC3-12.** `fab/assembly_top.pdf` shows every part.
   - The stencil also has openings for R11, R12, R13, R16, R17 and C9. With the new tile, wipe the paste off those pads or let it melt; it does no harm.
   - Check the direction of U1, U2, U3, U5 and U6 (pin 1 at the small triangle; U6 has a dot there), D1 (cathode band to the right, towards the hole) and D2 (green corner mark at "K").
3. Check U5 with a magnifier for solder bridges. Its pins are only 0.5 mm apart.
4. **By hand:** the LDR, the wires and the 1 F capacitor in `fab/hand_solder_parts.csv`. First the six wires at J3, then the four to the tile (see [Wires to the new tile](#wires-to-the-new-tile-j7)). All of it is done before the boards go into the case.
5. **Old tile only:** U4 on the parts side, then J1 and J2 on the bare side.

## Ordering
1. PCB: upload `fab/marvin2_esp_carrier_gerbers_JLCPCB.zip` to JLCPCB. 2 layers, 1.6 mm.
2. Parts: `fab/LCSC_parts_ESP32.csv` lists what 1, 3 and 5 boards need in the ESP32-C3 version. LCSC sells some parts only in packs of 5 to 100. `fab/JLCPCB_BOM*.csv` has both versions. Not in the list: the USB-C module, one per clock ([own board](../usb-module/README.md) with its own parts list, or a bought CH9102F), and U3 (own stock).
3. If you want JLC to place the parts, also upload the CPL file of the same version. Check the rotation of every part in the preview, above all U5's pin 1. It hasn't been confirmed there.

## Before ordering
- **ESP32-C3:** the pin mapping comes from the datasheets and hasn't been tried on hardware. Build one board before ordering many.
- **U2 (LDL1117S33R):** check the 3.3 V rail with a scope on the first board. If it oscillates, fit 4.7 to 10 uF at C3 instead of 22 uF.
- **U6 (clock chip), on the first board:** let the capacitor charge for 2 hours, then pull the USB plug several times, also while Wi-Fi is busy, and check that the time survives. The chip wants 3.3 V to fall no faster than 1 ms/V. Here it is about 1.2 to 3 ms/V (estimated).

## Checks
- ERC: 0 errors, 0 warnings.
- DRC with schematic parity: 0 errors, nothing unconnected. Four cosmetic warnings: the outlines of the ESP module and of J1 cross a cut-out.
- Holes, wire pads and the antenna recess were compared with the tile's board file.
- U6's pin order and lands were compared with Epson's manual and with LCSC's library part.
- The ground copper between the USB connector and every other part checked (tile, ESP, regulator, U5, U6) is below 20 mohm (calculated).
- R20's sense pads (2 and 3) are joined to its main pads on purpose, inside the custom footprint `MarVin2:R_1206_Shunt_Kelvin`.

## Rebuilding
`generator/` holds the scripts that make the schematic, board, fab files and renders. They run in Docker with KiCad 9.0.9, so nothing is installed on the Mac.
- `generator/build.sh all` rebuilds everything. `sch`, `board`, `fab` and `render` run one step each.
- `kicad/MarVin2.kicad_sym` and `kicad/MarVin2.pretty` hold the symbol and footprints KiCad doesn't have. `kicad/MarVin2.3dshapes` holds the 3D bodies of the switches and F1, drawn from their datasheets by `generator/models.py`.
- `design.py` holds the parts and nets, `placement.py` the positions and the outline, and `tracks.json` the routing.
- After moving parts, `generator/build.sh route` lets `route.py` fill in whatever `tracks.json` leaves open. It writes a new `tracks.json` to the scratch folder; check it, then copy it to `generator/`.
- `render` also writes STEP files of both boards for the case into the scratch folder. It needs the tile's KiCad folder; set `MARVIN2_TILE` if it isn't next to this one.
- Scratch files stay outside the repository, in `$TMPDIR/marvin2-esp-carrier-*`. Set `MARVIN2_TMP` to use another folder.
- **Left over from rev 1.x, no longer used:** `assembly-3d/`, `mk_asm.py`, `mk_tile.py`, `route.ses`, `route.sh`, `reimport.sh`, `mksch.sh`, `full.sh`, `renders/sandwich_*.png` and `renders/review/`.

# Older revisions
Rev 1.8 is in git at commit 088c355. Places and pin tables below are those of the old boards.

## Changes from rev 1.7
Found in a review of the schematic and the layout. Part positions, connectors and holes are unchanged, so it fits the old tile and the [LED tile](../led-tile/README.md) (rev 2.0 and 2.1) as before.
- **More room around J3:** the TILE_5V track ran 0.2 mm from all seven J3 pads, on the side where J3 is soldered by hand. It now sits 0.45 mm away, so a solder bridge from 5 V to the ESP's pins is much less likely.
- **U2 is now an LDL1117S33R** (C435835) instead of the AMS1117-3.3 (C6186). The pins are the same.
  - It needs at most 0.6 V between input and output, the AMS1117 up to 1.3 V. That helps on a weak USB supply, because F1 and D1 take about 0.4 V before U2.
  - It is made for ceramic output capacitors. The AMS1117 datasheet asks for a tantalum one.
  - Not tried on hardware: check the 3.3 V rail with a scope on the first board. ST's stability plots stop at 22 uF, and this board has a second 22 uF at the ESP.
- **Back label "Tile: bridge J_RTC to SDA" removed.** It only applies to the old tile, and only if you want its clock chip.

## Changes from rev 1.6
- **Two module options on one footprint:** U1 takes an ESP-12F (clock only) or an ESPC3-12-N4 (adds Bluetooth, for Xiaomi temperature sensors). See "Which module to fit" below.
  - New R21 (10k) is the ESP32-C3's boot strap. **Fit R10 or R21, never both.**
  - New R22 (10k) holds LOAD high during boot, for both modules.
  - SW1 (RST) now pulls EN low instead of RST, because the ESP32-C3 module has no RST pad. The button works the same on both.
- **Four mounting holes** (H1–H4), 3.2 mm for M3, in a 67.5 x 27 mm rectangle. See "Mechanics".
- **J5** (light sensor) moved from the top corner to the bottom edge, between SW1 and J3, to make room for a hole. Its pin order is unchanged.
- J4, C3, C4, R14 and R15 moved by 1 mm or less. The +5V track along the bottom edge and the light sensor tracks were rerouted.
- The back-side GPIO map lists both modules. The TILE IN and TILE OUT labels are now a small map of pin names, laid out like the pins.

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
