#include "Page.h"
#include <cstdlib>
#include "Fonts.h"
#include "LidCode.h"

static const uint16_t BLACK = 0, WHITE = 0xFFFF, CARD = rgb(28, 34, 44), GREY = rgb(150, 160, 175), BLUE = rgb(90, 175, 240),
                      ORANGE = rgb(255, 160, 50), GREEN = rgb(90, 210, 130), RED = rgb(255, 95, 85);

static std::string positionText(int p) { return p == LID_ABSENT ? "No box" : p < 0 ? "Between two clicks" : p == 0 ? "Closed" : "Position " + std::to_string(p); }

static std::string clicksText(int n) { return std::to_string(abs(n)) + (abs(n) == 1 ? " click" : " clicks"); }

static void arrow(Canvas &c, int x, int y, int size, bool right, uint16_t color) {   // x, y: middle
  int s = right ? size : -size;
  c.triangle(x - s / 2, y - size / 2, x - s / 2, y + size / 2, x + s / 2, y, color);
}

static void bigPage(Canvas &c, int w, int h, const PageData &d) {
  const int m = 10, bar = 46, foot = 44, gap = 8, cardH = (h - bar - foot - gap) / 2;
  c.text(fontText, m, 32, positionText(d.position), d.position < 0 ? ORANGE : WHITE);
  c.text(fontText, w - m, 32, "MarVin2 parts", GREY, Align::Right);
  if (!d.message.empty()) {
    c.text(fontTitle, w / 2, h / 2 - 8, d.message, WHITE, Align::Center);
    c.text(fontText, w / 2, h / 2 + 34, d.message2, GREY, Align::Center, w - 2 * m);
    return;
  }
  if (d.position > 0) {
    int y = bar;
    for (const auto *p : {&d.inner, &d.outer}) {                 // in the same order as the labels on the box
      bool inner = p == &d.inner, hit = p->used && !d.find.empty() && d.find == p->label;
      c.roundRect(m, y, w - 2 * m, cardH, 10, CARD);
      c.roundRect(m, y, 8, cardH, 4, hit ? GREEN : inner ? BLUE : ORANGE);
      int mid = y + cardH / 2, right = w - m - 16, x = m + 24;
      std::string n = p->count < 0 ? "" : std::to_string(p->count);
      int room = right - x - (n.empty() ? 0 : Canvas::textWidth(fontCount, n) + 16);
      if (p->used) {
        c.text(fontTitle, x, mid, p->label, WHITE, Align::Left, room);
        c.text(fontText, x, mid + 32, p->name, GREY, Align::Left, room);
        c.text(fontCount, right, mid + fontCount.cap / 2, n, p->count == 0 ? RED : WHITE, Align::Right);
      } else {
        c.text(fontTitle, x, mid + fontTitle.cap / 2, "empty", GREY);
      }
      y += cardH + gap;
    }
  } else if (d.position == 0) {
    c.text(fontTitle, w / 2, h / 2 - 8, "Closed", WHITE, Align::Center);
    c.text(fontText, w / 2, h / 2 + 34, "Push the slider down to turn the lid", GREY, Align::Center);
  } else {
    c.text(fontTitle, w / 2, h / 2 + 10, d.position == LID_ABSENT ? "Plug in the box" : "Turn to a click", ORANGE, Align::Center);
  }
  int base = h - 15;
  if (d.find.empty()) {
    c.text(fontText, m, base, d.address, GREY);
    c.text(fontText, w - m, base, d.address2, GREY, Align::Right);
  } else if (d.position < 0) {
    c.text(fontText, w / 2, base, d.find + " is at position " + std::to_string(d.findPosition), GREEN, Align::Center);
  } else if (int n = lidClicks(d.position, d.findPosition)) {
    c.text(fontText, w / 2, base, d.find + ": " + clicksText(n) + (n > 0 ? " to the right" : " to the left"), GREEN, Align::Center);
    arrow(c, n > 0 ? w - 30 : 30, base - 9, 26, n > 0, GREEN);
  } else {
    c.text(fontText, w / 2, base, "Here is " + d.find, GREEN, Align::Center);
  }
}

// 128 x 64 pixels, one colour.
static void smallPage(Canvas &c, int w, int h, const PageData &d) {
  int n = d.find.empty() || d.position < 0 ? 0 : lidClicks(d.position, d.findPosition);
  if (!d.message.empty()) {
    c.text(fontSmallTitle, w / 2, 26, d.message, WHITE, Align::Center);
    c.text(fontSmallText, w / 2, 48, d.message2, WHITE, Align::Center, w);
  } else if (n) {
    c.text(fontSmallTitle, w / 2, 20, d.find, WHITE, Align::Center);
    c.text(fontSmallTitle, w / 2, 50, clicksText(n), WHITE, Align::Center);
    arrow(c, n > 0 ? w - 12 : 12, 44, 18, n > 0, WHITE);
  } else if (d.position > 0) {
    int y = 0;
    for (const auto *p : {&d.inner, &d.outer}) {
      std::string k = p->count < 0 ? "" : std::to_string(p->count);
      c.text(fontSmallCount, w - 1, y + 25, k, WHITE, Align::Right);
      c.text(fontSmallTitle, 0, y + 22, p->used ? p->label : "empty", WHITE, Align::Left, w - 6 - Canvas::textWidth(fontSmallCount, k));
      y += h / 2;
    }
    c.rect(0, h / 2 - 1, w, 1, WHITE);
  } else {
    c.text(fontSmallTitle, w / 2, 26, d.position == 0 ? "Closed" : d.position == LID_ABSENT ? "Plug in the box" : "Turn to a click", WHITE, Align::Center);
    c.text(fontSmallText, w / 2, 44, d.address, WHITE, Align::Center);
    c.text(fontSmallText, w / 2, 59, d.address2, WHITE, Align::Center);
  }
}

void drawPage(Canvas &c, int w, int h, const PageData &d) {
  c.rect(0, 0, w, h, BLACK);
  if (w >= 320) bigPage(c, w, h, d); else smallPage(c, w, h, d);
}
