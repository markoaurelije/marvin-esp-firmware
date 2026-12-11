#include "TextRenderer.h"
#include "font5x7.h"

constexpr int GLYPH_ADVANCE = FONT_WIDTH + 1;

// 4x7 clock digits, one 4-bit value per row (top to bottom), MSB = left column.
static const uint8_t DIGITS4X7[10][7] PROGMEM = {
    {0x6, 0x9, 0x9, 0x9, 0x9, 0x9, 0x6},  // 0
    {0x2, 0x6, 0x2, 0x2, 0x2, 0x2, 0x7},  // 1
    {0x6, 0x9, 0x1, 0x2, 0x4, 0x8, 0xF},  // 2
    {0xE, 0x1, 0x1, 0x6, 0x1, 0x1, 0xE},  // 3
    {0x1, 0x3, 0x5, 0x9, 0xF, 0x1, 0x1},  // 4
    {0xF, 0x8, 0xE, 0x1, 0x1, 0x9, 0x6},  // 5
    {0x6, 0x8, 0x8, 0xE, 0x9, 0x9, 0x6},  // 6
    {0xF, 0x1, 0x1, 0x2, 0x4, 0x4, 0x4},  // 7
    {0x6, 0x9, 0x9, 0x6, 0x9, 0x9, 0x6},  // 8
    {0x6, 0x9, 0x9, 0x7, 0x1, 0x1, 0x6},  // 9
};
constexpr uint8_t DASH_COLUMN = 1 << 3;                // middle row
constexpr uint8_t COLON_COLUMN = (1 << 2) | (1 << 4);  // two dots

uint8_t TextRenderer::glyphColumn(char c, int i) {
  uint8_t code = static_cast<uint8_t>(c);
  if (code < FONT_FIRST || code > FONT_LAST) code = '?';
  return pgm_read_byte(&FONT5X7[code - FONT_FIRST][i]);
}

uint8_t TextRenderer::digitColumn(int digit, int i) {
  if (digit < 0 || digit > 9) return DASH_COLUMN;
  uint8_t col = 0;
  for (int r = 0; r < 7; r++)
    if (pgm_read_byte(&DIGITS4X7[digit][r]) & (0x8 >> i)) col |= 1 << r;
  return col;
}

int TextRenderer::textWidth(const char* s) {
  int n = strlen(s);
  return n == 0 ? 0 : n * GLYPH_ADVANCE - 1;  // no trailing gap
}

void TextRenderer::drawText(const char* s, int x) {
  disp_.clear();
  for (const char* p = s; *p; p++, x += GLYPH_ADVANCE) {
    if (x >= NUM_COLS) break;
    if (x + FONT_WIDTH <= 0) continue;
    for (int i = 0; i < FONT_WIDTH; i++) disp_.setColumn(x + i, glyphColumn(*p, i));
  }
}

void TextRenderer::drawCentered(const char* s) {
  int w = textWidth(s);
  drawText(s, w >= NUM_COLS ? 0 : (NUM_COLS - w) / 2);
}

void TextRenderer::drawClock(int hours, int minutes, bool colon) {
  // Layout: D D : D D -> 4+1+4 +1+1+1 + 4+1+4 = 21 columns, start at column 1.
  int d[4] = {-1, -1, -1, -1};
  if (hours >= 0) d[0] = hours / 10, d[1] = hours % 10, d[2] = minutes / 10, d[3] = minutes % 10;
  static const int xs[4] = {1, 6, 13, 18};

  disp_.clear();
  for (int k = 0; k < 4; k++)
    for (int i = 0; i < 4; i++) disp_.setColumn(xs[k] + i, digitColumn(d[k], i));
  if (colon) disp_.setColumn(11, COLON_COLUMN);
}

void TextRenderer::startScroll(const char* s, uint16_t stepMs) {
  strncpy(buf_, s, sizeof(buf_) - 1);
  buf_[sizeof(buf_) - 1] = 0;
  stepMs_ = stepMs;
  scrollX_ = NUM_COLS;              // start just off the right edge
  scrollEnd_ = -textWidth(buf_);    // finish when fully off the left edge
  lastStep_ = millis() - stepMs;    // draw immediately
  scrolling_ = true;
}

bool TextRenderer::tick() {
  if (!scrolling_) return false;
  uint32_t now = millis();
  if (now - lastStep_ < stepMs_) return false;
  lastStep_ = now;

  drawText(buf_, scrollX_);
  disp_.flush();
  if (--scrollX_ < scrollEnd_) {
    scrollX_ = NUM_COLS;
    return true;
  }
  return false;
}
