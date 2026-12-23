#include "Max7221Chain.h"
#include <SPI.h>

static void spiBegin() {
#ifdef ESP32
  // -1 = no MISO wanted, but the core then still sets GPIO19 up as an input.
  SPI.begin(PIN_CLK, -1, PIN_DIN, -1);
#else
  SPI.begin();
#endif
}

static uint8_t reverseBits(uint8_t b) {
  b = (b & 0xF0) >> 4 | (b & 0x0F) << 4;
  b = (b & 0xCC) >> 2 | (b & 0x33) << 2;
  b = (b & 0xAA) >> 1 | (b & 0x55) << 1;
  return b;
}

void Max7221Chain::begin(uint8_t intensity) {
  pinMode(PIN_LOAD, OUTPUT);
  digitalWrite(PIN_LOAD, HIGH);
  spiBegin();

  writeAll(REG_SHUTDOWN, 0);    // blank while configuring
  intensity_ = intensity > 15 ? 15 : intensity;
  clear();
  flush();                      // digit registers power up undefined
  reinit();
}

void Max7221Chain::reinit() {
  writeAll(REG_TEST, test_ ? 1 : 0);
  writeAll(REG_DECODE, 0);      // raw segment bits
  writeAll(REG_SCANLIMIT, 7);   // all 8 digits
  writeAll(REG_INTENSITY, intensity_);
  writeAll(REG_SHUTDOWN, 1);    // normal operation
}

void Max7221Chain::setIntensity(uint8_t level) {
  intensity_ = level > 15 ? 15 : level;
  writeAll(REG_INTENSITY, intensity_);
}

void Max7221Chain::setShutdown(bool off) { writeAll(REG_SHUTDOWN, off ? 0 : 1); }

void Max7221Chain::setDisplayTest(bool on) {
  test_ = on;
  writeAll(REG_TEST, on ? 1 : 0);
}

void Max7221Chain::releasePins() {
  SPI.end();
  pinMode(PIN_DIN, OUTPUT);
  pinMode(PIN_CLK, OUTPUT);
  digitalWrite(PIN_DIN, LOW);
  digitalWrite(PIN_CLK, LOW);
}

void Max7221Chain::reclaimPins() {
  digitalWrite(PIN_LOAD, HIGH);
  spiBegin();
}

void Max7221Chain::setColumn(int col, uint8_t bits) {
  if (col >= 0 && col < NUM_COLS) fb_[col] = bits;
}

uint8_t Max7221Chain::column(int col) const {
  return (col >= 0 && col < NUM_COLS) ? fb_[col] : 0;
}

void Max7221Chain::setPixel(int col, int row, bool on) {
  if (col < 0 || col >= NUM_COLS || row < 0 || row > 7) return;
  if (on) fb_[col] |= 1 << row;
  else fb_[col] &= ~(1 << row);
}

void Max7221Chain::select() {
  digitalWrite(PIN_LOAD, LOW);
  delayMicroseconds(LOAD_SETTLE_US);
}

void Max7221Chain::latch() {
  delayMicroseconds(LOAD_SETTLE_US);
  digitalWrite(PIN_LOAD, HIGH);
  delayMicroseconds(LOAD_SETTLE_US);
}

void Max7221Chain::writeAll(uint8_t reg, uint8_t value) {
  SPI.beginTransaction(SPISettings(spiHz_, MSBFIRST, SPI_MODE0));
  select();
  for (uint8_t i = 0; i < NUM_CHIPS; i++) {
    SPI.transfer(reg);
    SPI.transfer(value);
  }
  latch();
  SPI.endTransaction();
}

void Max7221Chain::flush() {
  SPI.beginTransaction(SPISettings(spiHz_, MSBFIRST, SPI_MODE0));
  for (uint8_t digit = 0; digit < 8; digit++) {
    select();
    // Data enters IC1 and shifts toward IC3, so the first word sent ends up in
    // the last chip. Send the rightmost chip first.
    for (int chip = NUM_CHIPS - 1; chip >= 0; chip--) {
      int col = chip * 8 + digit;
      if (FLIP_X) col = NUM_COLS - 1 - col;
      uint8_t bits = fb_[col];
      if (FLIP_Y) bits = reverseBits(bits);
      SPI.transfer(REG_DIGIT0 + digit);
      SPI.transfer(bits);
    }
    latch();
  }
  SPI.endTransaction();
}
