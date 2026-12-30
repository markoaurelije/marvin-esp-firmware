// KeDei 3.5 inch SPI TFTLCD, version 6.3, 480 x 320. Not a normal ILI9486 board: three 74HC595 shift
// registers turn every 4 bytes into one write on a 16-bit bus, and data/command and reset are bits in them.
// TESTED on 2026-12-30 with a board marked 2016/11/1 (R2 fitted, R1 empty, panel number 4322), on an ESP32 with
// 38 pins and jumper wires: good pictures at 4, 8, 16, 20 and 26.7 MHz, in SPI mode 0 and 3. Both directions of the picture are right.
// - L_CS must go up after every 4 bytes, before the pulse on T_CS. With L_CS down all the time there is no picture.
// - A bad GND wire looks like a broken driver: the screen stays white and the touch chip answers only sometimes.
// The protocol comes from projects for the Raspberry Pi. Only facts were taken from them, no code:
// - Protocol and start values: https://github.com/kolomiichenko/kedei-lcd (docs/PROTOCOL.md), board of 2018/4/9
// - L_CS up after every 4 bytes: https://github.com/klabit87/KeDei-3.5-SPI-TFTLCD_v6.1 (docs/hardware-protocol.md),
//   board of 2016/5/1. The seven sets of start values of the maker's driver are there in tests/fixtures
// - The same start values on a board of 2016/11/1: https://github.com/MoowGlax/R-Pi3---Kedei-LCD
// NOT TESTED: other panels. Two resistors tell the kind, the touch chip measures them: R2 alone = 4322, this one.
// R1 alone = 0, it needs other start values: https://github.com/ykalchev/RaspberryPi_KeDei_35_lcd_v63
#ifdef SCREEN_KEDEI35
#include <Arduino.h>
#include <SPI.h>
#include <driver/gpio.h>
#include <soc/gpio_struct.h>
#include "KedeiTft.h"

static const uint32_t TOUCH_HZ = 2000000;
static const uint8_t WAIT = 0x80;                        // after the values follows a pause in ms
static const uint8_t START[] = {                         // command, number of values, values
  0x00, WAIT, 10,
  0xFF, 0, 0xFF, WAIT, 10,
  0xFF, 0, 0xFF, 0, 0xFF, 0, 0xFF, WAIT, 15,
  0x11, WAIT, 150,                                       // leave sleep
  0xB0, 1, 0x00,
  0xB3, 4, 0x02, 0x00, 0x00, 0x00,
  0xB9, 4, 0x01, 0x00, 0x0F, 0x0F,
  0xC0, 8, 0x13, 0x3B, 0x00, 0x02, 0x00, 0x01, 0x00, 0x43,
  0xC1, 4, 0x08, 0x0F, 0x08, 0x08,
  0xC4, 4, 0x11, 0x07, 0x03, 0x04,
  0xC6, 1, 0x00,
  0xC8, 20, 0x03, 0x03, 0x13, 0x5C, 0x03, 0x07, 0x14, 0x08, 0x00, 0x21, 0x08, 0x14, 0x07, 0x53, 0x0C, 0x13, 0x03, 0x03, 0x21, 0x00,
  0x35, 1, 0x00,
  0x36, 1, 0x68,                                         // landscape, blue and red swapped
  0x3A, 1, 0x55,                                         // 16 bits per pixel
  0x44, 2, 0x00, 0x01,
  0xD0, 4, 0x07, 0x07, 0x1D, 0x03,
  0xD1, 3, 0x03, 0x30, 0x10,
  0xD2, 3, 0x03, 0x14, 0x04,
  0x29, WAIT, 30,                                        // screen on
  0xB4, 1, 0x00,
};

void KedeiTft::open(uint32_t hz, uint8_t mode) {
  close();
  SPI.beginTransaction(SPISettings(hz, MSBFIRST, mode == 3 ? SPI_MODE3 : SPI_MODE0));
  open_ = true;
}
void KedeiTft::close() {
  if (open_) SPI.endTransaction();
  open_ = false;
}

