#pragma once
#include <Arduino.h>

// Actions shared by the serial console and the web UI (implemented in main.cpp).
namespace app {

void showMessage(const char* text, bool loop);  // UTF-8 text
void stopMessage();
void setBrightness(int level);                  // 0..15, persisted
void setTimezone(const char* posixTz);          // persisted

// Firmware update feedback on the display.
void updateProgress(int percent);
void updateFailed();

// Current state as a JSON object, for the web UI.
String statusJson();

// Escape a string for use inside a JSON string literal.
String jsonEscape(const String& in);

}  // namespace app
