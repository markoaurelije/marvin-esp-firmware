// Test of the KeDei screen: needs only the ESP32 and the screen. Uses the driver of the box, KedeiTft.cpp.
// Shows the pictures one after the other. Every picture says what it should look like, so a wrong one is easy to see.
#ifdef SCREEN_TEST
#include <Arduino.h>
#include <SPI.h>
#include <driver/gpio.h>
#include "Catalog.h"
#include "Fonts.h"
#include "KedeiTft.h"
#include "Page.h"
#include "assets.h"

// The other start values of the maker's driver, by panel number. Only numbers, taken from the traces in
// https://github.com/klabit87/KeDei-3.5-SPI-TFTLCD_v6.1/tree/main/tests/fixtures
static const uint8_t WAIT = 0x80;
static const uint8_t START_DEFAULT[] = {   // 0: R1 alone. A shorter form of it works on a board of 2016/11/1, see KedeiTft.cpp
  0x00, WAIT, 20,  0x11, WAIT, 120,  0xEE, 4, 0x02, 0x01, 0x02, 0x01,
  0xED, 15, 0x00, 0x00, 0x9A, 0x9A, 0x9B, 0x9B, 0x00, 0x00, 0x00, 0x00, 0xAE, 0xAE, 0x01, 0xA2, 0x00,  0xB4, 1, 0x00,
  0xC0, 5, 0x10, 0x3B, 0x00, 0x02, 0x11,  0xC1, 1, 0x10,
  0xC8, 12, 0x00, 0x46, 0x12, 0x20, 0x0C, 0x00, 0x56, 0x12, 0x67, 0x02, 0x00, 0x0C,  0xD0, 3, 0x44, 0x42, 0x06,
  0xD1, 2, 0x43, 0x16,  0xD2, 2, 0x04, 0x22,  0xD3, 2, 0x04, 0x12,  0xD4, 2, 0x07, 0x12,  0xE9, 1, 0x00,  0xC5, 1, 0x08,
  0x36, 1, 0x28,  0x3A, 1 | WAIT, 0x05, 120,  0x21, 0,  0x35, 1, 0x00,  0x29, WAIT, 5,  0xE9, 1, 0x01,  0x36, 1, 0x28,
  0x3A, 1 | WAIT, 0x55, 120,  0x29, WAIT, 15,
};
static const uint8_t START_0746_1144[] = {   // 746 to 1144
  0x00, WAIT, 10,  0xF9, 2, 0x00, 0x08,  0xB1, 3, 0xB0, 0x11, 0xB4,  0x02, 0,  0xB6, 4, 0x00, 0x2F, 0x3B, 0xB7,  0x07, 0,
  0xC0, 2, 0x19, 0x1E,  0xC1, 2, 0x05, 0x07,  0xC2, 1, 0x33,  0xC5, 3, 0x01, 0xA2, 0x80,  0x3A, 1, 0x55,
  0xE0, 15, 0x1F, 0x25, 0x22, 0x0B, 0x06, 0x0A, 0x4E, 0xC6, 0x39, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
  0xE1, 15, 0x1F, 0x3F, 0x3F, 0x0F, 0x1F, 0x0F, 0x46, 0x49, 0x31, 0x05, 0x09, 0x03, 0x1C, 0x1A, 0x00,
  0xF1, 8, 0x36, 0x04, 0x00, 0x3C, 0x0F, 0x0F, 0xA4, 0x02,  0xF2, 9, 0x18, 0xA3, 0x12, 0x02, 0x32, 0x12, 0xFF, 0x32, 0x00,
  0xF4, 5, 0x40, 0x00, 0x08, 0x91, 0x04,  0xF8, 2, 0x21, 0x04,  0x11, WAIT, 120,  0x36, 1, 0x62,  0x29, 0,
};
static const uint8_t START_1404_1702[] = {   // 1404 to 1702
  0x00, WAIT, 10,  0x11, WAIT, 150,  0x3A, 1, 0x2D,  0xD0, 3, 0x05, 0x41, 0x18,  0xD1, 3, 0x00, 0x2A, 0x18,  0xD2, 2, 0x01, 0x22,
  0xB4, 1, 0x10,  0xC8, 12, 0xFF, 0x67, 0x04, 0x70, 0x00, 0x1E, 0x37, 0x01, 0x77, 0x07, 0x0F, 0x00,  0xE9, 1, 0x00,
  0x36, 1, 0x6A,  0x29, 0,
};
static const uint8_t START_1891_2139[] = {   // 1891 to 2139
  0x00, WAIT, 20,  0x11, WAIT, 120,  0xEE, 4, 0x02, 0x01, 0x02, 0x01,
  0xED, 15, 0x00, 0x00, 0x9A, 0x9A, 0x9B, 0x9B, 0x00, 0x00, 0x00, 0x00, 0xAE, 0xAE, 0x01, 0xA2, 0x00,  0xB4, 1, 0x00,
  0xC0, 5, 0x10, 0x3B, 0x00, 0x02, 0x11,  0xC1, 1, 0x10,
  0xC8, 12, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF,  0xD0, 3, 0xFF, 0x40, 0x1C,
  0xD1, 3, 0x00, 0x18, 0x1D,  0xD2, 2, 0x01, 0x11,  0xC0, 5, 0x14, 0x3B, 0x00, 0x02, 0x11,  0xC5, 1, 0x08,  0x36, 1, 0x28,
  0x3A, 1 | WAIT, 0x05, 120,  0x29, WAIT, 5,  0x36, 1, 0x28,  0x3A, 1 | WAIT, 0x55, 120,  0x29, WAIT, 15,
};
static const uint8_t START_2251_2649[] = {   // 2251 to 2649. Works on a board of 2016/5/1
  0x00, WAIT, 10,  0x11, WAIT, 150,  0xB4, 1, 0x00,
  0xC8, 12, 0x00, 0x67, 0x04, 0x70, 0x00, 0x1E, 0x37, 0x01, 0x77, 0x07, 0x0F, 0x00,  0xD0, 3, 0x44, 0x41, 0x07,
  0xD1, 2, 0x2A, 0x14,  0xE9, 1, 0x01,  0x21, 0,  0x36, 1, 0x38,  0x3A, 1, 0x55,  0x29, WAIT, 5,
};
static const uint8_t START_3786_4184[] = {   // 3786 to 4184
  0x00, WAIT, 20,  0x11, WAIT, 120,  0x13, 0,  0xB4, 1, 0x00,  0xC0, 5, 0x10, 0x3B, 0x00, 0x02, 0x11,  0xC1, 1, 0x10,
  0xC8, 12, 0x00, 0x30, 0x36, 0x45, 0x04, 0x16, 0x37, 0x75, 0x77, 0x54, 0x0F, 0x00,  0xD0, 3, 0x07, 0x40, 0x1C,
  0xD1, 3, 0x00, 0x18, 0x1D,  0xD2, 2, 0x01, 0x11,  0xC5, 1, 0x08,  0x36, 1, 0x28,  0x3A, 1 | WAIT, 0x05, 120,  0x29, WAIT, 5,
  0x36, 1, 0x28,  0x3A, 1 | WAIT, 0x55, 120,  0x21, 0,  0x29, WAIT, 15,
};

