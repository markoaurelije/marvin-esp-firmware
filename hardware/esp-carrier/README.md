# MarVin2 ESP Carrier, rev 1.4 (KiCad 9)

This is a 2-layer, 1.6 mm board (80 x 33.5 mm) that carries an ESP-12F.
It plugs into the MarVin2 LED tile's IN and OUT 2x3 sockets, so the two boards form a sandwich.
The whole board, every part included, stays at least 0.5 mm inside the tile's outline.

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
  - The TILE IN and TILE OUT tables now have one row per header row, level with its pins, and the pin numbers and names sit in fixed columns.
  - The J5 (light sensor) and J3 (USB-C module) labels sit in one line, each centred on its own pin.
  - Three GND vias were dropped: two stitching vias under the light-sensor header (stitching vias now stay out of back-side part courtyards too), and one fan-out via by the RST button that the new TILE IN labels cover. Signal routing is unchanged.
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
- Expect it to read a little above room temperature while the display is bright. If it does, add a fixed offset in the firmware.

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
- On the back side: U3 (DS18B20Z), J3, J4 (5V IN), J5 (LIGHT SENSOR / EXP), SW1 (RST), SW2 (FLASH), and the power LED D2 with R3.

## Ordering at JLCPCB
1. PCB: upload `fab/marvin2_esp_carrier_gerbers_JLCPCB.zip`. Use 2 layers, 1.6 mm.
2. Assembly (top side): upload `fab/JLCPCB_BOM.csv` and `fab/JLCPCB_CPL.csv`. I checked every LCSC number on lcsc.com on 2026-12-12. The 1206 parts are C17902 10k, C4410 1k, C17936 4.7k, C17943 27k, C24497 100nF and C12891 22uF. Check part rotation in JLC's placement preview.
   - JLC places 27 parts, all on the top side.
3. Solder the parts in `fab/hand_solder_parts.csv` by hand:
   - U4, the LM339N, soldered directly with **no socket**
   - J1 and J2, 2x3 male headers
   - on the back: U3 (DS18B20Z, pin 1 dot as on the silkscreen), J3 (1x7 female socket), SW1 and SW2 (TS-1187A, LCSC C318884), D2 (green 0603 LED, C72043) and R3 (1k 1206, C4410)
   - J4, and J5 for the LDR, if you want them

## Before ordering
- **Wi-Fi:** hold an ESP board about 1 cm behind a lit tile and check `WiFi.RSSI()` at the clock's real location.
- **Placement preview:** in JLC's preview, check D1's cathode band (at the +5V/U2 end), U1's antenna (pointing into the notch) and U2's tab.

## Checks
- ERC: 0 errors, 0 warnings.
- DRC with schematic parity: 0 errors. Two cosmetic warnings remain. Both come from the ESP module's own outline crossing the antenna notch.
- R6, R12, R17 and R18 have their labels between their pads. You can read them on the bare board, but the part covers them once it's soldered.

## 3D sandwich
`assembly-3d/` holds a board used only for the render. It combines three things:
- the carrier;
- the tile, rebuilt from the Eagle file and exported as `marvin2_tile.step`;
- a simple box model of the USB-C module.

Render it with `kicad-cli pcb render`, or open it in KiCad's 3D viewer.
