# MarVin2 clock firmware (ESP8266 and ESP32): plan

## Goal
An ESP8266 or an ESP32 (WROVER-E) drives the MarVin2 LED tile directly: 24 × 8 LEDs on 3 chained MAX7221 chips.
- Wi-Fi is configured from a serial terminal over USB.
- After connecting, the device syncs time over NTP and shows the current time.
- Design context (wiring, LED mapping, power): `../LED_module/HANDOVER.md`.

## Hardware
| Tile pin | Signal | ESP8266 | ESP32 WROVER-E | Notes |
|---|---|---|---|---|
| IN.1 | VCC 5 V | 5 V rail | 5 V / VIN | Shared with the ESP board's 5 V input |
| IN.2 | LOAD | GPIO16 (D0) | **GPIO27** | Software chip-select. On the WROVER-E, GPIO16 and 17 belong to the PSRAM. On the ESP8266 it was moved off GPIO15 (D8): that boot-strap pin's pull-down kept LOAD from ever going high |
| IN.3 | DIN | GPIO13 (D7) | GPIO13 | Hardware SPI MOSI |
| IN.5 | CLK | GPIO14 (D5) | GPIO14 | Hardware SPI SCK |
| IN.6 | GND | GND | GND | |
| OUT.3 | RTC SCL | GPIO5 (D1) | GPIO5 | 4.7 kΩ pull-up to 3.3 V |
| OUT.4 | RTC SDA | GPIO4 (D2) | GPIO4 | 4.7 kΩ pull-up to 3.3 V |

- **ESP32:** leave GPIO12 unconnected. If it is high at boot, the chip selects the wrong flash voltage and doesn't start.

- If your board uses other pins, change them in `include/config.h`.
- **Logic level:** the ESP drives 3.3 V, and the MAX7221 wants 3.5 V minimum for a high. This usually works. If the display shows garbage, add a 74AHCT125 powered from 5 V.
- **Power:** with all LEDs on, the tile can draw about 1 A. Over USB, keep `DEFAULT_INTENSITY` low (it defaults to 1 of 15).

## Toolchain
- **Builds run in Docker.** The image is `marvin-pio`, defined in `Dockerfile`: native arm64 Linux with PlatformIO 6.1.18.
  - Why: the macOS xtensa toolchain is x86_64-only and would need Rosetta.
  - The PlatformIO packages are cached in the Docker volume `marvin-pio-cache`.
- **Flashing and the serial monitor run on macOS** with the pyenv virtualenv `marvin2-esp` (esptool, pyserial). Docker on macOS can't reach USB serial devices.
- Commands:
  - `./build.sh` builds.
  - `./build.sh flash` builds and flashes over USB.
  - `./build.sh ota` builds and flashes over Wi-Fi (see stage 7).
  - `./build.sh monitor` opens the serial monitor.
  - `./build.sh all` does all three.
  - Put `BOARD=esp32` in front for the ESP32, for example `BOARD=esp32 ./build.sh flash`. The default is the ESP8266.
- The port is auto-detected (`/dev/cu.usbserial-*` and similar). Override it with `PORT=...`.
- `backup/original-flash.bin` is a full 4 MB dump of the firmware the board had before. Restore it with `esptool write-flash 0x0 backup/original-flash.bin`.

## Firmware layout
| File | Purpose |
|---|---|
| `include/config.h` | Pins, chip count, SPI speed, intensity, orientation flips |
| `src/Max7221Chain.*` | Low-level driver: init, register writes, 24-column framebuffer, flush |
| `src/font5x7.h` | ASCII 5×7 font, column-major, bit 0 = top row |
| `src/TextRenderer.*` | Draws static and scrolling text into the framebuffer |
| `src/Platform.h` | Differences between the ESP8266 and ESP32 cores |
| `src/BleSensor.*` | Room temperature from a Xiaomi BLE sensor (ESP32) |
| `src/main.cpp` | Startup and the main loop |

### Display mapping (from HANDOVER.md)
- Framebuffer column `c` (0–23, left to right) maps to chip `c / 8` and digit register `1 + c % 8`. Bit `r` is row `r`, with 0 at the top.
- One flush is 8 LOAD pulses, one per digit. Each pulse shifts 48 bits, and the first 16 bits land in IC3 (the right third).

## Stages