struct Start { const char *panel; const uint8_t *data; size_t size; };
#define START(name, data) {name, data, sizeof(data)}
static const Start STARTS[] = {
  {"4322", nullptr, 0},                    // the one in the driver
  START("0", START_DEFAULT), START("900", START_0746_1144), START("1500", START_1404_1702),
  START("2000", START_1891_2139), START("2400", START_2251_2649), START("4000", START_3786_4184),
};
static const int START_COUNT = sizeof(STARTS) / sizeof(STARTS[0]);
static const uint32_t SPEEDS[] = {1000000, 2000000, 4000000, 8000000, 10000000, 16000000, 20000000, 26666666, 40000000};
static const int SPEED_COUNT = sizeof(SPEEDS) / sizeof(SPEEDS[0]);

static const int W = 480, H = 320, STRIP = 16, PICTURES = 9;
static const uint16_t BLACK = 0, WHITE = 0xFFFF, RED = 0xF800, GREEN = 0x07E0, BLUE = 0x001F, YELLOW = 0xFFE0, CYAN = 0x07FF, PINK = 0xF81F;

static KedeiTft tft;
static Canvas canvas(W, STRIP);
static Catalog catalog;
static int picture = 1, startNo = 0;
static bool automatic = true;
static uint32_t shownAt = 0;

