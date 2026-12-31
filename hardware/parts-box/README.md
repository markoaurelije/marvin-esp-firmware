# Parts box for the clock parts (first test print fits, full box not printed yet)

This is version 1. Version 2 adds a screen and is in [`v2/`](v2/), the plan for all versions in the [roadmap](ROADMAP.md).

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
| One box | about 10 hours 45 minutes, 341 g; the carrying handle 1 hour 40 minutes, 62 g |

The lid, the labels and the stacking fitted on the A1 in the first [test print](#test-print). After it the slider became thicker and the bolts changed from M3 to M4. Those two are not printed yet.

## How it works
- **Lid:** clicks at 24 positions, one of them closed. The opening always shows two compartments, one of each ring. The lower label belongs to the outer one, the upper label to the inner one.
- **Slider on the closed side:** three clicks. Down = the lid turns. One click up = the lid is locked. All the way up = the box above is locked too. It only goes up when the lid is closed. The lid keeps it from falling out.
- **Stacking:** set the box on top with its slider four labels to the left of the lower one, turn it to the right until it stops, and push the lower slider all the way up. To take it off, do the same backwards. Only the top box of a stack can be opened.
- **Carrying:** the edge of each box is cut under all around, so your fingers get below it. For a stack there is a handle that goes on the top box like another box. Push every slider all the way up before you lift, also the one below the handle.
- **Moving and turning over:** with the lid closed and the slider at least one click up, the parts stay in their compartments, also upside down. Don't shake the box hard upside down: the lid can then bend so far that thin loose parts, such as 0805 resistors, slip under it into another compartment. With the lid open, the two compartments below the opening are open.

![Stacking and locking](renders/stacking.png)
![Carrying handle](renders/handle.png)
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
| 5 | *spare* |  | 4k7 1206 | 18 |
| 6 | *spare* |  | 10k 1206 | 18 |
| 7 | IS31FL | 3 | 27k 1206 | 3 |
| 8 | *spare* |  | 47k 0805 | 3 |
| 9 | INA226 | 3 | 100k 0805 | 6 |
| 10 | *spare* |  | 100n 0805 | 9 |
| 11 | LDL1117 | 3 | 470n 0805 | 12 |
| 12 | DS18B20 | 3 | 1u 0805 | 6 |
| 13 | SS34 | 3 | 22u 0805 | 3 |
| 14 | Fuse 2A | 3 | 100n 1206 | 24 |
| 15 | Button | 6 | 1u 1206 | 6 |
| 16 | LDR | 3 | 22u 1206 | 15 |
| 17 | M3x5 | 12 | LED green | 3 |
| 18 | M3x8 | 6 | UMH3N | 3 |
| 19 | Feet | 12 | USBLC6 | 3 |
| 20 | LED white | 192 | XC6206 | 3 |
| 21 | LED white | 192 | RX8111 | 3 |
| 22 | LED white | 192 | *spare* |  |
| 23 | *spare* |  | *spare* |  |

- **In tape or loose:** the compartments take strips of cut tape up to about 24 mm long. Loose parts fit too. The small capacitors have no markings, so tape is safer.
- **White LEDs:** one compartment per clock. 192 LEDs fit as 12 strips of 9 and 11 strips of 8, standing on edge. Strips of 9 go in at an angle, the far end first, below the edge of the lid. Only open their bag when you are about to solder: they take up moisture and should be soldered within 168 hours.
- **Smallest chips** (UMH3N, USBLC6, XC6206, RX8111): in the inner ring, because the lid leaves an inner compartment open in full. An outer one goes 18 mm on below the lid, where such a small part is hard to see and to reach.
- **Chips:** leave them in their tape or antistatic bag until you need them. Normal PLA does not protect them from static.
- **Not in the box:** the 28 AWG cable.
- **Other parts later:** change the list in `make_table.py` and run `python3 make_table.py`. It writes both lists again and checks that everything fits.

## Print
Everything is laid out and set in the files: 0.20 mm Standard, PLA, High Temp Plate, no supports, no brim. Pick your own filament and plate if they differ.

| File | Parts | Time | Filament |
|---|---|---|---|
| `print/1_base.3mf` | base | 7 h 32 min | 227 g |
| `print/2_lid.3mf` | lid | 1 h 33 min | 66 g |
| `print/3_holder_and_lock.3mf` | centre holder, slider | 35 min | 18 g |
| `print/4_white_plate_and_labels.3mf` | white plate, 50 label plates (4 more than needed) | 1 h 6 min | 30 g |
| `print/5_handle.3mf` | carrying handle, one for all boxes, with thicker walls | 1 h 40 min | 62 g |

- The base leaves only 4 mm of the print bed free on each side. Its first layer is 6 mm smaller all around, so a normal brim still fits if the edge lifts.
- **Colours:** white and matte for file 4, so that small parts are easy to see. A transparent lid would let you see the parts below it.
- **Also needed:** 3 countersunk bolts M4 x 8 for each box and 4 for the handle: 8 mm long with the head, the head flat and about 8 mm wide (DIN 7991 or ISO 10642). And an M4 tap for the threads. The clock case needs M3 x 8, M4 does not fit there.

## Test print
- `test-print/test_print.3mf`: everything that has to fit, 2 hours 27 minutes, 72 g. Cut M4 threads into its three holes first. For another printer or filament. The holder, the slider and the two label plates in it are the real parts, so you can use them in the box.
- `test-print/test_white_plate.3mf`: 14 minutes, only for trying how the white plate sits.

![Test print](renders/test_print.png)
![How the test print goes together](renders/test_assembly.png)

1. **Lid:** lay the lid ring on the hub and screw the holder on with the three bolts. It must turn freely, click 24 times per turn and stay where it is. Upside down it may drop a little, but a 0805 resistor must not fit under it.
2. **Slider:** push it into the slanted slot from above. It must click in three positions, run easily between them and must not fall out when you turn the piece over.
3. **Pocket:** the narrow end of the slider must also go into the pocket in the bottom of the same piece.
4. **Labels:** take the slider out and use the same slot, one plate at a time, all the way down. Each must slide in with a little friction and stay in when you turn it over.
5. **Stacking:** put the thin ring on the holder with its pockets open upwards, turn it to the right (counterclockwise from above) until it stops, and pull. It must hold.

If something does not fit, change the parameter in Fusion and export again:

| Problem | Parameter |
|---|---|
| Clicks of the lid too stiff or too weak | `arm_t` or `click_d`, smaller = softer |
| Lid has too much play sideways, or rubs on the hub | `lid_gap`, smaller = less play; 0.15 mm since the first test print, 0.25 mm before |
| Lid has too much play up and down, or is pressed down too much | `lid_play` |
| Label plates too tight | `lab_side` larger |
| Slider too tight | `lock_side` larger, and `lock_n` larger by the same amount |
| Slider clicks too stiff or too weak | `lock_n`, smaller = softer |
| Label plates fall out | `spring` larger |
| Boxes hard to turn onto each other | `lug_play` larger |

## Put it together
![Parts](renders/parts.png)

First cut the M4 threads: three holes in the middle of the base, four in the grip of the handle. The holes are 3.3 mm wide. Turn the tap by hand, straight and slowly, and turn it back often, or the plastic gets warm and smears. In the base the holes go all the way through, so the tap can too. In the grip go 9 mm deep.

1. Slide the slider into the slot of the closed position from above and push it all the way down. This has to come first: later the lid keeps it in.
2. Lay the lid on the base and turn it until it clicks. Screw the centre holder on with the three M4 x 8 bolts. Stop when the heads are flush.
3. Press the white plate into the holder. To take it out, lift it at the small notch.
4. Slide the label plates into the other slots.
5. Handle: screw the grip on the disc from below with four M4 x 8 bolts.

## Checked on the computer
- **The lid turns freely:** no contact in 31 steps over one click, lying on the walls or lifted by its 0.2 mm of play. Only the three nubs touch the hub, as they should.
- **Thin parts can't slip under it:** the lid lies on the walls. Upside down it has 0.2 mm of play and bends a little under the weight of the parts: by calculation the gap is about 0.3 mm at the inner ring and 0.4 mm at the edge. The thinnest parts are about 0.5 mm (inner ring) and 0.9 mm (outer ring).
- **Closed is closed:** nothing is uncovered, even with the lid up to 0.7 degrees (1.2 mm at the edge) off. At the other 23 positions the opening uncovers exactly the two compartments it should.
- **Slider:** moves freely with the lid closed, stops at once with the lid open, and blocks the lid and the box above. Its two spring arms bend by 0.5 mm at each click. They are loose at every click and in the middle between the second and the third one, and they stay loose when the slider is pushed up too far. With the lid on it can not come out.
- **Bolts:** an M4 x 8 with an 8 mm head goes in without touching anything but its thread, 5.5 mm deep in the hub and 5.1 mm in the grip. The heads stay 1.3 mm below the white plate.
- **Handle:** goes on and turns home without touching anything, and the slider locks it.
- **Stacking:** the upper box can be lowered and turned home without touching anything. It then has 0.3 mm of play upwards.
- **Labels:** all plates slide in and out over the edge of the lid, in any position of the lid.
- **Quantities** for 3 clocks fit.
- All print files slice in Bambu Studio without warnings.

## Assumed, not tested
- The full box is not printed yet, only the test print. How flat the full-size lid and base come out shows only on the real ones.
- How long the click arms and the springs on the label plates last.
- **Weight of a stack:** the weakest place is the thread of the three bolts in the plastic. With careful values for printed PLA (10 MPa between the layers) it holds about 950 N, or 95 kg. Four boxes with parts weigh about 2 kg. This is a calculation, not a test: lift a loaded stack just above the table the first time.
- How the thicker slider runs and clicks, and how the M4 bolts hold.
- No part has arrived yet. Part sizes are typical package sizes, and LED tape is assumed to be 1.5 mm thick.
- The LetraTag's print height comes from the notes of two open-source projects for this printer, [dymo-bluetooth](https://github.com/ysfchn/dymo-bluetooth) and [dymo-letratag-200B](https://github.com/andymantell/dymo-letratag-200B). How much blank tape it leaves at the ends is not known. If a label comes out longer than 24 mm, trim it.

## Files
- `marvin2_parts_box.f3d`: Fusion design with the test print. All sizes are user parameters.
- `print/`: print files, and each part as STEP in `print/step/`
- `test-print/`: the test print
- `compartments.csv`, `labels.txt`: which part goes where, and the label texts
- `make_table.py`: writes these two lists from the parts lists of the boards
- `fusion/`: scripts that build, check and export the box. `rebuild.py` explains how to run them.
