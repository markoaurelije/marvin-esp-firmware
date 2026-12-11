#include "Settings.h"
#include <EEPROM.h>
#include "config.h"

namespace {
constexpr uint32_t MAGIC = 0x4D564E32;  // "MVN2"; bump if the layout changes

struct Stored {
  uint32_t magic;
  Settings s;
};
}  // namespace

void Settings::load() {
  EEPROM.begin(sizeof(Stored));
  Stored st;
  EEPROM.get(0, st);
  if (st.magic == MAGIC && st.s.intensity <= 15 && memchr(st.s.tz, 0, sizeof(st.s.tz))) {
    *this = st.s;
    return;
  }
  intensity = DEFAULT_INTENSITY;
  strncpy(tz, DEFAULT_TZ, sizeof(tz) - 1);
  tz[sizeof(tz) - 1] = 0;
}

void Settings::save() {
  Stored st{MAGIC, *this};
  EEPROM.put(0, st);
  EEPROM.commit();
}
