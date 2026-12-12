# MarVin2 ESP Carrier, rev 1.0 (KiCad 9)

A 2-layer, 1.6 mm board (81 x 34 mm) that carries an ESP-12F and plugs into the
MarVin2 LED tile's IN and OUT 2x3 sockets, so the two boards form a sandwich.

## Mechanics
- The header positions come from `LED_module/MarVin2_LED.brd`. IN pin 1 is at (7.246, 57.5) and OUT pin 1 at (70.246, 57.5), at 2.54 mm pitch. The board is viewed from its component side, which faces the tile's back.
- The footprint `MarVin2:Tile_Header_2x03_Mirrored` matches the tile's pin numbering, so pin N on the carrier mates with pin N on the tile.
- The outline stays inside the tile's own outline, and the bottom edge lines up with the tile's bottom edge.
- There is a notch under the ESP antenna, so no copper sits below it.
- J1 and J2 are standard 2x3 male headers on the component side. With the tile's 8.5 mm sockets, the boards sit about 11 mm apart. The tallest carrier part is about 3.3 mm (ESP shield, USB-C), so there is room left for the parts on the tile's back.
- J4 (5V IN) and J5 (EXP) are optional. Fit them from the BACK side, or solder wires to them. A header on the component side would hit the tile.

## Circuit
- USB-C (5.1k CC pull-downs) -> USBLC6 ESD -> 2 A polyfuse -> SS34 diode -> +5V, which feeds the tile (IN.1 and OUT.1).
- J4 is an alternative 5 V input. Use a supply of at least 2 A for full brightness.
- AMS1117-3.3 supplies the ESP and the CH340C. The CH340C has DTR/RTS auto-program through two MMBT3904s, plus RST and FLASH buttons.
- A 74AHCT125 powered from 5 V shifts the signals from 3.3 V to 5 V, because the MAX7221 needs VIH >= 3.5 V. There are 33 R series resistors to the tile.
  - LOAD = GPIO16, DIN = GPIO13, CLK = GPIO14. These match `include/config.h`.
- RTC: OUT.3 = SCL -> GPIO5, OUT.4 = SDA -> GPIO4. The 4.7k pull-ups to 3.3 V are on this board.
  - On the tile, J_RTC must be bridged to SDA. Tiles can then no longer be chained.

## Ordering at JLCPCB
1. PCB: upload `fab/marvin2_esp_carrier_gerbers_JLCPCB.zip`. Use 2 layers, 1.6 mm, HASL or ENIG, any colour.
2. Assembly (top side): upload `fab/JLCPCB_BOM.csv` and `fab/JLCPCB_CPL.csv`. All LCSC numbers were checked on lcsc.com on 2026-12-12.
   - The CPL already applies the usual rotation fixes for SOT-23, SOT-223, SOIC and SMA. Still check part orientation in JLC's placement preview before you confirm, especially U1 to U5, D1 and J3.
3. Solder by hand: J1 and J2 (2x3 male, 2.54 mm), plus J4 and J5 if you want them.

## Checks
- ERC: 0 errors and 1 accepted warning. CH340C V3 is tied to VCC for 3.3 V operation, which joins two power outputs. That is intended.
- DRC with schematic parity: 0 errors and 4 cosmetic warnings. The USB-C and ESP outlines are clipped by the board edge.
- Rules used: 0.2 mm track/space, 0.3/0.6 mm vias, 0.3 mm copper to edge. All are within JLCPCB's standard 2-layer limits.

`generator/` holds the Python scripts that produced the schematic and board, so the design can be regenerated.
