// MarVin2 parts box, version 2. The screen shows what is under the opening of the lid, the web page holds the catalog.
#include <Arduino.h>
#include <LittleFS.h>
#include <memory>
#include "Box.h"
#include "Display.h"
#include "Net.h"
#include "Page.h"
#include "assets.h"

static const char FILE_NOW[] = "/catalog.csv", FILE_NEW[] = "/catalog.new";
static const int STRIP = 16;

static Box box;
static Display *display;
static std::unique_ptr<Canvas> canvas;
static std::vector<uint32_t> sent;        // checksum of each row on the screen

void Box::begin() {
  if (!LittleFS.begin(true)) Serial.println("Storage: not usable, changes will be lost");
  File f = LittleFS.open(FILE_NOW);
  std::string text;
  if (f) { text.resize(f.size()); text.resize(f.read((uint8_t *)text.data(), text.size())); f.close(); }
  std::string error = text.empty() ? "nothing stored yet" : catalog.load(text);
  if (!error.empty()) {
    Serial.printf("Catalog: %s, using the built-in one\n", error.c_str());
    error = catalog.load(std::string((const char *)FIRST_CATALOG, FIRST_CATALOG_SIZE));
    if (!error.empty()) Serial.printf("Built-in catalog: %s\n", error.c_str());
  }
  lid.begin();
}

bool Box::save() {                        // first a new file, then the name: a power cut can't leave half a catalog
  std::string text = catalog.csv();
  File f = LittleFS.open(FILE_NEW, "w");
  if (!f) return false;
  bool ok = f.write((const uint8_t *)text.data(), text.size()) == text.size();
  f.close();
  return ok && LittleFS.rename(FILE_NEW, FILE_NOW);
}

// The closest compartment with the same part: the white LEDs are in several.
static int nearest(const std::string &label) {
  int from = max(0, box.lid.position()), best = box.findPosition;
  for (int p = 1; p < LID_POSITIONS; p++)
    for (bool inner : {true, false})
      if (box.catalog.at(p, inner).label == label && abs(lidClicks(from, p)) < abs(lidClicks(from, best))) best = p;
  return best;
}

static void draw() {
  PageData d;
  d.position = box.lid.position();
  if (d.position > 0) { d.inner = box.catalog.at(d.position, true); d.outer = box.catalog.at(d.position, false); }
  d.message = box.message; d.message2 = box.message2;
  netStatus(d.address, d.address2);
  if (box.findPosition) {
    d.find = box.catalog.at(box.findPosition, box.findInner).label;
    if (d.find.empty()) box.findPosition = 0; else d.findPosition = nearest(d.find);
  }
  const int w = display->width(), h = display->height();
  bool any = false;
  for (int y0 = 0; y0 < h; y0 += STRIP) {
    canvas->startStrip(y0);
    drawPage(*canvas, w, h, d);
    for (int y = y0; y < min(h, y0 + STRIP); y++) {
      const uint16_t *p = canvas->row(y);
      uint32_t sum = 2166136261u;
      for (int x = 0; x < w; x++) sum = (sum ^ p[x]) * 16777619u;
      if (sum == sent[y]) continue;
      sent[y] = sum;
      display->row(y, p);
      any = true;
    }
  }
  if (any) display->done();
}

void setup() {
  Serial.begin(115200);
  box.begin();
  display = makeDisplay();
  display->begin();
  canvas = std::make_unique<Canvas>(display->width(), STRIP);
  sent.assign(display->height(), 0);
  box.redraw = draw;
  netBegin(box);
}

void loop() {
  static uint32_t lastDraw = 0, lastLog = 0, revision = 0, foundAt = 0;
  static int position = -2, find = -1;
  box.lid.loop();
  netLoop();

  if (box.findPosition && box.lid.position() > 0) {          // found: show it for 5 seconds, then stop looking
    std::string label = box.catalog.at(box.findPosition, box.findInner).label;
    bool here = box.catalog.at(box.lid.position(), true).label == label || box.catalog.at(box.lid.position(), false).label == label;
    if (!here) foundAt = 0;
    else if (!foundAt) foundAt = millis() | 1;
    else if (millis() - foundAt > 5000) { box.findPosition = 0; foundAt = 0; }
  }
  bool now = position != box.lid.position() || revision != box.revision || find != box.findPosition;
  if (now || millis() - lastDraw > 1000) {                   // once a second for the Wi-Fi lines
    position = box.lid.position(); revision = box.revision; find = box.findPosition;
    draw();
    lastDraw = millis();
  }
  if (millis() - lastLog > 5000) {
    lastLog = millis();
    Serial.printf("Lid: %d, sensors:", box.lid.position());
    for (int i = 0; i < LID_SENSOR_COUNT; i++) Serial.printf(" %d/%d", box.lid.value(i), box.lid.threshold(i));
    Serial.println();
  }
  delay(2);
}