### Stage 1: "Hello" (done 2026-12-11)
- Init the chips, then all LEDs on for 1 s at low intensity (power and short check).
- Sweep a single lit column left to right, then a single row top to bottom. This verifies orientation.
  - If the sweep runs the wrong way, set `FLIP_X` / `FLIP_Y` in `config.h`.
- Scroll "Hello" forever.
- Log each step on serial at 115200 baud.
- **Done when:** you confirm the sweeps run left→right and top→bottom, and "Hello" reads correctly.

### Stage 2: serial console + Wi-Fi (done 2026-12-11)
- Line-based commands over USB serial (115200 baud, newline-terminated):
  - `help`
  - `wifi scan`
  - `wifi set <ssid> <password>` (quotes allowed for spaces)
  - `wifi status`
  - `wifi forget`
  - `bright <0-15>`
  - `tz <POSIX TZ string>`
  - `reboot`
- Credentials are persisted with the ESP8266 SDK's own storage (`WiFi.persistent(true)`). Brightness and TZ are stored in the emulated EEPROM (`src/Settings.cpp`).
- Debug commands from stage 1 remain: `test on|off`, `fill`, `clear`, `sweep`, `pin load|din|clk|off`, `run`.
- On boot, the device auto-connects if credentials are stored. Otherwise it scrolls "WiFi?" and waits for commands.
- The display shows the state: connecting animation, "OK" plus the IP scrolled once, or an error.

### Stage 3: NTP + clock (done 2026-12-11)
- `configTime(TZ, "pool.ntp.org", "time.google.com")`. The default TZ is `CET-1CEST,M3.5.0,M10.5.0/3` (Croatia); change it with `tz`.
- Until the first sync, show `--:--`.
- Then show `HH:MM`, using a compact 4×7 digit font so it fits in 24 columns. The colon blinks once a second.
  - Possible extras: date scrolled every minute, `time` command on serial.
- Re-sync uses the SDK default (hourly). Wi-Fi reconnects automatically.

### Stage 4: web control page (done 2026-12-11)
- `http://marvin2.local/` (mDNS) or the IP shown on serial and on the display at connect.
- Page: live clock and Wi-Fi info, message (once / loop / stop), brightness slider, time zone with presets.
- JSON API: `GET /api/status`; `POST /api/msg` (`text`, `loop=0|1`), `/api/stop`, `/api/bright` (`value`), `/api/tz` (`tz`).
- Code: `src/WebUi.cpp` (page in PROGMEM). Serial and web both call the actions in `src/App.h`.
- No authentication; anyone on the LAN can use it.

### Stage 5: Wi-Fi setup fallback (done 2026-12-11)
- **When the setup network opens:**
  - right away if no Wi-Fi is stored;
  - 60 s after boot if no connection was made (`AP_FALLBACK_MS`);
  - after `wifi forget`, or manually with `wifi ap on`.
- **The setup network:** open network `MarVin2-XXXX` (last MAC digits) at 192.168.4.1.
  - It works as a captive portal: DNS answers every name, and unknown URLs redirect to the page, so phones pop it up.
  - Set `AP_PASSWORD` in `config.h` (8+ chars) to require a password.
- **The page:** a setup banner and a Wi-Fi section with a scan list (strongest first, lock icon = secured), a password field and Connect.
  - The Wi-Fi section is always available, also in normal mode.
- **Retrying the stored network:** while the AP is up, the device retries the stored network only when no client is connected to the AP, so the router coming back after a power cut still recovers the clock.
  - In all modes, the station retries explicitly every 15 s while disconnected.
- **After connecting:** the AP stays up 30 s (`AP_LINGER_MS`), then closes.
- Code: `src/WifiSetup.cpp`.

