#include "Console.h"

void Console::poll() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r' || c == '\n') {
      Serial.println();
      line_[len_] = 0;
      dispatch();
      len_ = 0;
      prompt();
    } else if (c == 0x08 || c == 0x7F) {  // backspace / delete
      if (len_ > 0) {
        len_--;
        Serial.print(F("\b \b"));
      }
    } else if (c >= 0x20 && len_ < sizeof(line_) - 1) {
      line_[len_++] = c;
      Serial.write(c);
    }
  }
}

void Console::dispatch() {
  char* argv[MAX_ARGS];
  int argc = 0;
  char* p = line_;
  while (*p && argc < MAX_ARGS) {
    while (*p == ' ') p++;
    if (!*p) break;
    if (*p == '"') {
      argv[argc++] = ++p;
      while (*p && *p != '"') p++;
    } else {
      argv[argc++] = p;
      while (*p && *p != ' ') p++;
    }
    if (*p) *p++ = 0;
  }
  if (argc > 0) handler_(argc, argv);
}
