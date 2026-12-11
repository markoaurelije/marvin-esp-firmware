#pragma once
#include <Arduino.h>
#include "Max7221Chain.h"

// Renders text into the display framebuffer.
// - 5x7 ASCII font (1 blank column between glyphs) for messages.
// - Compact 4x7 digits for the HH:MM clock, which fits in 24 columns.
class TextRenderer {
 public:
  explicit TextRenderer(Max7221Chain& disp) : disp_(disp) {}

  // Width in columns of the rendered string.
  static int textWidth(const char* s);

  // Draw text with its first column at x (may be negative / off-screen).
  // Clears the framebuffer first. Does not flush.
  void drawText(const char* s, int x);

  // Draw text centered (or left-aligned if wider than the display).
  void drawCentered(const char* s);

  // Draw "HH:MM". hours < 0 draws "--:--". Clears first, does not flush.
  void drawClock(int hours, int minutes, bool colon);

  // Non-blocking scroller (the text is copied). Call tick() often; it
  // advances one column every stepMs and returns true each time a full pass
  // completes. The scroll repeats until stop().
  void startScroll(const char* s, uint16_t stepMs);
  void stop() { scrolling_ = false; }
  bool scrolling() const { return scrolling_; }
  bool tick();

 private:
  static uint8_t glyphColumn(char c, int i);
  static uint8_t digitColumn(int digit, int i);  // digit -1 = dash

  Max7221Chain& disp_;
  char buf_[96] = {};
  bool scrolling_ = false;
  int scrollX_ = 0;
  int scrollEnd_ = 0;
  uint16_t stepMs_ = 50;
  uint32_t lastStep_ = 0;
};