static std::string settingsText() {
  char t[100];
  snprintf(t, sizeof t, "%.1f MHz, mode %d, start %s, L_CS %s, pulse +%d, drive %d", tft.settings.hz / 1e6, tft.settings.mode, STARTS[startNo].panel,
           tft.settings.selectEachFrame ? "up" : "down", tft.settings.latchUs, tft.settings.drive);
  return t;
}

static void solid(Canvas &c, uint16_t color, uint16_t ink, const char *name) {
  c.rect(0, 0, W, H, color);
  c.text(fontTitle, W / 2, H / 2 + 12, name, ink, Align::Center);
}

static void drawBars(Canvas &c) {
  static const struct { uint16_t color, ink; const char *name; } BARS[] = {
    {WHITE, BLACK, "white"}, {YELLOW, BLACK, "yellow"}, {CYAN, BLACK, "cyan"}, {GREEN, BLACK, "green"},
    {PINK, BLACK, "pink"}, {RED, WHITE, "red"}, {BLUE, WHITE, "blue"}, {BLACK, WHITE, "black"}};
  for (int i = 0; i < 8; i++) {
    c.rect(i * 60, 0, 60, 200, BARS[i].color);
    c.text(fontSmallTitle, i * 60 + 30, 110, BARS[i].name, BARS[i].ink, Align::Center);
  }
  for (int i = 0; i < 64; i++) {           // must get lighter evenly, from left to right
    int x = i * W / 64, w = (i + 1) * W / 64 - x;
    c.rect(x, 200, w, 30, rgb(i * 4, 0, 0));
    c.rect(x, 230, w, 30, rgb(0, i * 4, 0));
    c.rect(x, 260, w, 30, rgb(0, 0, i * 4));
    c.rect(x, 290, w, 30, rgb(i * 4, i * 4, i * 4));
  }
}

static void drawFrame(Canvas &c, int number) {
  c.rect(0, 0, W, H, WHITE);               // one white line all around, on the very edge
  c.rect(1, 1, W - 2, H - 2, BLACK);
  c.rect(0, 0, 40, 40, RED);
  c.text(fontText, 50, 28, "red: top left", WHITE);
  c.rect(W - 40, 0, 40, 40, GREEN);
  c.text(fontText, W - 50, 28, "green: top right", WHITE, Align::Right);
  c.rect(0, H - 40, 40, 40, BLUE);
  c.text(fontText, 50, H - 14, "blue: bottom left", WHITE);
  c.rect(W - 40, H - 40, 40, 40, YELLOW);
  c.text(fontText, W - 50, H - 14, "yellow", WHITE, Align::Right);
  c.text(number ? fontCount : fontTitle, W / 2, 170, number ? std::to_string(number) : "Screen test", WHITE, Align::Center);
  c.text(fontText, W / 2, 215, settingsText(), YELLOW, Align::Center);
}

static void drawLines(Canvas &c, int number) {         // every wrong bit is seen here
  c.rect(0, 0, W, H, BLACK);
  for (int x = 0; x < W / 2; x += 2) c.rect(x, 0, 1, H / 2, WHITE);
  for (int y = 0; y < H / 2; y += 2) c.rect(W / 2, y, W / 2, 1, WHITE);
  for (int y = H / 2; y < H; y += 8)
    for (int x = 0; x < W; x += 8) c.rect(x, y, 8, 8, (x / 8 + y / 8) & 1 ? rgb(0xA8, 0xA8, 0xA8) : rgb(0x50, 0x54, 0x50));
  c.rect(90, 135, 300, 50, BLACK);
  c.text(fontText, W / 2, 167, (number ? std::to_string(number) + ": " : "") + "fine lines, no colours", WHITE, Align::Center);
}

static void drawBox(Canvas &c) {
  PageData d;
  d.position = 14;
  d.inner = catalog.at(14, true); d.outer = catalog.at(14, false);
  d.address = "partsbox.local"; d.address2 = "192.168.1.50";
  drawPage(c, W, H, d);
}

