# MarVin2 USB-C module (PL2303HXD), rev 1.0

USB-C to serial board for J3 of the [ESP carrier](../esp-carrier/README.md). It replaces the bought CH9102F module: same seven pads in the same order, own auto-reset, always 3.3 V. It is a small board of its own and **shares one stencil with the carrier**.

![Module](renders/module_3d.png)

| | |
|---|---|
| Module | 22 x 26.5 mm, 1.6 mm thick, USB-C sticks out 1.0 mm, tallest part besides the socket 2.0 mm |
| Mounting | 2 holes for M3 beside the socket, 16.2 mm apart, 3.0 mm from the front edge. Bolt heads up to 5.5 mm wide (DIN 912), no washers |
| Chip | PL2303HXD, SSOP-28, own stock. No crystal |
| Status | Design checked, **never built** |

**Check your chips first.** The first line on them only says PL-2303HX. The second line must end in **1D** (for example LF08451D). Other versions need a crystal and have different pins, so they don't work here.

## Pads (J12)
Six wires, 28 AWG, about 3 cm, to the pads with the same names on J3. 3V3 stays open.

| Pad | Signal |
|---|---|
| GND, 5V | Supply for the clock. The fuse is on the carrier |
| GO, EN | Boot pin and enable of the ESP, for the auto-reset |
| TXD | Out of the module, to RX of the ESP |
| RXD | Into the module, from TX of the ESP. 3.3 V only, not 5 V tolerant |
| 3V3 | Small regulator inside the chip. Never feed the ESP from it |

**Test points:** DTR and RTS on the bottom side, bare pads, the signals of the chip before Q31.

## Circuit
It follows figure 8-1 of Prolific's datasheet (PL-2303HX Rev D, version 1.4.4, page 18): 27 ohm in D+ and D-, 1.5k from D+ to 3.3 V on the socket side, 100 nF at pins 4, 17 and 20. Added:
- R31 and R32 (4.7k) tell a USB-C charger to switch on its 5 V. The specification asks for 5.1k and allows 20 % either way. The carrier already uses 4.7k.
- U12 protects against static discharge. The module also works without it.
- Q31 makes the usual auto-reset for esptool: only RTS active pulls EN low, only DTR active pulls GO low.
- R36 holds the four unused inputs at 3.3 V.

## Drivers
The chip identifies itself as 067B:2303. macOS has a driver of its own, and Prolific has one in the App Store. Windows 11 and Linux support the HXD too. **Not tried on a real board.** Prolific no longer makes this chip.

## Assembly
1. Paste with the shared stencil: the openings of the module lie below those of the carrier. Then the hot plate.
2. U11: the dot goes to the triangle, at the TXD end. Check U11, Q31 and the legs of the USB-C socket with a magnifier for bridges.
3. Solder the four legs of the USB-C case from below. They take the force of the plug.
4. **Before the first use,** measure between 5V and GND, 3V3 and GND, and GND and each of the other pads: no short. Across R31 and across R32 it must read about 4.7k.
5. Try the module alone first, **with a USB-C to USB-C cable**. There the 5 V only comes on after the plug is in. With a USB-A cable the 5 V can jump above the 6.5 V limit of the chip for a moment as long as the carrier isn't connected (estimate). 3V3 must read about 3.3 V, and the computer must show a serial port.
6. Solder the six wires.

## Parts
`fab/parts.csv`. The 1206 parts are the same as on the carrier, except 27 ohm and 1.5k.

## Ordering at JLCPCB
| | File | Settings |
|---|---|---|
| Module | `fab/marvin2_usb_module_gerbers_JLCPCB.zip` | 2 layers, 1.6 mm, HASL, deburring yes (smooth edges for the rails of the case) |
| Stencil for carrier and module | `fab/marvin2_carrier_usb_panel_gerbers_JLCPCB.zip` | SMT Stencil, 100 x 100 mm, 0.1 mm, top. Leave "Multiple PCBs" on No (Yes lets JLCPCB re-arrange them) and write in the remark that two boards are arranged in the file |

The second file could also be made as **one board with a break-off module** (81.1 x 74.1 mm, "2 different designs"). JLCPCB asked $10.96 for that in December 2026, and about $4 for each of the two separate boards.

## Building the files
`generator/build.sh all` (needs Docker). It uses the schematic writer and router of the carrier. After a change to the carrier, run `generator/build.sh panel` and `fab` again, because of the stencil.

## Checks
- Schematic: no errors. Module: 0 rule violations, nothing unconnected, same as the schematic.
- Panel: only the carrier's own 4 silkscreen warnings. The carrier in it was compared with the released one: same holes, same paste, same copper except next to the bridges.
- Every net on the finished board was read back and compared with the datasheet.
- An independent review found nothing to change on the board. The test points and the mounting holes came after it: for the holes, C31, R31, R32 and R35 moved, and every net was compared with the reviewed board again.
