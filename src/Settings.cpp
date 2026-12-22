#include "Settings.h"
#include <EEPROM.h>
#include "config.h"

namespace {
// Bump the magic if the layout changes. New fields go at the end of Settings, so
// that older versions can still be read.
constexpr uint32_t MAGIC_V1 = 0x4D564E32;  // "MVN2": intensity, tz
constexpr uint32_t MAGIC = 0x4D564E33;     // "MVN3": + otaHash

struct Stored {
  uint32_t magic;
  Settings s;
};
}  // namespace

void Settings::load() {
  EEPROM.begin(sizeof(Stored));
  Stored st;
  EEPROM.get(0, st);
  if ((st.magic == MAGIC || st.magic == MAGIC_V1) && st.s.intensity <= 15 &&
      memchr(st.s.tz, 0, sizeof(st.s.tz))) {
    *this = st.s;
    // Not present in V1; anything but a full hash means "no password".
    if (st.magic == MAGIC_V1 || strnlen(otaHash, sizeof(otaHash)) != 32) otaHash[0] = 0;
    return;
  }
  intensity = DEFAULT_INTENSITY;
  strncpy(tz, DEFAULT_TZ, sizeof(tz) - 1);
  tz[sizeof(tz) - 1] = 0;
  otaHash[0] = 0;
}

void Settings::save() {
  Stored st{MAGIC, *this};
  EEPROM.put(0, st);
  EEPROM.commit();
}
