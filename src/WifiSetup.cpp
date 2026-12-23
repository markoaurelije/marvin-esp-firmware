#include "WifiSetup.h"
#include <DNSServer.h>
#ifdef ESP32
#include <esp_wifi.h>
#endif
#include "Platform.h"
#include "config.h"

namespace {

const IPAddress AP_IP(192, 168, 4, 1);
constexpr uint32_t USER_ATTEMPT_MS = 30000;  // protect a user's connect attempt this long
// The SDK does not always retry by itself after a failed attempt (seen as
// "connect failed" right after a reboot), so retry explicitly.
constexpr uint32_t STA_RETRY_MS = 15000;

DNSServer dns;
bool ap = false;
bool staTrying = false;      // station is (re)trying to connect
bool userAttempt = false;    // attempt started by the user: don't interrupt it
bool fallbackArmed = false;  // open the AP if this attempt times out
uint32_t attemptStart = 0;
uint32_t lastBegin = 0;
uint32_t apOffAt = 0;        // 0 = not scheduled
uint32_t lastPoll = 0;

void staStart() {
  WiFi.begin();  // stored credentials
  staTrying = true;
  lastBegin = millis();
}

void staStop() {
  // Stops retries; stored credentials are kept.
#ifdef ESP32
  WiFi.disconnect(false, false);
#else
  wifi_station_disconnect();
#endif
  staTrying = false;
}

void eraseCredentials() {
#ifdef ESP32
  // The config can't be changed until the disconnect has gone through.
  for (int i = 0; i < 10 && wifisetup::hasCredentials(); i++) {
    delay(50);
    WiFi.disconnect(false, true);
  }
#else
  // Write an empty station config to flash (disconnect() alone may only clear RAM).
  station_config conf = {};
  wifi_station_set_config(&conf);
#endif
}

}  // namespace

namespace wifisetup {

String storedSsid() {
#ifdef ESP32
  // WiFi.SSID() only knows the network we are connected to right now.
  wifi_config_t conf;
  if (esp_wifi_get_config(WIFI_IF_STA, &conf) != ESP_OK) return "";
  char ssid[sizeof(conf.sta.ssid) + 1] = {};
  memcpy(ssid, conf.sta.ssid, sizeof(conf.sta.ssid));
  return ssid;
#else
  return WiFi.SSID();
#endif
}

bool hasCredentials() { return !storedSsid().isEmpty(); }
bool apActive() { return ap; }
String apIp() { return AP_IP.toString(); }

String apSsid() {
  uint8_t mac[6];
  WiFi.macAddress(mac);
  char buf[32];
  snprintf(buf, sizeof(buf), "%s-%02X%02X", AP_SSID_PREFIX, mac[4], mac[5]);
  return buf;
}

void begin() {
  WiFi.persistent(true);
#ifdef ESP32
  WiFi.setHostname(HOSTNAME);  // must come before mode()
#else
  WiFi.hostname(HOSTNAME);
#endif
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);

  if (!hasCredentials()) {
    Serial.println(F("no Wi-Fi stored: opening setup network (or use: wifi set <ssid> <password>)"));
    startAp();
    return;
  }
  Serial.printf("connecting to \"%s\"...\n", storedSsid().c_str());
  staStart();
  attemptStart = millis();
  fallbackArmed = true;
}

void connect(const char* ssid, const char* pass) {
  Serial.printf("connecting to \"%s\"...\n", ssid);
  WiFi.persistent(true);
  if (!ap) WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, pass);
  staTrying = true;
  lastBegin = millis();
  userAttempt = true;
  fallbackArmed = true;
  attemptStart = millis();
}

void forget() {
  WiFi.persistent(true);
  staStop();
  eraseCredentials();
  Serial.println(hasCredentials() ? F("could not erase the credentials, try again")
                                  : F("credentials erased"));
  startAp();
}

void startAp() {
  if (ap) return;
  // Don't persist AP mode/config: next boot should start as a plain station.
  WiFi.persistent(false);
  WiFi.mode(WIFI_AP_STA);
  WiFi.softAPConfig(AP_IP, AP_IP, IPAddress(255, 255, 255, 0));
  String ssid = apSsid();
  WiFi.softAP(ssid.c_str(), AP_PASSWORD[0] ? AP_PASSWORD : nullptr);
  WiFi.persistent(true);

  dns.setErrorReplyCode(DNSReplyCode::NoError);
  dns.start(53, "*", AP_IP);  // every name resolves to us: captive portal

  ap = true;
  apOffAt = 0;
  WiFi.scanNetworks(true);  // warm up the network list for the setup page
  Serial.printf("[ap] setup network \"%s\" is up: join it and open http://%s/\n", ssid.c_str(),
                AP_IP.toString().c_str());
}

void stopAp() {
  if (!ap) return;
  dns.stop();
  WiFi.persistent(false);
  WiFi.softAPdisconnect(true);
  WiFi.mode(WIFI_STA);
  WiFi.persistent(true);
  ap = false;
  apOffAt = 0;
  userAttempt = false;
  if (WiFi.status() != WL_CONNECTED && hasCredentials()) staStart();
  Serial.println(F("[ap] setup network closed"));
}

void loop() {
  if (ap) dns.processNextRequest();

  uint32_t now = millis();
  if (now - lastPoll < 500) return;
  lastPoll = now;

  bool connected = WiFi.status() == WL_CONNECTED;
  if (connected) fallbackArmed = false;

  if (staTrying && !connected && now - lastBegin >= STA_RETRY_MS) {
    WiFi.begin();  // whatever is stored (the user's new network after connect())
    lastBegin = now;
  }

  if (!ap) {
    if (fallbackArmed && now - attemptStart >= AP_FALLBACK_MS) {
      fallbackArmed = false;
      Serial.printf("\n[ap] no connection after %lu s\n", (unsigned long)(AP_FALLBACK_MS / 1000));
      startAp();
    }
    return;
  }

  // ---- setup network is up ----
  if (connected) {
    if (!apOffAt) {
      apOffAt = now + AP_LINGER_MS;
      if (!apOffAt) apOffAt = 1;
      Serial.printf("[ap] connected; setup network closes in %lu s\n",
                    (unsigned long)(AP_LINGER_MS / 1000));
    } else if (static_cast<int32_t>(now - apOffAt) >= 0) {
      stopAp();
    }
    return;
  }
  apOffAt = 0;

  if (userAttempt && now - attemptStart >= USER_ATTEMPT_MS) userAttempt = false;

  int clients = WiFi.softAPgetStationNum();
  if (clients > 0 && staTrying && !userAttempt) {
    staStop();  // keep the AP stable for whoever is configuring
  } else if (clients == 0 && !staTrying && hasCredentials()) {
    staStart();  // nobody is configuring: keep trying the stored network
  }
}

}  // namespace wifisetup
