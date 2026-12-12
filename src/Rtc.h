#pragma once
#include <time.h>

// PCF8563 real-time clock on the MarVin2 tile (I2C address 0x51).
// The RTC keeps UTC; the time zone is applied by the firmware as before.
namespace rtc {

enum class Status {
  Missing,    // no ACK on the bus, or a read failed
  TimeLost,   // chip answers, but its time can't be trusted (VL flag, stopped, or bad values)
  Ok,         // chip answers and holds a valid time
};

// Start I2C and probe the chip. Safe to call when nothing is connected.
// On Ok, utcOut holds the time read from the chip.
Status begin(time_t& utcOut);

// True if the chip answered the last probe or access.
bool present();

// Read the chip's time. Returns the same status values as begin().
Status read(time_t& utcOut);

// Set the chip's time (UTC). Clears the low-voltage flag and starts the oscillator.
bool write(time_t utc);

const char* statusName(Status s);

}  // namespace rtc