static void draw(int n, int number = 0) {
  uint32_t begin = micros(), sending = 0;
  for (int y0 = 0; y0 < H; y0 += STRIP) {
    canvas.startStrip(y0);
    switch (n) {
      case 1: solid(canvas, RED, WHITE, "1 red"); break;
      case 2: solid(canvas, GREEN, BLACK, "2 green"); break;
      case 3: solid(canvas, BLUE, WHITE, "3 blue"); break;
      case 4: solid(canvas, WHITE, BLACK, "4 white"); break;
      case 5: solid(canvas, BLACK, WHITE, "5 black"); break;
      case 6: drawBars(canvas); break;
      case 7: drawFrame(canvas, number); break;
      case 8: drawBox(canvas); break;
      default: drawLines(canvas, number);
    }
    uint32_t t = micros();
    for (int y = y0; y < y0 + STRIP; y++) tft.row(y, canvas.row(y));
    sending += micros() - t;
  }
  Serial.printf("Picture %d: %lu ms, %lu ms of it sending. %s\n", n, (unsigned long)(micros() - begin) / 1000, (unsigned long)sending / 1000, settingsText().c_str());
  shownAt = millis();
}

static void restart() {
  tft.settings.start = STARTS[startNo].data;
  tft.settings.startSize = STARTS[startNo].size;
  tft.begin();
}

// Which wires does something on the screen board hold? Only before the driver uses the pins.
static void checkWires() {
  static const struct { const char *name; uint8_t pin; } WIRES[] = {
    {"CLK", PIN_SCK}, {"MISO", PIN_MISO}, {"MOSI", PIN_MOSI}, {"L_CS", PIN_LCD_CS}, {"T_CS", PIN_TOUCH_CS}, {"IRQ", PIN_TOUCH_IRQ}};
  Serial.println("Wires (good: all free, only IRQ held high, MISO may be held low. If all are held high, the GND wire is bad):");
  for (auto &w : WIRES) {
    pinMode(w.pin, INPUT_PULLUP); delay(2);
    bool up = digitalRead(w.pin);
    pinMode(w.pin, INPUT_PULLDOWN); delay(2);
    bool down = digitalRead(w.pin);
    Serial.printf("  %-4s GPIO%-2d %s\n", w.name, w.pin, up && down ? "held high" : !up && !down ? "held low" : up ? "free" : "changes, loose wire?");
    pinMode(w.pin, INPUT);
  }
}

// The chip measures its own temperature with two currents. The second value was 1.2 to 1.4 times the first one here,
// so this shows that 5V, GND, CLK, MISO, MOSI and T_CS are right, also when the screen stays white.
static void checkTouchChip() {
  int a = 0, b = 0;
  for (int i = 0; i < 4; i++) a = tft.askTouch(0x87);
  for (int i = 0; i < 4; i++) b = tft.askTouch(0xF7);
  tft.askTouch(0x80);
  bool good = a > 300 && b < 4095 && b * 100 > a * 108 && b * 100 < a * 160;
  Serial.printf("Touch chip: temperature values %d and %d: %s\n", a, b, good ? "it works, so 5V, GND, CLK, MISO, MOSI and T_CS are connected" : "NOT plausible, check the wires");
}