// Straight to the registers: with digitalWrite a picture takes twice as long.
static_assert(PIN_LCD_CS < 32 && PIN_TOUCH_CS < 32, "these registers are for GPIO0 to 31");
void KedeiTft::frame(uint32_t bits) {
  const uint32_t select = 1u << PIN_LCD_CS, latch = 1u << PIN_TOUCH_CS;
  if (settings.selectEachFrame) GPIO.out_w1tc = select;
  SPI.write32(bits);
  if (settings.selectEachFrame) GPIO.out_w1ts = select;  // must be up before T_CS goes down
  GPIO.out_w1tc = latch;                                 // this pulse moves the 4 bytes to the panel
  if (settings.latchUs) delayMicroseconds(settings.latchUs);
  GPIO.out_w1tc = latch;                                 // once more: keeps it down a little longer
  GPIO.out_w1ts = latch;
}

void KedeiTft::begin() {
  pinMode(PIN_LCD_CS, OUTPUT); digitalWrite(PIN_LCD_CS, HIGH);
  pinMode(PIN_TOUCH_CS, OUTPUT); digitalWrite(PIN_TOUCH_CS, HIGH);
  if (!begun_) SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, -1);
  begun_ = true;
  for (uint8_t pin : {PIN_SCK, PIN_MOSI, PIN_LCD_CS, PIN_TOUCH_CS}) gpio_set_drive_capability((gpio_num_t)pin, (gpio_drive_cap_t)settings.drive);
  panel_ = readPanel();                                  // needed: the panel stays white until the touch chip was asked
  Serial.printf("Screen: panel number %d, %s\n", panel_, panel_ < 0 ? "the touch chip doesn't answer"
                : abs(panel_ - 4322) < 80 ? "the driver has its start values" : "4322 expected: another panel, or the touch chip doesn't answer");

  open(settings.hz, settings.mode);
  if (!settings.selectEachFrame) digitalWrite(PIN_LCD_CS, LOW);
  frame(0x00010000); delay(50);                          // reset
  frame(0x00000000); delay(100);
  frame(0x00010000); delay(50);
  const uint8_t *p = settings.start ? settings.start : START, *end = p + (settings.start ? settings.startSize : sizeof(START));
  while (p < end) {
    uint8_t c = *p++, n = *p++;
    command(c);
    for (int i = n & ~WAIT; i > 0; i--) value(*p++ ^ (c == 0x36 && settings.upsideDown ? 0xC0 : 0));
    if (n & WAIT) delay(*p++);
  }
}

void KedeiTft::window(uint8_t c, uint16_t from, uint16_t to) {
  command(c);
  value(from >> 8); value(from & 0xFF); value(to >> 8); value(to & 0xFF);
}

void KedeiTft::row(int y, const uint16_t *p) {           // the panel doesn't go on to the next row by itself
  window(0x2B, y, height() - 1);
  window(0x2A, 0, width() - 1);
  command(0x2C);
  for (int x = 0; x < width(); x++) value(p[x]);
}

static int ask(uint8_t c) {
  digitalWrite(PIN_TOUCH_CS, LOW);
  uint32_t r = SPI.transfer32((uint32_t)c << 16);
  digitalWrite(PIN_TOUCH_CS, HIGH);
  return (r >> 8 & 0xFF) << 5 | (r & 0xFF) >> 3;         // one bit too many: it is 0 if a chip answers
}

int KedeiTft::askTouch(uint8_t c) {
  window(0x2B, 320, 320); window(0x2A, 479, 479); command(0x29);   // outside the picture, so that nothing here lands in it
  digitalWrite(PIN_LCD_CS, HIGH);
  open(TOUCH_HZ, 3);
  int answer = ask(c);
  open(settings.hz, settings.mode);
  if (!settings.selectEachFrame) digitalWrite(PIN_LCD_CS, LOW);
  return answer;
}

// Calculated like in the maker's own driver, so that the number can be compared: full scale is 4322 there, not 4095.
int KedeiTft::readPanel() {
  open(TOUCH_HZ, 3);
  for (int i = 0; i < 21; i++) ask(0xE7);
  delay(50);
  int sum = 0, low = 0xFFFF, high = 0;
  for (int i = 0; i < 21; i++) { int a = ask(0xE7); sum += a; low = min(low, a); high = max(high, a); }
  ask(0x80);
  delay(10);
  return low > 4095 ? -1 : (sum - low - high) / 18;
}

Display *makeDisplay() { return new KedeiTft; }
#endif
