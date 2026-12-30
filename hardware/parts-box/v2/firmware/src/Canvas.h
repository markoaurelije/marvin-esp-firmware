#pragma once
#include <stdint.h>
#include <string>
#include <vector>
#include "Font.h"

constexpr uint16_t rgb(uint8_t r, uint8_t g, uint8_t b) { return (r & 0xF8) << 8 | (g & 0xFC) << 3 | b >> 3; }

enum class Align { Left, Center, Right };

// A strip of the screen, RGB565. The whole picture of a big screen doesn't fit into the memory of an
// ESP32, so the page is drawn once for each strip, and only what falls into the strip is kept.
class Canvas {
 public:
  Canvas(int width, int stripRows) : w_(width), rows_(stripRows), px_(width * stripRows) {}
  void startStrip(int y0) { y0_ = y0; }
  int width() const { return w_; }
  int stripRows() const { return rows_; }
  const uint16_t *row(int y) const { return &px_[(y - y0_) * w_]; }

  void rect(int x, int y, int w, int h, uint16_t color);
  void roundRect(int x, int y, int w, int h, int r, uint16_t color);
  void triangle(int x0, int y0, int x1, int y1, int x2, int y2, uint16_t color);
  // y is the baseline. Text that is wider than maxWidth is cut and gets two dots.
  void text(const Font &f, int x, int y, const std::string &utf8, uint16_t color, Align a = Align::Left, int maxWidth = 0);
  static int textWidth(const Font &f, const std::string &utf8);

 private:
  void blend(int x, int y, uint16_t color, int alpha15);
  int w_, rows_, y0_ = 0;
  std::vector<uint16_t> px_;
};
