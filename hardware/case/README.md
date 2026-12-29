# MarVin2 desk case (design, not final, only the thread test is printed)

3D-printed desk case for the LED tile rev 2.3, the ESP carrier rev 2.1 with its 1 F capacitor, and our own USB-C module rev 1.0 (`hardware/usb-module`). The bolts cut their own threads in the plastic. The front has no visible window: each LED sits on its own small clear window, and thin coloured plastic covers them all.

![Front](renders/front.png)
![Back](renders/back.png)
![Inside, from behind](renders/inside.png)
![Side cut](renders/side_cut.png)

| | |
|---|---|
| Size | 89.8 wide x 57.0 high x 29.9 mm deep, leaning back 10 degrees |
| Display part | 11.1 mm thick |
| Foot | 76.9 mm wide, 9.3 mm high, with the USB module in the middle and the capacitor beside it |
| Weight | about 68 g with boards and bolts (calculated) |
| Printed parts | front shell, back part, 4 spacers: 1 hour 35 minutes, 31 g, no supports |
| Printer | Bambu Lab A1, 0.4 mm nozzle, AMS |

**The case files are not final.** The front test is still open, so don't print the case yet.

**It needs LED tile rev 2.3.** Posts of the front shell go through its four slots, 6.5 mm wide and open to the edge of the board. Rev 2.2 and older have 3.2 mm holes instead and only fit the [older version](nuts-version/README.md).

