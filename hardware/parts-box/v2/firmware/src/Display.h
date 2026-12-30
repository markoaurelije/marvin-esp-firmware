#pragma once
#include <stdint.h>

// A screen. To add another one: write a class like the ones in KedeiTft.cpp and Oled13.cpp, and choose it in
// makeDisplay(). The page layout follows width() and height(), see Page.cpp.
class Display {
 public:
  virtual ~Display() = default;
  virtual int width() const = 0;
  virtual int height() const = 0;
  virtual void begin() = 0;
  virtual void row(int y, const uint16_t *rgb565) = 0;   // called for changed rows only
  virtual void done() {}                                 // all rows of a page are sent
};

Display *makeDisplay();   // the one chosen in platformio.ini