### Stage 6: PCF8563 RTC (done, tested on hardware)
- **Wiring:** bridge J_RTC to SDA, then OUT.3 (SCL) → D1/GPIO5 and OUT.4 (SDA) → D2/GPIO4, with 4.7 kΩ pull-ups to 3.3 V on both lines (the tile has none). IN.4 is not connected, so the RTC is only reachable on OUT. With J_RTC on SDA, tiles can't be chained.
- **At boot:** probe address 0x51. The RTC time is used only if the chip ACKs, the read succeeds, the oscillator isn't stopped, the VL (low-voltage) flag is clear and the date is sane (year ≥ `RTC_MIN_YEAR`). Otherwise boot continues exactly as before (`--:--` until NTP).
- **After every NTP sync** (hourly, the ESP8266 core's SNTP default), the time is written to the RTC as UTC. The write happens in `loop()`, not in the SNTP callback. The time zone stays in firmware.
- While offline with a valid time and stored Wi-Fi credentials, the clock is shown instead of the setup-network scroll.
- Serial: `rtc` (status, time, offset from the system clock), `rtc sync` (write now). `/api/status` adds `timeSource` (`rtc`/`ntp`/`none`) and `rtc` (chip answered).
- Code: `src/Rtc.cpp`, pins in `include/config.h`.

### Stage 7: updates over Wi-Fi (done 2026-12-22)
- **Once per device, over USB:** `./build.sh ota-setup` generates a random password, keeps it in `.ota-password` (not in git) and stores a hash of it on the device.
- **Then:** `./build.sh ota` builds, uploads to `marvin2.local` (or `HOST=...`) and waits until the device reports the new firmware. Or open `http://marvin2.local/update` in a browser and upload `firmware.bin` (user `ota`).
- Updates are refused until a password is set, and it can only be set over USB: `ota`, `ota password <pw>`, `ota off`.
- The password is never sent in the clear (HTTP digest auth), but the firmware is.
- A damaged, incomplete or wrong file is rejected and the running firmware stays. `ota` always sends an MD5; the browser form doesn't, so there only the image header is checked.
- **No automatic rollback:** a firmware that is intact but broken (crashes, no Wi-Fi) has to be replaced over USB.
- The display shows a progress bar while the update arrives.
- `/api/status` adds `fw` (MD5 of the running `firmware.bin`) and `ota` (updates on/off).
- Code: `src/Ota.cpp`.

### Stage 8: ESP32 port (runs on a board since 2026-12-23; OTA not confirmed yet)
- One code base with two PlatformIO environments, `esp8266` and `esp32`. The features are the same.
- The ESP32 build uses the generic 4 MB board with two app partitions. The PSRAM isn't used.
- Settings and Wi-Fi credentials are stored per board, so the ESP32 needs its own `wifi set` and `ota-setup`.
- The ESP32 toggles pins much faster than the ESP8266, so the driver pauses 10 µs around each LOAD edge (`LOAD_SETTLE_US`) to suit the carrier's LM339. `spi <Hz>` on serial changes the clock until reboot.
- A flickering display together with an RTC that doesn't answer was a faulty GND wire on the prototype.
- If flashing fails with serial noise, use a lower speed: `BAUD=230400`.
- `backup/esp32-original-flash-4MB.bin` is the first 4 MB (of 16) of what the ESP32 board had before.
- The ESP32's web server can't check digest logins against a stored hash, so `src/DigestAuth.cpp` does it.
- Its `server.on()` with an upload callback crashes on a POST that isn't multipart, so `src/Ota.cpp` registers its own handler.
- `/api/status` adds `chip`. `./build.sh ota` compares it with `BOARD` and refuses a mismatch. The browser form has no such check.
- Both boards call themselves `marvin2.local`. If both are on, use `HOST=<IP>`.

### Stage 9: room temperature over BLE, ESP32 only (done 2026-12-23)
- Source: a Xiaomi "Temperature and Humidity Monitor 2" (LYWSD03MMC) with its original firmware. Its broadcasts are encrypted, but it gives temperature, humidity and battery voltage over a plain connection, without pairing.
- A background task finds the sensor with the strongest signal (after each boot, and again after 3 failed readings), then connects every 5 minutes. A reading older than 20 minutes is dropped.
- Pitfalls: the sensor broadcasts only about every 2 s, so the scan has to listen all the time. And don't send task notifications to the BLE task: NimBLE uses them itself.
- **Display:** the temperature replaces the clock for 4 s in every 15 s (`TEMP_SHOW_S`, `TEMP_PERIOD_S` in `config.h`). Without a reading, only the clock shows.
- Serial: `temp`, `temp now`. `/api/status` adds `room` and `heap`, and the web page shows temperature and humidity.
- BLE pauses during updates over Wi-Fi.
- The ESP32 build now uses two app partitions of 1.9 MB (`min_spiffs.csv`). A board flashed before this needs one flash over USB; its settings and Wi-Fi survive.
- Code: `src/BleSensor.cpp`, with the NimBLE-Arduino library.

### Later (optional)
- An auto-brightness schedule.
