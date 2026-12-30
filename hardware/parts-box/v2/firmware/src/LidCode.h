#pragma once
#include <stdint.h>

// The code in the lid. fusion/build_box.py reads LID_PATTERN and LID_SENSORS from this file, so the
// windows in the plastic and the firmware can't differ.
//
// The lid has 24 fields, one for each click, counted to the right from its closed side.
// 1 = plastic (reflects), 0 = window (nothing comes back).
constexpr int LID_ABSENT = -2;        // no sensor sees anything: the ribbon cable is not plugged in
// The sensors sit in the holder above the fields with these numbers when the lid is closed.
constexpr char LID_PATTERN[] = "001110010011011001010110";
constexpr uint8_t LID_SENSORS[] = {2, 6, 7, 13, 14};
constexpr int LID_POSITIONS = 24;
constexpr int LID_SENSOR_COUNT = 5;

// Bit i is set when sensor i sees plastic, with the lid turned to this position.
constexpr uint8_t lidBits(int position) {
  uint8_t b = 0;
  for (int i = 0; i < LID_SENSOR_COUNT; i++)
    if (LID_PATTERN[(LID_SENSORS[i] - position + LID_POSITIONS) % LID_POSITIONS] == '1') b |= 1 << i;
  return b;
}

// Position 0 to 23, or -1 for a pattern that no position has: the lid is between two clicks, missing,
// or a sensor is broken.
constexpr int lidPosition(uint8_t bits) {
  for (int p = 0; p < LID_POSITIONS; p++)
    if (lidBits(p) == bits) return p;
  return -1;
}

// Shortest way in clicks. Positive = to the right (counterclockwise from above).
constexpr int lidClicks(int from, int to) {
  int d = (to - from + LID_POSITIONS) % LID_POSITIONS;
  return d > LID_POSITIONS / 2 ? d - LID_POSITIONS : d;
}

constexpr bool lidCodeIsGood() {
  for (int a = 0; a < LID_POSITIONS; a++) {
    if (lidBits(a) == 0 || lidBits(a) == (1 << LID_SENSOR_COUNT) - 1) return false;   // looks like no lid, or like stray light
    if (lidPosition(lidBits(a)) != a) return false;
    uint8_t x = lidBits(a) ^ lidBits((a + 1) % LID_POSITIONS);
    if ((x & (x - 1)) == 0) return false;                       // neighbours differ in two sensors or more
  }
  return true;
}
static_assert(sizeof(LID_PATTERN) == LID_POSITIONS + 1 && lidCodeIsGood(), "the lid code is ambiguous");
