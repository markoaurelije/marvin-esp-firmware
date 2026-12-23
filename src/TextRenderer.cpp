#include "TextRenderer.h"
#include "font4x8.h"

constexpr int GLYPH_GAP = 1;    // blank columns between glyphs
constexpr int SPACE_WIDTH = 2;  // width of ' '

constexpr uint8_t DASH_COLUMN = (1 << 3) | (1 << 4);   // clock "--", centered, 2 rows thick
constexpr uint8_t COLON_COLUMN = (1 << 2) | (1 << 5);  // clock colon, symmetric

// Map any char to a glyph in the 0x20..0x60 table.
static uint8_t glyphIndex(char c) {
  uint8_t code = static_cast<uint8_t>(c);
  if (code >= 'a' && code <= 'z') code -= 'a' - 'A';
  else if (code == '{') code = '(';
  else if (code == '}') code = ')';
  else if (code == '`') code = '\'';
  else if (code == '|') code = '!';
  else if (code == '~') code = '-';
  else if (code == 0xB0) code = 0x60;  // degree sign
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
  // Hours below 10 drop the leading zero (" 8:16"); the remaining 16 columns
  // are re-centered by shifting everything 2 columns left (starting at column 4).
  int d[4] = {-1, -1, -1, -1};
  if (hours >= 0) d[0] = hours / 10, d[1] = hours % 10, d[2] = minutes / 10, d[3] = minutes % 10;
  static const int xs[4] = {1, 6, 13, 18};
  bool noLeadingZero = hours >= 0 && hours < 10;
  int shift = noLeadingZero ? -2 : 0;

  disp_.clear();
  for (int k = noLeadingZero ? 1 : 0; k < 4; k++)
    for (int i = 0; i < 4; i++)
      disp_.setColumn(xs[k] + shift + i,
                      d[k] < 0 ? DASH_COLUMN : glyphColumn(glyphIndex('0' + d[k]), i));
  if (colon) disp_.setColumn(11 + shift, COLON_COLUMN);
}

// Base letters for U+00C0..U+017F (Latin-1 Supplement + Latin Extended-A).
static const char LATIN_FOLD[] PROGMEM =
    "AAAAAAACEEEEIIIIDNOOOOOxOUUUUYPsaaaaaaaceeeeiiiidnooooo/ouuuuypy"  // C0-FF
    "AaAaAaCcCcCcCcDdDdEeEeEeEeEeGgGgGgGgHhHhIiIiIiIiIiIiJjKkkLlLlLlLl"  // 100-140
    "LlNnNnNnnNnOoOoOoOoRrRrRrSsSsSsSsTtTtTtUuUuUuUuUuUuWwYyYZzZzZzs";  // 141-17F

// Copy UTF-8 text as single-byte chars the font can draw.
static void foldUtf8(const char* in, char* out, size_t outSize) {
  size_t n = 0;
  const uint8_t* p = reinterpret_cast<const uint8_t*>(in);
  while (*p && n < outSize - 1) {
    uint32_t cp;
    int extra;
    if (*p < 0x80) cp = *p, extra = 0;
    else if ((*p & 0xE0) == 0xC0) cp = *p & 0x1F, extra = 1;
    else if ((*p & 0xF0) == 0xE0) cp = *p & 0x0F, extra = 2;
    else if ((*p & 0xF8) == 0xF0) cp = *p & 0x07, extra = 3;
    else cp = '?', extra = 0;  // stray continuation byte
    p++;
    for (; extra > 0 && (*p & 0xC0) == 0x80; extra--) cp = (cp << 6) | (*p++ & 0x3F);
    if (extra > 0) cp = '?';  // truncated sequence

    if (cp >= 0xC0 && cp <= 0x17F) out[n++] = pgm_read_byte(&LATIN_FOLD[cp - 0xC0]);
    else if (cp == 0xB0) out[n++] = static_cast<char>(0xB0);  // degree sign
    else out[n++] = cp < 0x80 ? static_cast<char>(cp) : '?';
  }
  out[n] = 0;
}

void TextRenderer::startScroll(const char* s, uint16_t stepMs) {
  foldUtf8(s, buf_, sizeof(buf_));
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
