// 1.3 inch OLED, 128 x 64, SH1106, I2C. Also works with an SSD1306 of the same size if COLUMN is 0. Not tested on hardware.
#ifdef SCREEN_OLED13
#include <Arduino.h>
#include <Wire.h>
#include "Display.h"
#include "config.h"

class Oled13 : public Display {
  static const int COLUMN = 2;                           // the SH1106 has 132 columns, the glass starts at the third one
 public:
  int width() const override { return 128; }
  int height() const override { return 64; }

  void begin() override {
    Wire.begin(PIN_SDA, PIN_SCL, 400000);
    const uint8_t start[] = {0xAE, 0xD5, 0x80, 0xA8, 0x3F, 0xD3, 0x00, 0x40, 0xAD, 0x8B, (uint8_t)(SCREEN_UPSIDE_DOWN ? 0xA0 : 0xA1),
                             (uint8_t)(SCREEN_UPSIDE_DOWN ? 0xC0 : 0xC8), 0xDA, 0x12, 0x81, 0x80, 0xD9, 0x22, 0xDB, 0x35, 0xA4, 0xA6, 0xAF};
    for (uint8_t c : start) command(c);
  }

  void row(int y, const uint16_t *p) override {
    for (int x = 0; x < 128; x++) {
      uint8_t &b = buf_[y / 8][x], bit = 1 << y % 8;
      b = (p[x] >> 5 & 63) >= 32 ? b | bit : b & ~bit;
    }
  }

  void done() override {
    for (int page = 0; page < 8; page++) {
      command(0xB0 | page); command(0x00 | (COLUMN & 15)); command(0x10 | COLUMN >> 4);
      for (int x = 0; x < 128; x += 32) {
        Wire.beginTransmission(OLED_ADDRESS);
        Wire.write(0x40);
        Wire.write(&buf_[page][x], 32);
        Wire.endTransmission();
      }
    }
  }

 private:
  void command(uint8_t c) {
    Wire.beginTransmission(OLED_ADDRESS);
    Wire.write(0x00);
    Wire.write(c);
    Wire.endTransmission();
  }
  uint8_t buf_[8][128] = {};
};

Display *makeDisplay() { return new Oled13; }
#endif
