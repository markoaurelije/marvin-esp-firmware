#pragma once
#include <Arduino.h>

// Line-based serial console: echoes typed characters, handles backspace,
// splits each line into whitespace-separated arguments ("double quotes"
// group words, e.g. an SSID with spaces) and passes them to the handler.
class Console {
 public:
  static constexpr int MAX_ARGS = 6;
  using Handler = void (*)(int argc, char* argv[]);

  explicit Console(Handler h) : handler_(h) {}
  void poll();
  void prompt() { Serial.print(F("> ")); }

 private:
  void dispatch();

  Handler handler_;
  char line_[128] = {};
  size_t len_ = 0;
};
