# Parts box, version 2: the box knows its lid

**Screen, firmware, Wi-Fi, web page and updates over Wi-Fi work on the ESP32. The sensors and the printed parts are only designed and checked on the computer.** What comes before and after: [roadmap](../ROADMAP.md).

It is the [box of version 1](../README.md) with sensors in the middle. A screen in a stand beside it shows which parts are under the opening and how many there are. Names and counts are changed on a web page. It also finds parts: press "Find" on the page and the screen shows which way to turn the lid.

![Box and screen](renders/set.png)

**You keep from version 1:** base, white plate, labels, lock slider, and the same 46 compartments with the same contents. **New:** lid, centre holder and the stand.

## How it knows the position
Five infrared sensors in the centre holder stay still and look down at a ring of windows in the lid. Every click brings other windows below them, and each of the 24 positions gives a different code. So the box knows the position right after power-on, without turning the lid first.

![How the sensors find the position of the lid](renders/position_sensing.png)

- **Light in the room** doesn't count: each sensor is read with its infrared light off and on, and only the difference is used.
- **Between two clicks** nothing changes on the screen: a new position needs four equal readings, about 80 ms.
- **The limit between plastic and window** is learned for each sensor when you turn the lid once around, see [Firmware](#firmware).

## Test in this order
1. **Screen on the ESP32, on the table: works.** Tested on 2026-12-30 with the KeDei board marked 6.3, 2016/11/1 and an ESP32 board with 38 pins. A full picture takes 0.5 seconds. To test another screen:
   - Connect it with the USB cable pulled out: [diagram for a board with 38 pins](renders/screen_wiring.png). For 30 pins: `python3 firmware/tools/screen_wiring.py 30 diagram.svg`.
   - `cd firmware && pio run -e screentest -t upload -t monitor`. It needs only the ESP32 and the screen, shows nine pictures and says on the serial monitor what is wrong with the wires. `h` lists the commands.
   - **If it stays white,** check GND and L_CS first: a bad GND wire and a loose L_CS wire were the reasons here. Then type `w`, it tries all known ways to start the screen.
2. **Measure the screen board: done.** The stand is made for the KeDei board that was measured on 2026-12-30. For another board change these parameters in `fusion/build_box.py`, then build, check and export again:

   | Measure | Value | Parameter |
   |---|---|---|
   | Board, length x width | 86.14 x 56.4 mm | `pcb_l`, `pcb_w` |
   | Thickness of the bare board | 1.62 mm | `pcb_t` |
   | From the board to the front of the glass | 5.7 mm (7.3 mm with the board) | `lcd_t` |
   | Middle of the picture, from the middle of the board | about 2.7 mm to the right, 0.4 mm down | `win_x` = -2.65 (to the left), `win_y` = -0.35 (up) |

   The last line is seen from the front with the socket strips at the top. Edges around the picture: left 8.9, right 3.6, top 3.6, bottom 2.9 mm, about 0.5 mm exact. The window is 1.7 mm bigger than the picture at the left and right, and 0.8 mm at the top and bottom.

3. **Sensors.** Print `print/2_holder.3mf` and `test-print/lid_sensing.3mf` (two rings, 1 h 30 min, 41 g, in the filament of the lid). With the printed base of version 1 you need only the ring of the lid; the arrow on the holder must then point to its lock slider. Put in the sensors, turn the lid once around, and compare the position on the screen.

## Print
0.20 mm Standard, PLA, no supports, one filament per file.

| File | Time | Filament | |
|---|---|---|---|
| `print/1_lid.3mf` | 1 h 37 min | 66 g | **white or another light, solid colour**: the sensors need the light that comes back. Black and transparent don't work |
| `print/2_holder.3mf` | 39 min | 18 g | **black** or another dark, solid colour, so that no light gets to the sensors |
| `print/3_screen_stand.3mf` | 2 h 13 min | 67 g | any |
| `print/4_base_with_channel.3mf` | 7 h 36 min | 227 g | only for a new box, instead of the base of version 1 |

White plate, labels and lock slider: files 3 and 4 of [version 1](../print/).

**With the base of version 1:** stick four rubber or felt feet of about 2 mm below it, so that the ribbon cable has room. With its cable in use it must be the lowest box of a stack.

## Parts
**The box**

![Parts of the box](renders/parts_box.png)

**The stand,** seen from behind

![Parts of the stand](renders/parts_stand.png)

| To buy | Pieces | |
|---|---|---|
| ESP32 board, up to 55 x 28 mm | 1 | WROVER-E or WROOM |
| KeDei 3.5 inch screen, version 6.3 | 1 | in stock |
| Infrared sensor QRE1113GR | 5 | |
| Resistor 150 ohm | 2 | |
| Resistor 220 ohm | 1 | |
| Resistor 10 kilohm | 5 | |
| Resistor 1 kilohm | 1 | |
| NPN transistor, BC337 or 2N2222 | 1 | |
| Ribbon cable, 10 wires, 1.27 mm | about 50 cm | |
| Plug 2 x 5 for ribbon cable, and socket 2 x 5 with collar, 2.54 mm | 1 each | |
| Countersunk bolt M4 x 8 | 7 | 3 in the holder as before, 4 in the stand; holes 3.3 mm, tap M4 |
| Jumper wire with a pin at one end | 8 | for the screen; the other end is cut off and soldered to the ESP32 |
| Perfboard 40 x 17 mm | 1 | |
| Cable tie 2.5 mm | 5 | 1 in the holder, 4 in the stand |
| Thin wire, a strip of foam 1 mm | | |

## Wiring
Pins are set in [`firmware/include/config.h`](firmware/include/config.h). Leave GPIO12, 16 and 17 free.

**Screen to ESP32,** with jumper wires, names as printed on the back of the screen:

| Screen | ESP32 |
|---|---|
| 5V | 5V |
| GND, two holes | GND, use both: one bad GND wire keeps the screen white |
| CLK | GPIO18 |
| MISO | GPIO19 |
| MOSI | GPIO23 |
| L_CS | GPIO26 |
| T_CS | GPIO27, needed for the picture too, not only for touch |
| IRQ | not connected; GPIO4 is kept free for touch later |

**Ribbon cable.** In the box are only the sensors, all other parts are on the perfboard in the stand. Wire 1 is the red one.

![Sensors, ribbon cable and perfboard](renders/ribbon_wiring.png)

| Wire | In the box | In the stand |
|---|---|---|
| 1 | LEDs +: pin 1 of sensors 1, 3 and 5 | 5V |
| 2 | LEDs 1 and 2: pin 2 of sensor 1 to pin 1 of sensor 2; pin 2 of sensor 2 to this wire | over 150 ohm to the collector of the transistor |
| 3 | LEDs 3 and 4, in the same way | over 150 ohm to the collector |
| 4 | LED 5: pin 2 of sensor 5 | over 220 ohm to the collector |
| 5 | pin 4 of all sensors | GND |
| 6 | pin 3 of sensor 1 | GPIO36 (VP), and over 10 kilohm to 3.3 V |
| 7 | pin 3 of sensor 2 | GPIO39 (VN), and over 10 kilohm to 3.3 V |
| 8 | pin 3 of sensor 3 | GPIO34, and over 10 kilohm to 3.3 V |
| 9 | pin 3 of sensor 4 | GPIO35, and over 10 kilohm to 3.3 V |
| 10 | pin 3 of sensor 5 | GPIO32, and over 10 kilohm to 3.3 V |

- **Transistor:** emitter to GND, base over 1 kilohm to GPIO25. Look up the legs of yours: BC337 and 2N2222 have them in a different order.
- **Pins of the QRE1113GR:** 1 anode, 2 cathode, 3 collector, 4 emitter.
- **The 10 kilohm go to 3.3 V, never to 5 V,** or the ESP32 is damaged.

**Places of the sensors,** counted in label positions to the right from the slider:

| Sensor | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Position | 2 | 6 | 7 | 13 | 14 |

## Put it together
Solder first and press the plug on the ribbon cable, then try everything on the table: connect the cable and look at the values under "Lid sensors" on the web page. Only then glue and close.

**Where the sensor wires go:** in the middle of the holder they are soldered to the ribbon cable. It goes down through the base, leaves the box below position 22 and is plugged into the back of the stand. There the perfboard connects it to the ESP32.

![The way of the cable, box and stand cut open](renders/step_way.png)

### Box
**1. Sensors into the holder.** The picture shows the holder from below, so the positions run the other way round.

![Sensors in the holder, seen from below](renders/step_sensors.png)

- Solder four thin wires to each sensor. Push it into its pocket, face towards you, all the way in: its face is then 0.5 mm deeper than the bottom of the holder. Fix it with a drop of glue beside it, not on its face.
- Turn each sensor so that the side with the cut corner points to the middle. Then the wires lie as in the pictures.
- Lay the wires through the grooves to the middle and solder their other ends to the ribbon cable:

  ![Which pin goes to which wire of the ribbon cable](renders/sensor_wiring.png)

  | Sensor | Pin 1 | Pin 2 | Pin 3 | Pin 4 |
  |---|---|---|---|---|
  | 1 | wire 1 (red) | pin 1 of sensor 2 | wire 6 | wire 5 |
  | 2 | pin 2 of sensor 1 | wire 2 | wire 7 | wire 5 |
  | 3 | wire 1 (red) | pin 1 of sensor 4 | wire 8 | wire 5 |
  | 4 | pin 2 of sensor 3 | wire 3 | wire 9 | wire 5 |
  | 5 | wire 1 (red) | wire 4 | wire 10 | wire 5 |

- Three sensor wires meet on wire 1 and five on wire 5. Cover every joint with tape or shrink tube, so that they don't touch each other.
- Hold the cable with a cable tie through the two slots. On the other side the tie lies in a groove, so that the white plate stays flat. Cut its end off below.

**2. Cable through the base.** Put the ribbon cable through the middle of the base and lead it out below position 22, that is two positions to the left of the slider.

![Base from below with the ribbon cable](renders/step_cable.png)

- The new base has a flat channel there. Below a base of version 1 the cable lies on the table: stick on the four feet first.

**3. Close the box,** in the order of the [first picture](#parts), from below to the top:
1. Slide the lock slider into the slot of the closed position, all the way down. Later the lid keeps it in.
2. Lay the lid on the base and turn it until it clicks.
3. Put the holder on so that its arrow points to the lock slider. This is important: in another direction the sensors read a wrong position. The new base has a pin that only lets it in the right way. On a base of version 1 it fits in three directions, so look at the arrow. Screw it on with the three M4 x 8 bolts, until the heads are flush. The lid must still turn easily.
4. Press the white plate into the holder and slide the label plates into their slots.

![The arrow on the holder points to the lock slider, the pin on the base goes into the holder](renders/step_holder.png)

### Stand
**4. Screen.** Cut M4 threads into the four blocks. Slide the screen in from behind, along the slanted bottom, socket strips at the top, until the glass touches the front.

![Screen slides into the stand from behind](renders/step_screen.png)

**5. ESP32 and perfboard on the cover.** This is the inside of the cover, the side that looks at the screen.

![Inside of the cover](renders/step_cover.png)

- **Here the ribbon cable ends:** its plug goes into the socket on the perfboard. Press the plug on so that the red wire is at its small triangle, that is pin 1. Before you solder the perfboard, plug it in and measure which pin of the socket belongs to which wire.
- **From the perfboard to the ESP32 go nine wires:** 5V, GND, 3V3, GPIO25 for the transistor and GPIO36, 39, 34, 35 and 32 for sensors 1 to 5. The resistors and the transistor are in between, as in the [diagram](#wiring).
- **Solder all wires to the pins of the ESP32,** about 15 cm long. 5V and GND go to the screen and to the perfboard. Plugs are too long here: between the cover and the plugs of the screen are only 15 mm.
- Lay the ESP32 with its pins towards the cover and its USB socket to the side with the opening. Fix it with two cable ties, one beside the USB socket and one over the metal box, not at the far end: the wires of the screen need that place.
- Solder the socket to one side of the perfboard and all other parts to the other side. Put the socket through the opening of the cover from the inside and fix the board with two cable ties.
- Stick foam on the ends of the two pillars. They press the screen forward.

**6. Close the stand.** Put the eight jumper wires on the socket strips of the screen ([diagram](renders/screen_wiring.png)). Lay the wires beside the ESP32, not between the pillars and the screen. Close the cover with four M4 x 8 bolts and plug in the ribbon cable.

![Cut through the finished stand](renders/step_section.png)

The cover must close without force. If it doesn't, a wire is in the way or a plug is too long: from the back of the screen board to the end of a plug may be 23.5 mm.

## Firmware
```bash
cd firmware && pio run -t upload
```

- **Picture upside down?** It is right for the stand, with the socket strips at the top. For the other way round change `SCREEN_UPSIDE_DOWN` in `config.h`.
- **Wi-Fi:** the box opens its own Wi-Fi. Name and password are on the screen. Connect to it, open `http://192.168.4.1` and enter your Wi-Fi.
- **Web page:** then at `http://partsbox.local`. Give each box its own name there.
- **Learn the lid:** on the page under "Lid sensors", press start, turn the lid once around, press done.
- **Update over Wi-Fi:** `pio run && tools/ota.sh`, or "New firmware" on the web page with the file `.pio/build/tft35/firmware.bin`. The user is `ota`, the password then appears on the screen of the box. It takes 15 seconds. If a new firmware crashes in its first 30 seconds, the box goes back to the old one; so leave the power on for 30 seconds after an update. The screen test has no updates over Wi-Fi: after it you need the USB cable.
- **Security:** there is no password for the counts, everyone in your network can change them. The firmware can only be changed by someone who sees the screen of the box.
- **1.3 inch OLED:** `pio run -e oled13 -t upload`, wired to GPIO21 (SDA) and GPIO22 (SCL). Its place in the box is version 2.1.
- **Tests without an ESP32:** `test/run.sh` checks the catalog and the lid code and draws the screen pages. `python3 test/mock_box.py` shows the web page at `http://localhost:8123`.

![Screen while finding a part](renders/screen_find.png)
![Web page](renders/web_page.jpg)

## Checked on the computer
- All points of version 1 that still apply, once with the new base and once with the base of version 1: the lid turns freely, closed is closed, slider and stacking.
- All 24 positions read correctly in the model, also with the lid 1.5 degrees off.
- The holder fits on the new base only in the right direction, and on a base of version 1 in three.
- Sensors, their wires, the ribbon cable and all bolts fit without touching anything they should not, also with a box below.
- The screen, its jumper wires, an ESP32 board of 55 x 28 x 14 mm and the perfboard fit into the stand, and the screen can be put in. The whole picture is in the window. The stand doesn't tip over by itself. The jumper wires were not measured: 22.5 mm are free for the socket strip with a plug on it, and 1 mm more to the ESP32.
- All print files slice in Bambu Studio without supports, with only its usual note about timelapse.
- The firmware compiles for both screens. Catalog, lid code and page layout pass their tests, the web page works with the stand-in server.

## Checked on the ESP32
On 2026-12-30, without the sensors and the box: all screen pictures, setting up the Wi-Fi, the web page at `partsbox.local`, a changed count after a restart, "No box" when the ribbon cable is missing, and an update over Wi-Fi. After an update with a firmware that crashes, the box went back to the old one. Wrong counts and updates without the password are refused.

## Not tested
- The sensors with real plastic.
- The 1.3 inch OLED.
- How warm the closed stand gets. The backlight can't be switched off. On the open table the regulator of the screen stayed cool.

## Files
- `marvin2_parts_box_v2.f3d`: Fusion design; `print/step/`: the new parts as STEP
- `fusion/`: scripts that build, check and export; they use those of version 1. `rebuild.py` explains how to run them
- `firmware/`: firmware for the ESP32. The pattern of the lid is in `firmware/src/LidCode.h`, the Fusion script reads it from there
- What is in which compartment, and the label texts: [`../compartments.csv`](../compartments.csv) and [`../labels.txt`](../labels.txt), as in version 1. The firmware starts with this list
