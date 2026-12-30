#pragma once
#include <stddef.h>
#include "Display.h"
#include "config.h"

// See KedeiTft.cpp for what is known about this screen. The box uses it as it is; the settings are for the screen test.
class KedeiTft : public Display {
 public:
  struct Settings {
    uint32_t hz = LCD_SPI_HZ;
    bool upsideDown = SCREEN_UPSIDE_DOWN;
    bool selectEachFrame = true;       // L_CS goes up after every 4 bytes. false = it stays down
    uint8_t latchUs = 0;               // longer pulse on T_CS, 0 = as short as the ESP32 makes it
    uint8_t drive = LCD_DRIVE;         // see config.h
    uint8_t mode = 0;                  // SPI mode for the picture, 0 or 3
    const uint8_t *start = nullptr;    // other start values, nullptr = the ones in KedeiTft.cpp
    size_t startSize = 0;
  } settings;

  int width() const override { return 480; }
  int height() const override { return 320; }
  void begin() override;               // can be called again, also with other settings
  void row(int y, const uint16_t *rgb565) override;

  int panel() const { return panel_; } // the number that tells the kind of panel
  int askTouch(uint8_t command);       // one answer of the touch chip, 12 bits. More than 4095 = there is no chip

 private:
  void open(uint32_t hz, uint8_t mode);
  void close();
  void frame(uint32_t bits);
  void command(uint8_t c) { frame(0x00110000u | c); }
  void value(uint16_t v) { frame(0x00150000u | v); }
  void window(uint8_t c, uint16_t from, uint16_t to);
  int readPanel();
  bool begun_ = false, open_ = false;
  int panel_ = -1;
};
