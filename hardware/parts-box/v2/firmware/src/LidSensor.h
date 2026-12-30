#pragma once
#include <Preferences.h>
#include "LidCode.h"

// Reads the windows in the lid with five infrared sensors.
class LidSensor {
 public:
  void begin();
  void loop();
  int position() const { return position_; }             // 0 = closed, 1 to 23, -1 = between two clicks, LID_ABSENT = no box
  int value(int i) const { return value_[i]; }           // light that comes back, 0 to 4095
  int threshold(int i) const { return threshold_[i]; }

  // Learning: start, turn the lid once around, stop. Sets the middle between the values for plastic and window.
  void startLearning();
  bool stopLearning();                                   // false: too little difference at a sensor, nothing changed
  bool learning() const { return learning_; }

 private:
  void measure();
  Preferences store_;
  int value_[LID_SENSOR_COUNT] = {}, threshold_[LID_SENSOR_COUNT], low_[LID_SENSOR_COUNT], high_[LID_SENSOR_COUNT];
  int position_ = -1, candidate_ = -1, same_ = 0;
  uint32_t last_ = 0;
  bool learning_ = false;
};
