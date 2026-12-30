#pragma once
#include <stdint.h>

struct Glyph {
  uint16_t code;      // Unicode
  uint32_t at;        // first byte in bits
  uint8_t w, h;
  int8_t x, y;        // upper left corner, from the pen position on the baseline
  uint8_t advance;
};

struct Font {
  const uint8_t *bits;  // 4 bits per pixel, high half first, rows follow each other without gaps
  const Glyph *glyphs;  // sorted by code
  uint16_t count;
  uint8_t cap;          // height of a capital letter
};
