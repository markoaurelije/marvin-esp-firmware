# Parts box, version 2: the box knows its lid

**Screen, firmware, Wi-Fi, web page and updates over Wi-Fi work on the ESP32. The sensors and the printed parts are only designed and checked on the computer.** What comes before and after: [roadmap](../ROADMAP.md).

It is the [box of version 1](../README.md) with sensors in the middle. A screen in a stand beside it shows which parts are under the opening and how many there are. Names and counts are changed on a web page. It also finds parts: press "Find" on the page and the screen shows which way to turn the lid.

![Box and screen](renders/set.png)

**You keep from version 1:** base, white plate, labels, lock slider, and the same 46 compartments with the same contents. **New:** lid, centre holder and the stand.

## Test in this order
1. **Screen on the ESP32, on the table: works.** Tested on 2026-12-30 with the KeDei board marked 6.3, 2016/11/1 and an ESP32 board with 38 pins. A full picture takes 0.5 seconds. To test another screen:
   - Connect it with the USB cable pulled out: [diagram for a board with 38 pins](renders/screen_wiring.png). For 30 pins: `python3 firmware/tools/screen_wiring.py 30 diagram.svg`.
   - `cd firmware && pio run -e screentest -t upload -t monitor`. It needs only the ESP32 and the screen, shows nine pictures and says on the serial monitor what is wrong with the wires. `h` lists the commands.
   - **If it stays white,** check GND and L_CS first: a bad GND wire and a loose L_CS wire were the reasons here. Then type `w`, it tries all known ways to start the screen.
2. **Measure the screen board.** Measured on 2026-12-30. **The board is bigger and thicker than the stand was drawn for: change the stand in Fusion and export again before printing it.**

   | Measure | Used now | Measured | Parameter |
   |---|---|---|---|
   | Board, length x width | 85.4 x 55.6 mm | **86.14 x 56.4 mm** | `pcb_l`, `pcb_w` |
   | Thickness of the bare board | 1.6 mm | 1.62 mm | `pcb_t` |
   | From the board to the front of the glass | 4.0 mm | **5.7 mm** (7.3 mm with the board) | `lcd_t` |
   | Middle of the picture, from the middle of the board | in the middle | **about 2.7 mm to the right, 0.4 mm down** | `win_x` = -2.65 (to the left, seen from the front), `win_y` = -0.35 (up) |

   The last line is seen from the front with the socket strips at the top. Edges around the picture: left 8.9, right 3.6, top 3.6, bottom 2.9 mm, about 0.5 mm exact.

3. **Sensors.** Print `print/2_holder.3mf` and `test-print/lid_sensing.3mf` (two rings, 1 h 30 min, 41 g, in the filament of the lid). With the printed base of version 1 you need only the ring of the lid. Put in the sensors, turn the lid once around, and compare the position on the screen.

## Print
0.20 mm Standard, PLA, no supports, one filament per file.

| File | Time | Filament | |
|---|---|---|---|
| `print/1_lid.3mf` | 1 h 37 min | 66 g | **white or another light, solid colour**: the sensors need the light that comes back. Black and transparent don't work |
| `print/2_holder.3mf` | 39 min | 18 g | **black** or another dark, solid colour, so that no light gets to the sensors |
| `print/3_screen_stand.3mf` | 2 h 9 min | 63 g | any |
| `print/4_base_with_channel.3mf` | 7 h 36 min | 227 g | only for a new box, instead of the base of version 1 |

White plate, labels and lock slider: files 3 and 4 of [version 1](../print/).

**With the base of version 1:** stick four rubber or felt feet of about 2 mm below it, so that the ribbon cable has room. With its cable in use it must be the lowest box of a stack.

## Parts
| Part | Pieces | |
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
| Perfboard 40 x 17 mm, thin wire, 8 jumper wires, cable ties 2.5 mm, a strip of foam 1 mm | | |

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

**Ribbon cable.** In the box are only the sensors, all other parts are on the perfboard in the stand.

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

- **Transistor:** emitter to GND, base over 1 kilohm to GPIO25.
- **Pins of the QRE1113GR:** 1 anode, 2 cathode, 3 collector, 4 emitter.
- **The 10 kilohm go to 3.3 V, never to 5 V,** or the ESP32 is damaged.

**Places of the sensors,** counted in label positions to the right from the slider:

| Sensor | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Position | 2 | 6 | 7 | 13 | 14 |

## Put it together
![Parts of the box](renders/parts.png)
![Holder from below](renders/holder_from_below.png)

**Box**
1. Solder thin wires to the sensors. Push each one into its pocket in the bottom of the holder, face down, all the way in: its face is then 0.5 mm deeper than the bottom. Fix it with a drop of glue. Seen from below, the positions run the other way round.
2. Lay the wires through the grooves to the middle and solder them to the ribbon cable. Hold the cable with a cable tie through the two slots; the tie lies in the groove below the white plate.
3. Slider, lid and holder go on as in version 1. The holder fits in three directions, only one is right: a line through the two slots for the cable tie must point to positions 4 and 16.
4. Lead the cable flat below the base to position 22 and out.

![Stand from behind](renders/stand.png)

**Stand**
1. Cut the M4 threads in the four blocks.
2. Slide the screen in from behind, along the slanted bottom, socket strips at the top. Its lower edge goes below the slanted bottom.
3. Fix the ESP32 on the inside of the cover with cable ties, its USB socket to the side with the opening. Fix the perfboard above it, with the socket in the opening of the cover.
4. Stick foam on the two pillars, connect the jumper wires, close the cover with four bolts.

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
- Sensors, their wires, the ribbon cable and all bolts fit without touching anything they should not, also with a box below.
- The screen, its jumper wires, an ESP32 board of 55 x 28 x 14 mm and the perfboard fit into the stand, and the screen can be put in. The stand doesn't tip over by itself.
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
