# MarVin2 ESP Carrier, rev 1.2 (KiCad 9)

This is a 2-layer, 1.6 mm board (81 x 34 mm) that carries an ESP-12F.
It plugs into the MarVin2 LED tile's IN and OUT 2x3 sockets, so the two boards form a sandwich.
The whole board, every part included, stays inside the tile's outline.

## Changes from rev 1.1
- Every resistor and capacitor is now **1206**, so it's easy to solder by hand. The LED stays 0603.
- **Light sensor input:**
  - J5 becomes "LIGHT SENSOR / EXP" with pins 1 3V3, 2 LDR, 3 GPIO12, 4 GND.
  - Plug the LDR into pins 1 and 2.
  - R18 (27k) and R19 (10k) divide the signal into A0, so it stays at or below about 0.9 V. A0 = 3.3 V x 10k / (R_LDR + 37k).
- J5 moves next to the antenna notch, on the 5V side, with R18 and R19 beside it.
- Silkscreen fixes: "TILE IN" no longer runs over an LM339 pad, and J1 now has its label.
- Only R18 (27k, C17943) is an "Extended" part at JLC. All the other R/C are Basic.

## Changes from rev 1.0
- The 74AHCT125 is replaced by an **LM339N (DIP-14)** comparator level shifter. These are your own parts, hand-soldered. A socket is recommended.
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
- The tallest part on the side facing the tile is the DIP-14: about 5 mm, or about 8 mm in a socket. The tile's own parts on that side are under 3 mm.
- J3, J4 (5V IN) and J5 (LIGHT SENSOR / EXP) are on the back side.

## Ordering at JLCPCB
1. PCB: upload `fab/marvin2_esp_carrier_gerbers_JLCPCB.zip`. Use 2 layers, 1.6 mm.
2. Assembly (top side): upload `fab/JLCPCB_BOM.csv` and `fab/JLCPCB_CPL.csv`. I checked every LCSC number on lcsc.com on 2026-12-12. The 1206 parts are C17902 10k, C4410 1k, C17936 4.7k, C17943 27k, C24497 100nF and C12891 22uF. Check part rotation in JLC's placement preview.
3. Solder by hand:
   - U4, the LM339N (preferably in a DIP-14 socket)
   - J1 and J2, 2x3 male headers (2.54 mm)
   - J3, a 1x7 female socket
   - J4, and J5 (with the LDR), if you want them

## Checks
- ERC: 0 errors, 0 warnings.
- DRC with schematic parity: 0 errors. Two cosmetic warnings remain, both because the ESP module's outline crosses the antenna notch.
- R12, R17 and SW1 have their labels between their pads. You can read them on the bare board, but the part covers them once it's soldered.

## 3D sandwich
`assembly-3d/` holds a board used only for the render. It combines three things:
- the carrier;
- the tile, rebuilt from the Eagle file and exported as `marvin2_tile.step`;
- a simple box model of the USB-C module.

Render it with `kicad-cli pcb render`, or open it in KiCad's 3D viewer.
