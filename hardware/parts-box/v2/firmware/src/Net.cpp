#include "Net.h"
#include <Arduino.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <WebServer.h>
#include <WiFi.h>
#include "Ota.h"
#include "assets.h"
#include "config.h"

static WebServer server(80);
static Preferences store;
static Box *box;
static String boxName, setupKey;
static bool setupOn = false, mdnsOn = false;
static uint32_t lostSince = 0, restartAt = 0;
static const size_t MAX_CSV = 24000;

static void answer(int code, const std::string &text, const char *type = "text/plain; charset=utf-8") {
  server.sendHeader("Cache-Control", "no-store");
  server.send(code, type, text.c_str());
}

// Other web pages can't send this header to the box, so they can't change anything while you have them open.
static bool allowed() {
  if (server.hasHeader("X-Parts-Box")) return true;
  answer(403, "The header X-Parts-Box is missing.");
  return false;
}

static void sendState() {
  std::string o = "{\"name\":" + jsonText(boxName.c_str()) + ",\"position\":" + std::to_string(box->lid.position()) +
                  ",\"revision\":" + std::to_string(box->revision) + ",\"find\":" + std::to_string(box->findPosition) +
                  ",\"findInner\":" + (box->findInner ? "true" : "false") + ",\"learning\":" + (box->lid.learning() ? "true" : "false") +
                  ",\"setup\":" + (server.client().localIP() == WiFi.softAPIP() && setupOn ? "true" : "false") + ",\"sensors\":[";
  for (int i = 0; i < LID_SENSOR_COUNT; i++)
    o += (i ? ",[" : "[") + std::to_string(box->lid.value(i)) + "," + std::to_string(box->lid.threshold(i)) + "]";
  answer(200, o + "]}", "application/json");
}

static void changed(const std::string &error) {
  if (!error.empty()) return answer(400, error);
  box->revision++;
  if (!box->save()) return answer(500, "Changed, but it could not be stored. It is lost at the next power cut.");
  answer(200, "ok");
}

static void changeCell() {
  if (!allowed()) return;
  changed(box->catalog.set(server.arg("position").toInt(), server.arg("ring") == "inner", server.arg("field").c_str(), server.arg("value").c_str()));
}

static void loadCsv() {
  if (!allowed()) return;
  String body = server.arg("plain");
  if (body.length() > MAX_CSV) return answer(413, "The file is too big.");
  changed(box->catalog.load(body.c_str()));
}

static void find() {
  if (!allowed()) return;
  int p = server.arg("position").toInt();
  if (p < 0 || p >= LID_POSITIONS) return answer(400, "Unknown position.");
  box->findInner = server.arg("ring") == "inner";
  box->findPosition = p;
  answer(200, "ok");
}

static void learn() {
  if (!allowed()) return;
  if (server.arg("do") == "start") { box->lid.startLearning(); return answer(200, "ok"); }
  if (box->lid.stopLearning()) return answer(200, "ok");
  answer(409, "At one sensor the difference between plastic and window is too small. Nothing was changed.");
}

static void setName() {
  if (!allowed()) return;
  String n = server.arg("name");
  bool ok = n.length() >= 1 && n.length() <= 24 && n[0] != '-' && !n.endsWith("-");
  for (char c : n) ok = ok && ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-');
  if (!ok) return answer(400, "Only small letters, digits and hyphens, 24 at most.");
  store.putString("name", n);
  restartAt = millis() + 800;
  answer(200, "ok");
}

static void setWifi() {
  if (!allowed()) return;
  if (!setupOn || server.client().localIP() != WiFi.softAPIP()) return answer(403, "The Wi-Fi can only be set while you are connected to the box directly.");
  String ssid = server.arg("ssid"), key = server.arg("key");
  if (ssid.isEmpty() || ssid.length() > 32 || key.length() > 63 || (key.length() && key.length() < 8)) return answer(400, "Name or password of the Wi-Fi is not possible.");
  store.putString("ssid", ssid);
  store.putString("key", key);
  restartAt = millis() + 800;
  answer(200, "ok");
}

