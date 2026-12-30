#include "LidSensor.h"
#include <Arduino.h>
#include "config.h"

static_assert(sizeof(PIN_LID) == LID_SENSOR_COUNT, "one pin for each sensor");

void LidSensor::begin() {
  pinMode(PIN_LID_LED, OUTPUT);
  digitalWrite(PIN_LID_LED, LOW);
  store_.begin("lid");
  for (int i = 0; i < LID_SENSOR_COUNT; i++) threshold_[i] = LID_THRESHOLD;
  if (store_.getBytesLength("threshold") == sizeof threshold_) store_.getBytes("threshold", threshold_, sizeof threshold_);
  for (int i = 0; i < 4; i++) { last_ = millis() - 20; loop(); }     // the position is known before the first page is drawn
}

// The phototransistors pull the inputs down. Measured once without and once with the LEDs, so that light from
// the room doesn't count.
void LidSensor::measure() {
  int dark[LID_SENSOR_COUNT];
  for (int i = 0; i < LID_SENSOR_COUNT; i++) dark[i] = analogRead(PIN_LID[i]);
  digitalWrite(PIN_LID_LED, HIGH);
  delayMicroseconds(300);
  for (int i = 0; i < LID_SENSOR_COUNT; i++) value_[i] = max(0, dark[i] - (int)analogRead(PIN_LID[i]));
  digitalWrite(PIN_LID_LED, LOW);
}

void LidSensor::loop() {
  if (millis() - last_ < 20) return;
  last_ = millis();
  measure();
  uint8_t bits = 0;
  for (int i = 0; i < LID_SENSOR_COUNT; i++) {
    if (value_[i] > threshold_[i]) bits |= 1 << i;
    if (learning_) { low_[i] = min(low_[i], value_[i]); high_[i] = max(high_[i], value_[i]); }
  }
  int p = bits ? lidPosition(bits) : LID_ABSENT;
  same_ = p == candidate_ ? same_ + 1 : 1;
  candidate_ = p;
  if (same_ >= 4) position_ = p;                          // 80 ms the same: the lid stands still, or turns slowly
}

void LidSensor::startLearning() {
  for (int i = 0; i < LID_SENSOR_COUNT; i++) { low_[i] = 4095; high_[i] = 0; }
  learning_ = true;
}

bool LidSensor::stopLearning() {
  if (!learning_) return false;
  learning_ = false;
  for (int i = 0; i < LID_SENSOR_COUNT; i++) if (high_[i] - low_[i] < LID_CONTRAST) return false;
  for (int i = 0; i < LID_SENSOR_COUNT; i++) threshold_[i] = (low_[i] + high_[i]) / 2;
  store_.putBytes("threshold", threshold_, sizeof threshold_);
  return true;
}
