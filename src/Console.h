#pragma once
#include <Arduino.h>

// Line-based serial console: echoes typed characters, handles backspace,
// splits each line into whitespace-separated arguments ("double quotes"
// group words, e.g. an SSID with spaces) and passes them to the handler.
// UTF-8 input is accepted and passed through unchanged.
class Console {
 public:
  static constexpr int MAX_ARGS = 6;
  using Handler = void (*)(int argc, char* argv[]);

  explicit Console(Handler h) : handler_(h) {}
  void poll();
  void prompt() { Serial.print(F("> ")); }

  // The current line exactly as typed after the first `skip` words
  // (leading spaces removed, quotes kept). Valid inside the handler.
  const char* rest(int skip) const;

 private:
  static constexpr size_t MAX_LINE = 160;
  void dispatch();

  Handler handler_;
  char line_[MAX_LINE] = {};
  char raw_[MAX_LINE] = {};  // untokenized copy of the line
  size_t len_ = 0;
  char prev_ = 0;
};