// The box opens its own Wi-Fi when it can't reach yours. The password is on the screen.
static void startSetup() {
  if (setupOn) return;
  WiFi.mode(WIFI_AP_STA);
  setupOn = WiFi.softAP(boxName.c_str(), setupKey.c_str());
}

void netBegin(Box &b) {
  box = &b;
  store.begin("net");
  boxName = store.getString("name", DEFAULT_NAME);
  WiFi.persistent(false);
  WiFi.setHostname(boxName.c_str());
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.enableIPv6();                                     // without an IPv6 address a Mac waits 5 seconds for the name.local
  setupKey = store.getString("setupKey");                // made up once, also the password for updates
  if (setupKey.isEmpty()) {
    for (int i = 0; i < 8; i++) setupKey += (char)('0' + esp_random() % 10);
    store.putString("setupKey", setupKey);
  }
  String ssid = store.getString("ssid");
  if (ssid.isEmpty()) startSetup();
  else WiFi.begin(ssid.c_str(), store.getString("key").c_str());
  lostSince = millis();

  static const char *headers[] = {"X-Parts-Box"};
  server.collectHeaders(headers, 1);
  server.on("/", HTTP_GET, [] {
    server.sendHeader("Content-Encoding", "gzip");
    server.sendHeader("Cache-Control", "no-cache");
    server.send_P(200, "text/html; charset=utf-8", (const char *)PAGE_GZ, PAGE_GZ_SIZE);
  });
  server.on("/api/state", HTTP_GET, sendState);
  server.on("/api/catalog", HTTP_GET, [] { answer(200, box->catalog.json(), "application/json"); });
  server.on("/compartments.csv", HTTP_GET, [] {
    server.sendHeader("Content-Disposition", "attachment; filename=compartments.csv");
    answer(200, box->catalog.csv(), "text/csv; charset=utf-8");
  });
  server.on("/api/csv", HTTP_POST, loadCsv);
  server.on("/api/cell", HTTP_POST, changeCell);
  server.on("/api/find", HTTP_POST, find);
  server.on("/api/learn", HTTP_POST, learn);
  server.on("/api/name", HTTP_POST, setName);
  server.on("/api/wifi", HTTP_POST, setWifi);
  otaBegin(server, b, setupKey);
  server.onNotFound([] { answer(404, "Not found."); });
  server.begin();
}

void netLoop() {
  server.handleClient();
  otaLoop();
  if (restartAt && (int32_t)(millis() - restartAt) >= 0) ESP.restart();
  if (WiFi.status() == WL_CONNECTED) {
    lostSince = 0;
    if (!mdnsOn && MDNS.begin(boxName.c_str())) { MDNS.addService("http", "tcp", 80); mdnsOn = true; }
    if (setupOn && WiFi.softAPgetStationNum() == 0) { WiFi.softAPdisconnect(true); WiFi.mode(WIFI_STA); setupOn = false; }
  } else {
    if (!lostSince) lostSince = millis();
    if (millis() - lostSince > 30000) startSetup();      // goes on trying your Wi-Fi at the same time
  }
}

void netStatus(std::string &a, std::string &b) {
  a = b = "";
  if (WiFi.status() == WL_CONNECTED) {
    a = std::string(boxName.c_str()) + ".local";
    b = WiFi.localIP().toString().c_str();
  } else if (setupOn && WiFi.softAPgetStationNum()) {
    a = "Open in the browser:";
    b = WiFi.softAPIP().toString().c_str();
  } else if (setupOn) {
    a = std::string("Wi-Fi: ") + boxName.c_str();
    b = std::string("Password: ") + setupKey.c_str();
  } else {
    a = "Connecting to Wi-Fi";
  }
}
