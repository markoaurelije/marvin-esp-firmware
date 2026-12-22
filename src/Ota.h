#pragma once
#include <ESP8266WebServer.h>

// Firmware updates over Wi-Fi, through the web server:
//   GET  /update            minimal upload form
//   POST /update[?md5=...]  multipart upload of firmware.bin, then reboot
// Protected by HTTP digest auth (user "ota"). Updates are refused until a
// password is set, which is only possible over the USB console. Only a hash of
// the password is stored.
namespace ota {

constexpr size_t MIN_PASSWORD = 8;

bool setPassword(const char* password);  // false if shorter than MIN_PASSWORD
void disable();
bool enabled();

void attach(ESP8266WebServer& server);
void loop();  // reboots shortly after a successful update

}  // namespace ota
