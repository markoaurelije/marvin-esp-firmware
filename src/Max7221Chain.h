#pragma once
#include <Arduino.h>
#include "config.h"

// Driver for a daisy chain of MAX7221 chips forming one row of 8x8 blocks.
// Framebuffer: one byte per column, left to right; bit r = row r (bit 0 = top).
class Max7221Chain {
 public:
  void begin(uint8_t intensity);

  // Re-send all control registers (decode, scan limit, intensity, shutdown).
  // Cheap; call periodically so a tile powered/plugged late recovers.
  void reinit();

  void setIntensity(uint8_t level);       // 0..15
  void setShutdown(bool off);
  void setDisplayTest(bool on);           // all LEDs on at full duty, bypasses everything
  void writeAll(uint8_t reg, uint8_t value);  // same register/value to every chip

  void setClock(uint32_t hz) { spiHz_ = hz; }  // until reboot, for testing
  uint32_t clock() const { return spiHz_; }

  // Release the SPI pins (for manual pin toggling) and take them back.
  void releasePins();
  void reclaimPins();

  void clear() { memset(fb_, 0, sizeof(fb_)); }
  void fill() { memset(fb_, 0xFF, sizeof(fb_)); }
  void setColumn(int col, uint8_t bits);
  uint8_t column(int col) const;
  void setPixel(int col, int row, bool on);

  // Push the framebuffer to the chips.
  void flush();

 private:
  enum Reg : uint8_t {
    REG_DIGIT0 = 0x01,
    REG_DECODE = 0x09,
    REG_INTENSITY = 0x0A,
    REG_SCANLIMIT = 0x0B,
    REG_SHUTDOWN = 0x0C,
    REG_TEST = 0x0F,
  };

  void select();  // LOAD low: start of a 48-bit frame
  void latch();   // LOAD high: the rising edge latches all chips

  uint8_t fb_[NUM_COLS] = {};
  uint8_t intensity_ = 0;
  bool test_ = false;
  uint32_t spiHz_ = SPI_HZ;
};
