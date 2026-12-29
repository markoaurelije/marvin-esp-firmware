# Parts box for the clock parts (test print fits, full box not printed yet)

A round, 3D-printed box that holds the parts for 3 clocks while you solder. You turn the lid until its opening is over the compartment you need. In the closed position nothing can fall out. Boxes can be stacked and locked together.

![Open](renders/open.png)
![Closed and locked](renders/closed.png)

| | |
|---|---|
| Size | 250 mm across the corners, 33 mm high; each further box adds 28.6 mm |
| Compartments | 46 in two rings: 37 kinds of parts (the white LEDs take 3 compartments), 7 spare |
| Outer ring | 18 to 25 mm wide, 26 mm long at the top, 39 mm on the floor, 22 mm deep |
| Inner ring | 10 to 18 mm wide, 28 mm long, 22 mm deep |
| White plate in the middle | 76 mm across, with a 1.5 mm rim. It stays still when the lid turns |
| Printer | Bambu Lab A1, 0.4 mm nozzle, no supports, one filament per file (no AMS needed) |
| One box | about 10 hours 35 minutes, 335 g |

**On another printer or with another filament, print the [test print](#test-print) first.** It takes 2 hours 23 minutes and shows whether the lid, the clicks, the slider and the stacking fit. On the A1 it was built for, everything fits.

## How it works
- **Lid:** clicks at 24 positions, one of them closed. The opening always shows two compartments, one of each ring. The lower label belongs to the outer one, the upper label to the inner one.
- **Slider on the closed side:** three clicks. Down = the lid turns. One click up = the lid is locked. All the way up = the box above is locked too. It only goes up when the lid is closed.
- **Stacking:** set the box on top with its slider four labels to the left of the lower one, turn it to the right until it stops, and push the lower slider all the way up. To take it off, do the same backwards. Only the top box of a stack can be opened.

![Stacking and locking](renders/stacking.png)
![Cut](renders/section.png)

## Labels (DYMO LetraTag 200B)
Each compartment has its own small plate, 25.6 x 12.4 mm, for a piece of 12 mm LetraTag tape. The plates slide out upwards, so you can stick the label on at the table and swap it when the part changes. The box itself is slanted and rough there, tape would not hold on it well.

1. Print the texts from [`labels.txt`](labels.txt), one line each. The longest has 9 characters.
2. Cut each label to **24 mm**, with the text in the middle, and stick it on the smooth side of a plate, away from the slit. The word CLOSED goes on the slider, cut to 15 mm.
3. Slide the plates in from above: first the lower one, then the upper one.

- The LetraTag prints only in the middle of the tape, about 4 mm high. That is why every label has a single line.
- 0R1 is 0.1 ohm, 4k7 is 4.7 kilohm. A dot is easy to miss at this size.
- To read all labels from one side, put the plates at the back in upside down.

## Which part goes where
Numbers are pieces for 3 clocks. [`compartments.csv`](compartments.csv) also has the part names, LCSC numbers and boards. Positions count to the right from the slider.

| Position | Outer (lower label) | Pieces | Inner (upper label) | Pieces |
|---|---|---|---|---|
| 1 | ESP32-C3 | 3 | 0R1 1206 | 3 |
| 2 | 1F 5.5V | 3 | 27R 1206 | 6 |
| 3 | USB-C | 3 | 1k 1206 | 6 |
| 4 | PL2303 | 3 | 1k5 1206 | 3 |
| 5 | UMH3N | 3 | 4k7 1206 | 18 |
| 6 | USBLC6 | 3 | 10k 1206 | 18 |
| 7 | IS31FL | 3 | 27k 1206 | 3 |
| 8 | XC6206 | 3 | 47k 0805 | 3 |
| 9 | INA226 | 3 | 100k 0805 | 6 |
| 10 | RX8111 | 3 | 100n 0805 | 9 |
| 11 | LDL1117 | 3 | 470n 0805 | 12 |
| 12 | DS18B20 | 3 | 1u 0805 | 6 |
| 13 | SS34 | 3 | 22u 0805 | 3 |
| 14 | Fuse 2A | 3 | 100n 1206 | 24 |
| 15 | Button | 6 | 1u 1206 | 6 |
| 16 | LDR | 3 | 22u 1206 | 15 |
| 17 | M3x5 | 12 | LED green | 3 |
| 18 | M3x8 | 6 | *spare* |  |
| 19 | Feet | 12 | *spare* |  |
| 20 | LED white | 192 | *spare* |  |
| 21 | LED white | 192 | *spare* |  |
| 22 | LED white | 192 | *spare* |  |
| 23 | *spare* |  | *spare* |  |

- **In tape or loose:** the compartments take strips of cut tape up to about 24 mm long. Loose parts fit too. The small capacitors have no markings, so tape is safer.
- **White LEDs:** one compartment per clock. 192 LEDs fit as 12 strips of 9 and 11 strips of 8, standing on edge. Take the lid off to fill them in, because strips of 9 are longer than the opening. Only open their bag when you are about to solder: they take up moisture and should be soldered within 168 hours.
- **Chips:** leave them in their tape or antistatic bag until you need them. Normal PLA does not protect them from static.
- **Not in the box:** the 28 AWG cable.
- **Other parts later:** change the list in `make_table.py` and run `python3 make_table.py`. It writes both lists again and checks that everything fits.

## Print
Everything is laid out and set in the files: 0.20 mm Standard, PLA, High Temp Plate, no supports, no brim. Pick your own filament and plate if they differ.

| File | Parts | Time | Filament |
|---|---|---|---|
| `print/1_base.3mf` | base | 7 h 20 min | 221 g |
| `print/2_lid.3mf` | lid | 1 h 33 min | 66 g |
| `print/3_holder_and_lock.3mf` | centre holder, slider | 35 min | 18 g |
| `print/4_white_plate_and_labels.3mf` | white plate, 50 label plates (4 more than needed) | 1 h 6 min | 30 g |

- The base leaves only 4 mm of the print bed free on each side. Clean the plate well, so that the edge does not lift.
- **Colours:** white and matte for file 4, so that small parts are easy to see. A transparent lid would let you see the parts below it.
- **Also needed:** 3 countersunk bolts M3 x 8 (DIN 7991) for each box, the same kind as in the clock case.

## Test print
`test-print/test_print.3mf`: 2 hours 23 minutes, 70 g. The holder, the slider and the two label plates in it are the real parts, so you can use them in the box. `test_white_plate.3mf` (14 minutes) is only for trying how the white plate sits.

![Test print](renders/test_print.png)
![How the test print goes together](renders/test_assembly.png)

1. **Lid:** lay the lid ring on the hub and screw the holder on with the three bolts. It must turn freely, click 24 times per turn and stay where it is. Upside down it may drop a little, but a 0805 resistor must not fit under it.
2. **Slider:** push it into the slanted slot from above. It must click in three positions and must not fall out when you turn the piece over.
3. **Pocket:** the narrow end of the slider must also go into the pocket in the bottom of the same piece.
4. **Labels:** take the slider out and use the same slot. The two plates must slide in with a little friction and stay in when you turn it over.
5. **Stacking:** put the thin ring on the holder with its pockets open upwards, turn it to the right (counterclockwise from above) until it stops, and pull. It must hold.

If something does not fit, change the parameter in Fusion and export again:

| Problem | Parameter |
|---|---|
| Clicks too stiff or too weak | `arm_t` or `click_d`, smaller = softer |
| Lid too tight, or too loose upside down | `lid_play` |
| Label plates or slider too tight | `lab_side` larger |
| Label plates fall out | `spring` larger |
| Boxes hard to turn onto each other | `lug_play` larger |

## Put it together
![Parts](renders/parts.png)

1. Lay the lid on the base and turn it until it clicks.
2. Screw the centre holder on with the three M3 x 8 bolts. They cut their own thread, so turn them in straight and slowly, and stop when the heads are flush.
3. Press the white plate into the holder. To take it out, lift it at the small notch.
4. Slide the slider into the slot of the closed position, then the label plates into the others.

## Checked on the computer
- **The lid turns freely:** no contact in 31 steps over one click, lying on the walls or lifted by its 0.2 mm of play. Only the three nubs touch the hub, as they should.
- **Thin parts can't slip under it:** the lid lies on the walls. Upside down the gap is 0.2 mm, the thinnest parts are about 0.5 mm.
- **Closed is closed:** nothing is uncovered, even with the lid up to 0.7 degrees (1.2 mm at the edge) off. At the other 23 positions the opening uncovers exactly the two compartments it should.
- **Slider:** moves freely with the lid closed, stops at once with the lid open, and blocks the lid and the box above.
- **Stacking:** the upper box can be lowered and turned home without touching anything. It then has 0.3 mm of play upwards.
- **Labels:** all plates slide in and out over the edge of the lid, in any position of the lid.
- **Quantities** for 3 clocks fit.
- All print files slice in Bambu Studio without warnings.

## Assumed, not tested
- The full box is not printed yet, only the test print. How flat the full-size lid and base come out shows only on the real ones.
- How long the click arms and the springs on the label plates last.
- How much weight a locked stack holds when you lift it by the top box.
- No part has arrived yet. Part sizes are typical package sizes, and LED tape is assumed to be 1.5 mm thick.
- The LetraTag's print height comes from the notes of two open-source projects for this printer, [dymo-bluetooth](https://github.com/ysfchn/dymo-bluetooth) and [dymo-letratag-200B](https://github.com/andymantell/dymo-letratag-200B). How much blank tape it leaves at the ends is not known. If a label comes out longer than 24 mm, trim it.

## Files
- `marvin2_parts_box.f3d`: Fusion design with the test print. All sizes are user parameters.
- `print/`: print files, and each part as STEP in `print/step/`
- `test-print/`: the test print
- `compartments.csv`, `labels.txt`: which part goes where, and the label texts
- `make_table.py`: writes these two lists from the parts lists of the boards
- `fusion/`: scripts that build, check and export the box. `rebuild.py` explains how to run them.
