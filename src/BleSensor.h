#pragma once
#include <Arduino.h>

// Room temperature from a Xiaomi "Temperature and Humidity Monitor 2" (LYWSD03MMC)
// over BLE. ESP32 only: on the ESP8266 there is never a reading.
//
// The sensor's broadcasts are encrypted, but with its original firmware it gives the
// values to anyone who connects. A background task finds the strongest such sensor,
// then connects briefly every few minutes, to spare the sensor's coin cell.
namespace blesensor {

struct Reading {
  int16_t centiC;    // temperature in 0.01 degC
  uint8_t humidity;  // %
  uint16_t batteryMv;
  uint32_t ageS;     // seconds since it was read
};

void begin();
// False if there is no reading, or the last one is too old to show.
bool latest(Reading& out);
String address();             // of the sensor in use, "" = none found yet
void readNow();               // don't wait for the next scheduled reading
void setPaused(bool paused);  // no new BLE activity, e.g. during a firmware update

}  // namespace blesensor
