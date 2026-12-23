#pragma once
// The differences between the ESP8266 and ESP32 Arduino cores, in one place.
#include <Arduino.h>

#ifdef ESP32
#include <ESPmDNS.h>
#include <WebServer.h>
#include <WiFi.h>
using HttpServer = WebServer;
constexpr const char* CHIP_NAME = "esp32";
constexpr int WIFI_ENC_OPEN = WIFI_AUTH_OPEN;
#else
#include <ESP8266WebServer.h>
#include <ESP8266WiFi.h>
#include <ESP8266mDNS.h>
using HttpServer = ESP8266WebServer;
constexpr const char* CHIP_NAME = "esp8266";
constexpr int WIFI_ENC_OPEN = ENC_TYPE_NONE;
#endif
