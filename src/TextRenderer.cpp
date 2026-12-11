#include "TextRenderer.h"
#include "font4x8.h"

constexpr int GLYPH_GAP = 1;    // blank columns between glyphs
constexpr int SPACE_WIDTH = 2;  // width of ' '

constexpr uint8_t DASH_COLUMN = (1 << 3) | (1 << 4);   // clock "--", centered, 2 rows thick
constexpr uint8_t COLON_COLUMN = (1 << 2) | (1 << 5);  // clock colon, symmetric

// Map any char to a glyph in the 0x20..0x5F table.
static uint8_t glyphIndex(char c) {
  uint8_t code = static_cast<uint8_t>(c);
  if (code >= 'a' && code <= 'z') code -= 'a' - 'A';
  else if (code == '{') code = '(';
  else if (code == '}') code = ')';
  else if (code == '`') code = '\'';
  else if (code == '|') code = '!';
  else if (code == '~') code = '-';
  if (code < FONT4X8_FIRST || code > FONT4X8_LAST) code = '?';
  return code - FONT4X8_FIRST;
}

// Column i (0 = left .. 3 = right) of a glyph as a display column byte (bit 0 = top).
static uint8_t glyphColumn(uint8_t idx, int i) {
  uint8_t col = 0;
  for (int r = 0; r < FONT4X8_ROWS; r++)
    if (pgm_read_byte(&FONT4X8[idx][r]) & (0x8 >> i)) col |= 1 << r;
  return col;
}

// Leftmost used column and width of a glyph (proportional spacing).
static void glyphSpan(char c, int& first, int& width) {
  uint8_t idx = glyphIndex(c);
  uint8_t mask = 0;
  for (int r = 0; r < FONT4X8_ROWS; r++) mask |= pgm_read_byte(&FONT4X8[idx][r]);
  if (mask == 0) {
    first = 0;
    width = SPACE_WIDTH;
    return;
  }
  first = 0;
  while (!(mask & (0x8 >> first))) first++;
  int last = 3;
  while (!(mask & (0x8 >> last))) last--;
  width = last - first + 1;
}

int TextRenderer::textWidth(const char* s) {
  int w = 0;
  for (const char* p = s; *p; p++) {
    int first, width;
    glyphSpan(*p, first, width);
    w += width + (p == s ? 0 : GLYPH_GAP);
  }
  return w;
}

void TextRenderer::drawText(const char* s, int x) {
  disp_.clear();
  for (const char* p = s; *p && x < NUM_COLS; p++) {
    int first, width;
    glyphSpan(*p, first, width);
    if (x + width > 0) {
      uint8_t idx = glyphIndex(*p);
      for (int i = 0; i < width; i++) disp_.setColumn(x + i, glyphColumn(idx, first + i));
    }
    x += width + GLYPH_GAP;
  }
}

void TextRenderer::drawCentered(const char* s) {
  int w = textWidth(s);
  drawText(s, w >= NUM_COLS ? 0 : (NUM_COLS - w) / 2);
}

void TextRenderer::drawClock(int hours, int minutes, bool colon) {
  // Fixed-width layout so digits don't shift:
  // D D : D D -> 4+1+4 +1+1+1 + 4+1+4 = 21 columns, starting at column 1.
  int d[4] = {-1, -1, -1, -1};
  if (hours >= 0) d[0] = hours / 10, d[1] = hours % 10, d[2] = minutes / 10, d[3] = minutes % 10;
  static const int xs[4] = {1, 6, 13, 18};

  disp_.clear();
  for (int k = 0; k < 4; k++)
    for (int i = 0; i < 4; i++)
      disp_.setColumn(xs[k] + i, d[k] < 0 ? DASH_COLUMN : glyphColumn(glyphIndex('0' + d[k]), i));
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
