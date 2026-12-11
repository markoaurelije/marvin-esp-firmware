#pragma once
#include <Arduino.h>

// Device settings persisted in the emulated EEPROM sector.
// Wi-Fi credentials are not stored here: the ESP8266 SDK keeps them itself.
struct Settings {
  uint8_t intensity;
  char tz[64];  // POSIX TZ string

  void load();  // falls back to defaults if nothing valid is stored
  void save();
};
