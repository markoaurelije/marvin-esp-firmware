#include "Console.h"

void Console::poll() {
  while (Serial.available()) {
    uint8_t c = Serial.read();
    char prev = prev_;
    prev_ = c;
    if (c == '\n' && prev == '\r') continue;  // CRLF counts as one newline

    if (c == '\r' || c == '\n') {
      Serial.println();
      line_[len_] = 0;
      dispatch();
      len_ = 0;
      prompt();
    } else if (c == 0x08 || c == 0x7F) {  // backspace / delete
      if (len_ > 0) {
        // Remove a whole UTF-8 character: continuation bytes are 10xxxxxx.
        do len_--;
        while (len_ > 0 && (static_cast<uint8_t>(line_[len_]) & 0xC0) == 0x80);
        Serial.print(F("\b \b"));
      }
    } else if (c >= 0x20 && len_ < MAX_LINE - 1) {
      line_[len_++] = c;
      Serial.write(c);
    }
  }
}

const char* Console::rest(int skip) const {
  const char* p = raw_;
  for (int i = 0; i <= skip; i++) {
    while (*p == ' ') p++;
    if (i == skip || !*p) break;
    while (*p && *p != ' ') p++;
  }
  return p;
}

void Console::dispatch() {
  memcpy(raw_, line_, len_ + 1);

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
