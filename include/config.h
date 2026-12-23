#pragma once
#include <stdint.h>

// ---- Wiring (tile IN header, through a 3.3 V -> 5 V level shifter) ----
// DIN and CLK use hardware SPI. On the ESP8266 these two pins are fixed.
constexpr uint8_t PIN_DIN = 13;  // MOSI, D7 on D1 mini / NodeMCU
constexpr uint8_t PIN_CLK = 14;  // SCK, D5
// LOAD is a plain GPIO used as chip-select.
#ifdef ESP32
// Not GPIO16/17: the WROVER-E uses those for its PSRAM. Keep GPIO12 unconnected
// too: it is a boot-strap pin that selects the flash voltage.
constexpr uint8_t PIN_LOAD = 27;
#else
// Was GPIO15 (D8), but that is a boot-strap pin held low by the board's
// pull-down, and LOAD never went high. GPIO16 is not a strap pin.
constexpr uint8_t PIN_LOAD = 16;  // D0
#endif

// ---- RTC (PCF8563 on the tile, via the OUT header) ----
// OUT.3 = SCL, OUT.4 = SDA (J_RTC bridged to SDA). Needs 4.7 k pull-ups to 3.3 V.
// GPIO4/5 are the ESP8266's default I2C pins (D2/D1 on D1 mini / NodeMCU).
// The ESP32 can use any pins, so it keeps the same ones.
constexpr uint8_t PIN_RTC_SDA = 4;  // D2
constexpr uint8_t PIN_RTC_SCL = 5;  // D1
// An RTC time before this year is treated as unset.
constexpr int RTC_MIN_YEAR = 2025;

// ---- Display geometry ----
constexpr uint8_t NUM_CHIPS = 3;               // IC1 (left) .. IC3 (right)
constexpr uint8_t NUM_COLS  = NUM_CHIPS * 8;   // 24

// ---- SPI ----
constexpr uint32_t SPI_HZ = 100000;  // 100 kHz; MAX7221 handles up to 10 MHz
// Pause around each LOAD edge. The carrier's LM339 level shifter needs about 1 us per
// edge, and the ESP32 can toggle LOAD faster than that between digits.
constexpr uint32_t LOAD_SETTLE_US = 10;

// ---- Defaults (changeable at runtime over serial, stored in flash) ----
// Brightness 0..15. Keep it low when powered from USB: the full tile can draw about 1 A.
constexpr uint8_t DEFAULT_INTENSITY = 1;
// POSIX TZ string. Central Europe with daylight saving time.
constexpr const char* DEFAULT_TZ = "CET-1CEST,M3.5.0,M10.5.0/3";

constexpr const char* NTP_SERVER_1 = "pool.ntp.org";
constexpr const char* NTP_SERVER_2 = "time.google.com";
constexpr const char* HOSTNAME = "marvin2";

// ---- Wi-Fi setup fallback (access point + captive portal) ----
// Opened if no Wi-Fi is stored, or no connection is made this long after boot.
constexpr uint32_t AP_FALLBACK_MS = 60000;
// After joining a network from the setup page, keep the AP up this long.
constexpr uint32_t AP_LINGER_MS = 30000;
constexpr const char* AP_SSID_PREFIX = "MarVin2";  // + last 4 hex digits of the MAC
// Empty = open network. Set 8+ characters to require a password.
constexpr const char* AP_PASSWORD = "";

constexpr uint16_t SCROLL_STEP_MS = 60;

// ---- Room temperature (ESP32 with a Xiaomi BLE sensor, see BleSensor.h) ----
// It replaces the clock for TEMP_SHOW_S seconds in every TEMP_PERIOD_S.
constexpr int TEMP_PERIOD_S = 15;
constexpr int TEMP_SHOW_S = 4;

// ---- Orientation fixes ----
constexpr bool FLIP_X = false;
constexpr bool FLIP_Y = false;
