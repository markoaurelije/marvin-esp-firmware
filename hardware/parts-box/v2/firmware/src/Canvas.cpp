#include "Canvas.h"
#include <algorithm>
#include <cmath>

void Canvas::blend(int x, int y, uint16_t c, int a) {
  if (x < 0 || x >= w_ || y < y0_ || y >= y0_ + rows_ || a <= 0) return;
  uint16_t &p = px_[(y - y0_) * w_ + x];
  if (a >= 15) { p = c; return; }
  auto mix = [&](int shift, int mask) {
    int from = p >> shift & mask, to = c >> shift & mask;
    return (from + (to - from) * a / 15) << shift;
  };
  p = mix(11, 31) | mix(5, 63) | mix(0, 31);
}

void Canvas::rect(int x, int y, int w, int h, uint16_t color) {
  int x1 = std::min(x + w, w_), y1 = std::min(y + h, y0_ + rows_);
  x = std::max(x, 0);
  for (int j = std::max(y, y0_); j < y1; j++)
    for (int i = x; i < x1; i++) px_[(j - y0_) * w_ + i] = color;
}

void Canvas::roundRect(int x, int y, int w, int h, int r, uint16_t color) {
  for (int j = std::max(y, y0_); j < std::min(y + h, y0_ + rows_); j++) {
    float dy = std::max({r - (j - y + .5f), (j - y + .5f) - (h - r), 0.f});
    float in = r - std::sqrt(std::max(0.f, r * r - dy * dy));
    int full = (int)std::ceil(in);
    rect(x + full, j, w - 2 * full, 1, color);
    int a = (int)((full - in) * 15);
    if (full > 0) { blend(x + full - 1, j, color, a); blend(x + w - full, j, color, a); }
  }
}

void Canvas::triangle(int x0, int y0, int x1, int y1, int x2, int y2, uint16_t color) {
  int top = std::max(std::min({y0, y1, y2}), y0_), low = std::min(std::max({y0, y1, y2}), y0_ + rows_ - 1);
  for (int y = top; y <= low; y++) {
    float a = 1e9, b = -1e9;
    auto edge = [&](int xa, int ya, int xb, int yb) {
      if (ya == yb) { if (y == ya) { a = std::min<float>(a, std::min(xa, xb)); b = std::max<float>(b, std::max(xa, xb)); } return; }
      if (y < std::min(ya, yb) || y > std::max(ya, yb)) return;
      float x = xa + (float)(xb - xa) * (y - ya) / (yb - ya);
      a = std::min(a, x); b = std::max(b, x);
    };
    edge(x0, y0, x1, y1); edge(x1, y1, x2, y2); edge(x2, y2, x0, y0);
    if (a <= b) rect((int)std::lround(a), y, (int)std::lround(b) - (int)std::lround(a) + 1, 1, color);
  }
}

static uint32_t nextChar(const std::string &s, size_t &i) {
  uint8_t c = s[i++];
  int more = c >= 0xF0 ? 3 : c >= 0xE0 ? 2 : c >= 0xC0 ? 1 : 0;
  uint32_t u = more == 3 ? c & 7 : more == 2 ? c & 15 : more == 1 ? c & 31 : c;
  while (more-- && i < s.size() && ((uint8_t)s[i] & 0xC0) == 0x80) u = u << 6 | ((uint8_t)s[i++] & 63);
  if (u == 0x3BC) u = 0xB5;     // two characters that look the same: micro and Greek mu, ohm and Omega
  if (u == 0x2126) u = 0x3A9;
  return u;
}

static const Glyph *find(const Font &f, uint32_t u) {
  const Glyph *e = f.glyphs + f.count;
  const Glyph *g = std::lower_bound(f.glyphs, e, u, [](const Glyph &a, uint32_t c) { return a.code < c; });
  if (g != e && g->code == u) return g;
  return u == '?' ? nullptr : find(f, '?');
}

int Canvas::textWidth(const Font &f, const std::string &s) {
  int w = 0;
  for (size_t i = 0; i < s.size();)
    if (const Glyph *g = find(f, nextChar(s, i))) w += g->advance;
  return w;
}

void Canvas::text(const Font &f, int x, int y, const std::string &full, uint16_t color, Align a, int maxWidth) {
  std::string s = full;
  if (maxWidth > 0 && textWidth(f, s) > maxWidth) {
    while (!s.empty() && textWidth(f, s + "..") > maxWidth) {
      while (s.size() > 1 && ((uint8_t)s.back() & 0xC0) == 0x80) s.pop_back();
      s.pop_back();
    }
    while (!s.empty() && s.back() == ' ') s.pop_back();
    s += "..";
  }
  if (a != Align::Left) x -= a == Align::Right ? textWidth(f, s) : textWidth(f, s) / 2;
  for (size_t i = 0; i < s.size();) {
    const Glyph *g = find(f, nextChar(s, i));
    if (!g) continue;
    if (y + g->y < y0_ + rows_ && y + g->y + g->h > y0_)
      for (int j = 0; j < g->h; j++)
        for (int k = 0; k < g->w; k++) {
          int n = j * g->w + k;
          blend(x + g->x + k, y + g->y + j, color, n & 1 ? f.bits[g->at + n / 2] & 15 : f.bits[g->at + n / 2] >> 4);
        }
    x += g->advance;
  }
}
