# Parts box: roadmap

| Version | What it does | State |
|---|---|---|
| **1. Box** | Turning lid, 46 compartments, printed labels, stacking, carrying handle. No electronics. | Base is printing. Files: this folder |
| **2. Box that knows its lid** | A screen beside the box shows what is under the opening and how many are left. The parts catalog is edited on a web page. | Designed, not tested yet. Files: [`v2/`](v2/) |
| **2.1 Screen in the box** | A 1.3 inch screen with buttons in the white plate instead of the stand | Planned. Firmware for the screen is ready |
| **3. Box that turns itself** | Pick a part, and a motor turns the lid to it | Planned |

**The compartments of version 1 stay as they are:** they use the space best. Electronics have to fit around them. From version 2 on there is no carrying handle.

## Version 2: screen beside the box, web catalog
The screen only shows. Everything is changed on the web page.

| Topic | Decision | Why |
|---|---|---|
| Box | As version 1. Only the lid and the centre holder are new | The printed base, the white plate, the labels and the slider can stay |
| Screen | KeDei 3.5 inch, in a stand beside the box, leaning back 30 degrees | In stock and easy to read. It takes no room in the box |
| Electronics | The ESP32 sits in the stand. In the box are only 5 small sensors and wires | Short wires between ESP32 and screen; the box stays light and simple |
| Connection | Ribbon cable, 10 wires, with a plug at the stand | The box also works without it, as version 1 |
| Way of the cable | Flat below the base, from the middle to position 22. A new base has a 1.6 mm channel for it; the printed one gets four stick-on feet | The cable never crosses the lid |
| Lid position | 5 infrared sensors in the holder look down at windows in the lid. All 24 patterns are different | Known right after power-up, nothing touches the lid, no magnets |
| Misreading | Neighbouring positions differ in at least 2 sensors; 8 of the 32 patterns are not used | A lid between two clicks is not taken for the next compartment |
| Power | USB to the stand | The backlight of this screen is always on, a battery would last hours only |
| Catalog | `compartments.csv` is built in as the start. Changes are stored in the ESP32 and survive a power cut. The page loads and saves the CSV | One list for the labels, the box and the page |
| Finding a part | "Find" on the page: the screen shows which way and how many clicks to turn | Version 3 only has to add the motor |
| Stacking | Works, also together with version 1. A base without the channel must be the lowest one if its cable is used | Only the top box can be opened anyway |

## Version 2.1: 1.3 inch screen in the box
- The screen and three buttons go into the white plate. About 80% of the plate stays free.
- The ESP32 moves into the hollow middle below it: there is room for a board of 55 x 28 mm.
- The same ribbon cable then brings only the power, so base and lid don't change. Only the holder and the white plate are new.
- Ready now: the driver and a page layout for 128 x 64 pixels. The firmware is chosen with one word when it is built.
- To do: holder and plate, buttons in the firmware, a small adapter from USB to the ribbon cable.

## Version 3: motor
| Topic | Plan | To be decided or tested |
|---|---|---|
| Drive | Small geared motor in the hollow middle, with a pinion on a toothed ring at the inside of the lid | The pinion has to get through the wall of the hub, so this needs a new base. First weigh with a kitchen scale how hard the lid is to turn |
| Motor type | First choice: N20 gear motor with a driver. The position comes from the 5 sensors, so no stepper and no homing | Noise; whether motor, ESP32 and 1.3 inch screen fit together |
| Turning by hand | Must stay possible: slipping clutch, or a gear that can be turned backwards | Which one |
| Clicks | The three click arms get softer or go away; the motor would have to push through every click | The lock slider then has to hold the lid closed |
| Stopping exactly | The sensors only say which position it is. A sixth sensor at the edge of a window finds the middle of it | Whether the 5 sensors are enough when read as analog values |
| Safety | Low force, stop when the lid doesn't move, never start with the lock slider up. A finger or a part in the opening must stop it | The slider position needs a switch |
| Power | Its own thicker cable, 5 V. A motor start must not reset the ESP32 | Capacitor or separate supply |

What version 2 already prepares: the lid position, and "find" with direction and number of clicks.