// Which of the wires are swapped? Asks the touch chip slowly, with every possible order of the wires.
static void findSwap() {
  static const uint8_t PINS[] = {PIN_SCK, PIN_MISO, PIN_MOSI, PIN_LCD_CS, PIN_TOUCH_CS, PIN_TOUCH_IRQ};
  static const char *NAMES[] = {"GPIO18", "GPIO19", "GPIO23", "GPIO26", "GPIO27", "GPIO4"};
  int found = 0;
  SPI.endTransaction();                    // the driver keeps it open, and end() would wait for it forever
  SPI.end();
  auto release = [] { for (uint8_t p : PINS) { pinMode(p, INPUT_PULLUP); gpio_set_drive_capability((gpio_num_t)p, GPIO_DRIVE_CAP_0); } };   // weak, two outputs may meet
  for (int n = 0; n < 6 * 6 * 6 * 6; n++) {
    int clk = n % 6, in = n / 6 % 6, out = n / 36 % 6, cs = n / 216;
    if (clk == in || clk == out || clk == cs || in == out || in == cs || out == cs) continue;
    release();
    for (int i : {clk, out, cs}) { digitalWrite(PINS[i], HIGH); pinMode(PINS[i], OUTPUT); digitalWrite(PINS[i], HIGH); }
    auto ask = [&](uint8_t c) {
      uint32_t send = (uint32_t)c << 16, got = 0;
      digitalWrite(PINS[cs], LOW); delayMicroseconds(3);
      for (int b = 31; b >= 0; b--) {
        digitalWrite(PINS[clk], LOW); digitalWrite(PINS[out], send >> b & 1); delayMicroseconds(3);
        got = got << 1 | digitalRead(PINS[in]);
        digitalWrite(PINS[clk], HIGH); delayMicroseconds(3);
      }
      digitalWrite(PINS[cs], HIGH); delayMicroseconds(3);
      return (int)(got >> 3 & 0x1FFF);
    };
    int v[4]; const uint8_t C[] = {0xE7, 0x87, 0xF7, 0x93};
    for (int i = 0; i < 4; i++) { ask(C[i]); ask(C[i]); v[i] = ask(C[i]); }
    ask(0x80);
    bool normal = clk == 0 && in == 1 && out == 2 && cs == 4;
    bool good = v[1] > 300 && v[2] < 4095 && v[2] * 100 > v[1] * 108 && v[2] * 100 < v[1] * 160;
    if (normal || good) Serial.printf("  CLK %s, MISO %s, MOSI %s, T_CS %s: panel %d, temperature %d %d, y %d%s%s\n", NAMES[clk], NAMES[in], NAMES[out], NAMES[cs],
                                      v[0], v[1], v[2], v[3], normal ? " (as in the diagram)" : "", good ? "  <-- answers" : "");
    found += good;
  }
  Serial.printf("%d orders of the wires give an answer. Restart\n", found);
  Serial.flush();
  ESP.restart();
}

static void readTouch() {
  Serial.println("Touch the screen, 15 seconds. x, y, pressure as the chip gives them:");
  int last = 0;
  for (uint32_t end = millis() + 15000; millis() < end; delay(100)) {
    auto mean = [](uint8_t c) { int s = 0, low = 9999, high = 0; for (int i = 0; i < 6; i++) { int a = tft.askTouch(c); s += a; low = min(low, a); high = max(high, a); } return (s - low - high) / 4; };
    int z = mean(0xB3), x = mean(0x93), y = mean(0xD3);
    tft.askTouch(0x80);
    delayMicroseconds(200);
    bool irq = !digitalRead(PIN_TOUCH_IRQ);
    if (z > 30 || irq) { Serial.printf("  %4d %4d %4d  IRQ %s\n", x, y, z, irq ? "low (touched)" : "high"); last++; }
  }
  Serial.printf("%d values. Is the picture still the same?\n", last);
}

// For a screen that stays white: slower, longer pulse, other signal strength, L_CS down, SPI mode 0, then the other
// start values. Runs again and again until a key is pressed.
static void tryAll() {
  static const struct { uint32_t hz; uint8_t drive, pulse; bool select; uint8_t mode; } TRIES[] = {
    {4000000, 1, 0, true, 3}, {4000000, 1, 5, true, 3}, {1000000, 0, 5, true, 3}, {4000000, 2, 5, true, 3}, {4000000, 3, 1, true, 3},
    {4000000, 1, 1, false, 3}, {4000000, 2, 1, false, 3}, {4000000, 1, 1, true, 0}, {4000000, 2, 1, true, 0}, {4000000, 1, 1, false, 0}};
  static const int BUS = sizeof(TRIES) / sizeof(TRIES[0]), OTHERS = START_COUNT - 1;
  auto old = tft.settings;
  int oldStart = startNo;
  Serial.println("Trying everything. Note the big numbers that can be read. Any key stops.");
  for (int i = 0;; i = (i + 1) % (BUS + 2 * OTHERS)) {
    int j = i - BUS;                       // the other start values, first with L_CS up after each frame, then down
    auto t = i < BUS ? TRIES[i] : j < OTHERS ? TRIES[1] : TRIES[5];
    startNo = i < BUS ? 0 : 1 + j % OTHERS;
    tft.settings.hz = t.hz; tft.settings.drive = t.drive; tft.settings.latchUs = t.pulse; tft.settings.selectEachFrame = t.select; tft.settings.mode = t.mode;
    Serial.printf("--- number %d, SPI mode %d\n", i + 1, t.mode);
    restart();
    draw(7, i + 1);
    for (uint32_t t0 = millis(); millis() - t0 < 2500; delay(10))
      if (Serial.available()) { Serial.read(); tft.settings = old; startNo = oldStart; restart(); draw(picture); return; }
  }
}

