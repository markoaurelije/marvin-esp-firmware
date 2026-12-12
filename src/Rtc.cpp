#include "Rtc.h"
#include <Arduino.h>
#include <Wire.h>
#include "config.h"

namespace rtc {
namespace {

constexpr uint8_t ADDR = 0x51;
constexpr uint8_t REG_CTRL1 = 0x00;
constexpr uint8_t REG_SECONDS = 0x02;  // seconds .. years: 7 registers
constexpr uint8_t CTRL1_STOP = 0x20;
constexpr uint8_t SECONDS_VL = 0x80;  // clock integrity not guaranteed

bool g_present = false;

uint8_t bcd2bin(uint8_t v) { return (v >> 4) * 10 + (v & 0x0F); }
uint8_t bin2bcd(uint8_t v) { return ((v / 10) << 4) | (v % 10); }

// Days since 1970-01-01 for a civil date (proleptic Gregorian). Avoids timegm(),
// which newlib on the ESP8266 doesn't provide, and mktime(), which applies the TZ.
int32_t daysFromCivil(int y, unsigned m, unsigned d) {
  y -= m <= 2;
  const int era = (y >= 0 ? y : y - 399) / 400;
  const unsigned yoe = static_cast<unsigned>(y - era * 400);
  const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
  const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
  return era * 146097 + static_cast<int32_t>(doe) - 719468;
}

bool readRegs(uint8_t reg, uint8_t* buf, uint8_t n) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(ADDR, n) != n) return false;
  for (uint8_t i = 0; i < n; i++) buf[i] = Wire.read();
  return true;
}

}  // namespace

Status read(time_t& utcOut) {
  uint8_t ctrl1;
  uint8_t r[7];
  if (!readRegs(REG_CTRL1, &ctrl1, 1) || !readRegs(REG_SECONDS, r, 7)) {
    g_present = false;
    return Status::Missing;
  }
  g_present = true;

  if ((ctrl1 & CTRL1_STOP) || (r[0] & SECONDS_VL)) return Status::TimeLost;

  const uint8_t sec = bcd2bin(r[0] & 0x7F);
  const uint8_t min = bcd2bin(r[1] & 0x7F);
  const uint8_t hour = bcd2bin(r[2] & 0x3F);
  const uint8_t day = bcd2bin(r[3] & 0x3F);
  const uint8_t mon = bcd2bin(r[5] & 0x1F);
  const int year = 2000 + bcd2bin(r[6]);  // century bit unused: we only store 20xx
  if (sec > 59 || min > 59 || hour > 23 || day < 1 || day > 31 || mon < 1 || mon > 12 ||
      year < RTC_MIN_YEAR)
    return Status::TimeLost;

  utcOut = static_cast<time_t>(daysFromCivil(year, mon, day)) * 86400 + hour * 3600 +
           min * 60 + sec;
  return Status::Ok;
}

Status begin(time_t& utcOut) {
  Wire.begin(PIN_RTC_SDA, PIN_RTC_SCL);
  Wire.setClock(100000);
  // Probe: does anything ACK at the RTC's address?
  Wire.beginTransmission(ADDR);
  if (Wire.endTransmission() != 0) {
    g_present = false;
    return Status::Missing;
  }
  return read(utcOut);
}

bool present() { return g_present; }

bool write(time_t utc) {
  tm t;
  gmtime_r(&utc, &t);
  if (t.tm_year + 1900 < 2000 || t.tm_year + 1900 > 2099) return false;

  Wire.beginTransmission(ADDR);
  Wire.write(REG_CTRL1);
  Wire.write(0x00);                      // control 1: oscillator running, normal mode
  Wire.write(0x00);                      // control 2: no alarms/timer interrupts
  Wire.write(bin2bcd(t.tm_sec));         // writing seconds also clears VL
  Wire.write(bin2bcd(t.tm_min));
  Wire.write(bin2bcd(t.tm_hour));
  Wire.write(bin2bcd(t.tm_mday));
  Wire.write(t.tm_wday);
  Wire.write(bin2bcd(t.tm_mon + 1));     // century bit 0 = 20xx
  Wire.write(bin2bcd(t.tm_year - 100));
  g_present = Wire.endTransmission() == 0;
  return g_present;
}

const char* statusName(Status s) {
  switch (s) {
    case Status::Missing: return "not responding";
    case Status::TimeLost: return "time invalid (backup power lost?)";
    case Status::Ok: return "ok";
  }
  return "?";
}

}  // namespace rtc
