#pragma once
#include <stdint.h>

// ---- Wiring (tile IN header, through a 3.3 V -> 5 V level shifter) ----
// DIN and CLK use hardware SPI: GPIO13 (MOSI) and GPIO14 (SCK). These are fixed.
// LOAD is a plain GPIO used as chip-select.
// Was GPIO15 (D8), but that is a boot-strap pin held low by the board's
// pull-down, and LOAD never went high. GPIO16 is not a strap pin.
constexpr uint8_t PIN_LOAD = 16;  // D0 on D1 mini / NodeMCU

// ---- RTC (PCF8563 on the tile, via the OUT header) ----
// OUT.3 = SCL, OUT.4 = SDA (J_RTC bridged to SDA). Needs 4.7 k pull-ups to 3.3 V.
// GPIO4/5 are the ESP8266's default I2C pins (D2/D1 on D1 mini / NodeMCU).
constexpr uint8_t PIN_RTC_SDA = 4;  // D2
constexpr uint8_t PIN_RTC_SCL = 5;  // D1
// An RTC time before this year is treated as unset.
constexpr int RTC_MIN_YEAR = 2025;

// ---- Display geometry ----
constexpr uint8_t NUM_CHIPS = 3;               // IC1 (left) .. IC3 (right)
constexpr uint8_t NUM_COLS  = NUM_CHIPS * 8;   // 24

// ---- SPI ----
constexpr uint32_t SPI_HZ = 100000;  // 100 kHz; MAX7221 handles up to 10 MHz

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

// ---- Orientation fixes ----
constexpr bool FLIP_X = false;
constexpr bool FLIP_Y = false;