// For a screen that works: how fast can it go, and which settings does it need?
static void compare() {
  static const struct { uint32_t hz; uint8_t mode, drive, pulse; bool select; } TRIES[] = {
    {4000000, 0, 1, 1, true}, {8000000, 0, 1, 0, true}, {16000000, 0, 1, 0, true}, {20000000, 0, 1, 0, true}, {26666666, 0, 1, 0, true},
    {4000000, 3, 1, 1, true}, {4000000, 0, 2, 1, true}, {4000000, 0, 1, 1, false}};
  auto old = tft.settings;
  Serial.println("Comparing. Note the numbers that are not perfect. Any key stops.");
  for (int i = 0;; i = (i + 1) % 8) {
    auto &t = TRIES[i];
    tft.settings.hz = t.hz; tft.settings.mode = t.mode; tft.settings.drive = t.drive; tft.settings.latchUs = t.pulse; tft.settings.selectEachFrame = t.select;
    Serial.printf("--- number %d\n", i + 1);
    restart();
    for (int n : {7, 9}) {
      draw(n, i + 1);
      for (uint32_t t0 = millis(); millis() - t0 < 3000; delay(10))
        if (Serial.available()) { Serial.read(); tft.settings = old; restart(); draw(picture); return; }
    }
  }
}

static void help() {
  Serial.println("1 to 9 picture: red, green, blue, white, black, bars, corners, page of the box, fine lines\n"
                 "a one after the other   b start the screen again   r turn by 180 degrees\n"
                 "+ - speed   p longer pulse on T_CS   d strength of the signals   m SPI mode   l L_CS up after each frame or down   s next start values\n"
                 "w try everything   v compare speeds   c check the touch chip   t read touch   x look for swapped wires   R restart the ESP32   h this help");
}

static void key(char k) {
  static const uint8_t PULSES[] = {0, 1, 5, 20};
  if (k <= ' ') return;
  automatic = false;
  auto &s = tft.settings;
  int speed = 0;
  while (speed < SPEED_COUNT - 1 && SPEEDS[speed] != s.hz) speed++;
  switch (k) {
    case 'a': automatic = true; return;
    case 'b': restart(); break;
    case 'r': s.upsideDown = !s.upsideDown; restart(); break;
    case '+': case '-':                                  // a new start, because a wrong bit can also reset the panel
      s.hz = SPEEDS[constrain(speed + (k == '+' ? 1 : -1), 0, SPEED_COUNT - 1)]; restart(); break;
    case 'p': for (int i = 0; i < 4; i++) if (PULSES[i] == s.latchUs) { s.latchUs = PULSES[(i + 1) % 4]; break; } restart(); break;
    case 'd': s.drive = (s.drive + 1) % 4; restart(); checkTouchChip(); break;
    case 'm': s.mode = 3 - s.mode; restart(); break;
    case 'l': s.selectEachFrame = !s.selectEachFrame; restart(); break;
    case 's': startNo = (startNo + 1) % START_COUNT; restart(); break;
    case 'w': tryAll(); return;
    case 'v': compare(); return;
    case 'c': checkTouchChip(); return;
    case 't': readTouch(); return;
    case 'x': findSwap(); return;
    case 'R': ESP.restart(); return;
    default:
      if (k < '1' || k > '9') { help(); return; }
      picture = k - '0';
  }
  draw(picture);
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.printf("\nScreen test. %s, revision %d, %lu MB flash\n", ESP.getChipModel(), ESP.getChipRevision(), (unsigned long)ESP.getFlashChipSize() >> 20);
  catalog.load(std::string((const char *)FIRST_CATALOG, FIRST_CATALOG_SIZE));
  checkWires();
  pinMode(PIN_TOUCH_IRQ, INPUT_PULLUP);
  restart();
  checkTouchChip();
  help();
  draw(picture);
}

void loop() {
  if (Serial.available()) key(Serial.read());
  if (automatic && millis() - shownAt > 3000) {
    picture = picture % PICTURES + 1;
    draw(picture);
  }
  delay(5);
}
#endif