## Before you print the case
1. **Thread test: done for the posts.** On the Bambu Lab A1 the post with three dots worked best: a 2.6 mm hole, without drilling or tapping. The case now has this size. Still open is the foot: try an M3 x 8 bolt in the [block](#thread-test) too. With another printer or filament, print the test again.
2. **Print the front test** (below). It decides how many coloured layers the front gets. The case files now have 2. Best before ordering the LED tile: if you then want the LEDs even closer to the outside, only lower parts on the tile can do that.
3. **Measure how high the LEDs stand above the board**, when the LED tile is there. The case is made for 0.8 mm, parameter `led_h`. It can follow in steps of 0.2 mm. Up to 0.2 mm lower does little harm. Higher ones would bend the front a little.

## Test prints
### Thread test
`test-print/thread_test.3mf`: 22 minutes, 5 g, one filament. It shows which hole size suits your plastic. The bolts cut their own threads, so you need no drill and no tap.

![Thread test](renders/thread_test.png)
![How to test a post](renders/thread_test_steps.png)

- Four posts like the ones in the case and a block like its foot, with holes of different size. **The case has the size with three dots, 2.6 mm.**
- **Post:** turn an M3 x 5 bolt in by hand until 1.5 mm is left below its head, and take it out again. Then put a ring over the post and the strip on top, and tighten the bolt gently. The strip must sit tight and the bolt must not slip, also after five times in and out. The smooth side of the plate must stay flat, without a bump or a white mark.
- **Block:** turn a countersunk M3 x 8 bolt in until its head touches. It must not slip when you tighten it gently, and the block must not split. It has 2.53 mm (one dot) and 2.7 mm (two dots), the foot of the case has 2.6 mm. In the case only 3.3 mm of thread hold this bolt, about half as much as here.
- **If a bolt slips,** try fewer dots. **If it is too stiff or the plastic cracks,** try more. The size that works goes into the parameter `tap_d`.
- If you only have M3 x 6 bolts, stop when 2.5 mm is left, and put 1 mm of washers under the head when you tighten the strip. Then the bolt goes in as deep as an M3 x 5.
- **It can't show whether a bolt is too long:** strip and rings are as thick as normal boards, but real boards can be thinner. Step 2 of the [assembly](#assembly) checks that.

### The front of the case
`test-print/front_test.3mf` opens in Bambu Studio with two filaments: 1 = case colour, 2 = transparent. 1 hour 16 minutes, 17 g, 6 filament changes, no supports. It needs the AMS, because some layers use both filaments.

![Back of a test piece](renders/test_print_back.png)

- Three loose pieces with 1, 2 and 3 coloured layers. Holes in the strip above the LEDs give the number.
- Behind the coloured layers each has the clear windows and the walls of the case. All three are as thick as the front of the case, so the LEDs sit exactly as in the clock.
- **Use:** lay a piece on the LEDs with the smooth side up. Move it until the first and the last LED sit in the two open windows, and press it on lightly. It fits the old tile and the new one. Judge it in a dark and in a bright room: is the front closed when off, bright enough, and are the dots separate?

### Full-size pieces, lying directly on the LEDs
`test-print/front_test_flush_separators.3mf` (1 hour 24 minutes, 32 g) and `front_test_flush.3mf` (56 minutes, 27 g) hold nine loose pieces each: 1, 2 or 3 coloured with 0, 2 or 4 transparent layers. Every piece covers all 24 x 8 LEDs, so light from neighbouring LEDs doesn't disturb the comparison.
- Notches in the strip above the LEDs, seen from the front: left = coloured layers, right = transparent layers.
- The separators are 0.45 mm wide and reach 0.6 mm down between the LEDs. They clear the LEDs and solder by only 0.15 mm on paper, so print one piece first and see if it lies flat.
- These pieces are thinner than the front of the case, and their clear layers have no walls inside. If one of them looks much better than the front test above, the front of the case would have to get thinner. That needs lower parts on the LED tile.
- `make_flush_pieces.py` makes both files.

## Print settings
- `print/marvin2_case.3mf` has everything set: 0.20 mm Standard, first layer 0.2 mm too, PLA, High Temp Plate, no supports. Pick your own filaments and plate if they differ.
- Both filaments must be the same kind of plastic (PLA with PLA, or PETG with PETG), or they won't stick together.
- No filament with carbon or metal in it. It would block the antenna.
- PLA gets soft at about 55 to 60 degrees C, so limit the brightness, see [First use](#first-use). PETG has more margin.
- **Front layers, from the print bed:**

| Layer | Height | Filament |
|---|---|---|
| 1 and 2 | up to 0.4 mm | case colour |
| 3 | up to 0.6 mm | transparent behind all LEDs, case colour around them |
| 4 to 7 | up to 1.4 mm | transparent windows, case colour between and around them |
| from 8 | from 1.4 mm | case colour |

- **It needs the AMS**, because layers 3 to 7 use both filaments.

## Parts to buy, per clock
- for the boards: 4 cap head bolts **M3 x 5** (DIN 912), **not longer**, or they can push through the front
  - M3 x 6 only if they pass step 2 of the [assembly](#assembly). If they stick out too far there, put a 0.5 mm washer (DIN 433, 6 mm across) under each head and check again.
- for the USB module and the back part: 2 countersunk bolts M3 x 8 (DIN 7991, head at most 6 mm wide), **not longer**, or they push up the top of the foot
- tools: a 2.5 mm hex key for the board bolts, a 2 mm hex key for the two bolts below, and a multimeter
- 4 flat rubber feet, about 8 mm wide
- the 1 F, 5.5 V capacitor for the clock chip: CDA CE5R5105HF-ZJ, a flat disc 19 mm across and 6 mm high with a leg on each side
- thin wire (28 AWG, at most 1.2 mm thick outside): 6 x 30 mm, 4 x 12 mm and 2 x 50 mm
- insulating tape for the capacitor, and a little soft foam, 1 mm thick

## Threads for the bolts
The bolts cut their own threads, without drilling or tapping. Cut the four in the posts of the front shell ([picture](renders/posts.png)) before you put anything together:

- **Posts:** lay the front shell on its face on something soft. Turn an M3 x 5 bolt in, straight and slowly, **until 1.5 mm is left below its head. Stop there** and take it out again. In the clock it never goes deeper. The holes are 4.2 mm deep, with only 0.6 mm of plastic below them, so never use a longer bolt here.
- Blow the loose bits of plastic out. No oil.
- **Foot: don't try the two M3 x 8 bolts in the loose back part.** Without the USB module and the floor below it they go too deep and push up its thin top. They cut their threads in step 11 of the assembly.
- **Every time you put a bolt back in,** first turn it backwards until it clicks, then forwards. That way it finds its thread and doesn't cut a second one.
- About 2.6 mm of thread hold a board bolt (2.0 mm with the thickest boards) and 3.3 mm a bolt in the foot. That is enough when you tighten them gently: hold the hex key by its short end. Threads in plastic wear a little each time.

## Assembly
![Bolts](renders/bolts.png)

- **Boards:** four bolts from behind go through the carrier into the posts. They press carrier, spacers and LED tile onto the front, so the LEDs touch their windows ([cut](renders/cut_board_bolt.png)).
- **USB module and back part (the cover):** the cover clicks in under the top edge ([cut](renders/cut_click.png)). Two bolts from below go through the floor and the two holes of the USB module into the cover, so they hold both ([cut](renders/cut_cover_bolt.png)). Without the cover the module only lies in its rails.
- **Capacitor:** no bolts, it lies in its seat.

**Carrier for this case:** leave out J1, J2, J3 and the LM339 (U4), they don't fit. R11, R12, R13, R16, R17 and C9 are not needed either. For the ESP32-C3 module fit R21, not R10.

![All parts](renders/exploded.png)

1. **Carrier:** solder the light sensor so that it lies in its cut-out and looks up, at most 1.2 mm above the board's edge. Solder six thin wires, cut to 30 mm, to J3 from the back: GND, GO, EN, TXD, RXD, 5V. **Cut their ends flush on the other side now**, before the boards lie on each other, because the LED tile covers them later. Only 2.6 mm is free behind the board, so lay them flat.
2. **Check the length of the board bolts:** hold carrier, spacer and LED tile together as in the clock and put a bolt through one of the holes from behind. **On the LED side it may stick out 1.5 mm at most**, about twice the height of an LED. M3 x 5 sticks out about 0.4 mm. A bolt that sticks out more would push through the front.
3. **Wires between the boards:** lay LED tile and carrier on each other, with the four spacers between them and the upper and lower edges flush. Hold them with two clothes pegs. Solder the four wires through the cut-out at the edge: GND, 5V, SDA, SCL. Make them about 12 mm long, so that you can still open the boards a little. **Leave the NEXT PANEL pads on the tile bare:** a spacer lies on its 5V and SDA, and solder there would tilt the tile.
4. **USB module:** solder the other ends of the six wires to J12, put in from the side with the parts. The pads have the same order as J3, so no wires cross. 3V3 stays open. **Below the board the joints may stick out 0.8 mm at most.** Test the module alone before that, see its own README.
5. **Capacitor:** cover its bare metal side with insulating tape, because the open holes of J2 are right in front of it. Solder two wires, about 50 mm long, to J8 (plus) and J9 (minus) on the carrier. Shorten the capacitor's legs to about 4 mm, solder the wires to them, plus to plus, and insulate the joints. Be quick: it must not get hotter than 70 degrees C.
6. **Check with a meter before the first power-up:** no short between 5V, GND, SDA and SCL, and each of the four wires joins the same names on both boards. 5 V on SDA can destroy the LED driver. **Then test everything**, as long as you can still reach it all.
7. Lay the front shell on its face. Put the LED tile over the four posts, LEDs down. Lift the carrier a little, put a spacer over each post, and lay the carrier down.
8. Turn the four M3 x 5 bolts in from behind, each one first backwards until it clicks into its [thread](#threads-for-the-bolts). Tighten them crosswise and gently, just until the panel sits firmly. **If a bolt gets stiff before its head touches the carrier, stop and take it out.** Blow the hole out and check the bolt's length (step 2). Don't force it: there is only the thin front behind it.
9. Stand the front shell on its base. Put the USB module in from behind, USB-C to the back and higher than the end with the wires. Lower that end first, just behind the rails, so that its solder joints don't catch on the two pads for the bolts. Then lay the module flat and push it forward as far as it goes. Lay its wires in flat loops over it, away from the USB-C socket ([picture](renders/usb_wires.png)).
10. Lay the capacitor into the round seat beside the USB module, with its plus leg next to the module. No glue. Push the spare wire forward under the boards. No wire may lie on top of the capacitor, because the back part would pinch it there. Lay a bit of the soft foam on top, because a normal capacitor has 0.7 mm of play. Don't squeeze it.
11. Slide the back part in along the base until it clicks. From below, look through the two holes in the floor and move the USB module until its holes are in the middle. Turn the two countersunk M3 x 8 bolts in, straight and slowly. The first time they cut their threads, so press a little. Stop when the heads are flush with the floor.
12. Rubber feet: one near each corner of the base, not over the two bolts.

To open it, pull out the USB cable, remove the two bolts below and pull the back part straight back. Everything else stays in the front shell.

## First use
**Limit the brightness:** keep the LED driver's register GCC at 161 or lower until you have measured how warm the closed clock gets. The driver sits right behind 0.6 mm of plastic, in the middle below the LEDs, and PLA gets soft at about 55 degrees C. GCC 161 is as bright as the old tile.

## How it is built
- **Boards:** about 1.4 mm apart, the carrier's parts face the back.
- **Spacers:** plastic rings around the posts, 1.4 mm thick. They lie on bare 5V and SDA pads of the LED tile (J4, NEXT PANEL) and on tracks of the carrier, so never use metal ones or filament with carbon or metal.
- **Posts:** 6 mm thick. They end 0.4 mm in front of the carrier, so the bolts really press on the boards, and they centre the LED tile to 0.25 mm.
- **Upper right corner:** the LED tile has no board to the right of the post. A small block on the front shell supports the spacer there, so it can't tip ([picture](renders/corner_support.png)). It ends 0.2 mm short of the back of the tile, so the spacer still presses on the tile.
- **Foot:** holds the USB module level, so the plug sits flat above the desk. It also keeps the clock from tipping over. The module lies below the carrier, with 1.3 mm between its chip and the carrier's edge, so that a wire can pass there.
- **Capacitor:** lies in a 0.6 mm deep seat in the floor, just behind the carrier ([cut](renders/side_cut_capacitor.png)). There is 0.7 mm of air above a normal one (6.0 mm high) and 0.2 mm above the tallest one that fits (6.5 mm). Its upper front edge is only about 0.5 mm behind the carrier and the open holes of J2, so its bare metal side needs insulating tape.
- **Plugging force:** goes through the two bolts into the floor and the back part, not into the wires. The USB-C socket ends 0.2 mm inside the back.
- **Back:** pin holes for RST and FLASH, a hole for the power LED, air slots. The light sensor looks out of the top.
- **Antenna:** only plastic around it. The nearest bolt is 19 mm away.
- **LEDs and front:** the LEDs touch clear windows, 1 mm thick, with 0.4 mm of coloured plastic in front ([close-up](renders/led_windows.png)). Coloured walls between the windows keep each LED's light in its own cell. The parts below the matrix don't allow a thinner front.
- **Stray light:** fillers along the zig-zag edges and a rib in the recess keep LED light away from the light sensor and the slots.

## Checked on the computer
With the 3D models of all three boards, LED tile rev 2.3, carrier rev 2.1 and USB module rev 1.0, and simple blocks for the parts that have none:
- No collisions between case, boards, bolts, USB module and plug. The 3D file shows an ESP-12E; the check also uses the bigger metal shield of the ESPC3-12.
- Everything goes in, in the order above: the LED tile over the posts (also 0.2 mm off to a side), the spacers, the carrier, the bolts, the module, the capacitor, then the back part. The back part touches only the click ridges, just before the end, and no wire. The bolts in the foot pass through the holes of the module. A hex key reaches all bolts.
- **Boards of 1.44 to 1.76 mm fit**, because JLCPCB allows 10 % more or less than 1.6 mm. In the worst case (thinnest boards, longest M3 x 5 bolt, 5.24 mm) 0.6 mm stays free in front of the bolt. With the thickest boards and the shortest bolt, 2.0 mm of thread still hold it, and nothing touches the back part. The USB module may also be 10 % thinner or thicker.
- **USB wires:** six wires of 30 mm, 1.2 mm thick, lie in flat loops over the module without touching anything, and the back part goes on. They end 4 mm in front of the USB-C socket. 30 mm is also enough to put the module in from behind.
- The spacers press the LED tile onto the front on 21 mm² each, at the upper right on 14 mm², just above the first LEDs.
- The capacitor was checked at its largest size, 19.5 mm across and 6.5 mm high, with legs and wires.
- It tips over only past 28 degrees forwards or 35 degrees backwards.
- Walls are 1.6 mm. Thinner on purpose: 0.6 mm below the threads in the posts, over the parts below the matrix, behind the ESP module and around the pockets for the bolt heads. 0.8 mm above the bolts in the foot and below the USB-C socket. 1.0 mm behind the USB module, or the case would be deeper.
- All print files slice without supports or warnings, and 3MF and STEP files show the same parts.
- **Light, simulated:** 1 % of an LED's light ends up outside its own cell with a dark case colour, 4 % with a light one. In the earlier version, with an air gap in front of the LEDs, it was 3 to 17 %. An LED that sits 0.3 mm off its window is about 15 % darker, but still keeps more than 92 % in its cell.

![Simulated front, before and now](renders/light_simulation.png)

## Assumed, not tested
- **The USB module was never built.** Its size comes from its board files. The 3D file shows a similar USB-C socket, not the TYPE-C-31-M-12 from its parts list. A shop lists that one as 3.26 mm high, and the opening takes up to 3.5 mm. The solder joints of the wires are assumed: 1.0 mm high above the board, 0.8 mm below.
- How bright and how even the light is behind the plastic, and its colour. The simulation uses typical values for the plastic and the LEDs.
- How well the bolts hold in the foot, and how long all the threads last. Only the posts are tested.
- How well the strip below the USB-C socket prints. It hangs free over 16 mm and may sag 0.4 mm before it touches the module.
- How flat the front comes out.
- Wi-Fi range, temperature, printed clearances and how firmly the back part clicks in.
- The size of the ESPC3-12's metal shield was scaled from its datasheet photo (+/- 0.3 mm). The heights of the buttons and the fuse F1 come from datasheets, the light sensor's is a typical value.
- The capacitor's size comes from its datasheet. There is no 3D model of it.
- LED height: 0.8 mm nominal, but the datasheet allows 0.25 mm more. Such tall LEDs would push the front out by as much, so measure them first.

## Files
- `marvin2_case.f3d`: Fusion design with all three boards and the test prints (hidden). All sizes are user parameters.
- `print/`: the case as 3MF, and each part as STEP
- `test-print/`: the thread test and the front tests
- `nuts-version/`: the older version with bolts and nuts, for an LED tile with 3.2 mm holes
- `fusion/`: scripts that build and export both versions. `rebuild.py` explains how to run them. They also need the 3D files of the boards and of the USB module.
