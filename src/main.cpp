// MarVin2 LED tile clock (ESP8266 or ESP32 + 3x MAX7221).
// - Wi-Fi is configured over the USB serial console (115200 baud, type "help").
// - Time comes from NTP; the display shows HH:MM with a blinking colon.
// - If the tile's PCF8563 RTC answers at boot, its time is shown until NTP syncs,
//   and each NTP sync is written back to it.
// - A web page (http://marvin2.local/) offers messages, brightness and time zone.
#include <Arduino.h>
#ifdef ESP32
#include <esp_sntp.h>
#else
#include <coredecls.h>  // settimeofday_cb
#endif
#include <sys/time.h>
#include <time.h>
#include "config.h"
#include "App.h"
#include "BleSensor.h"
#include "Console.h"
#include "Max7221Chain.h"
#include "Ota.h"
#include "Platform.h"
#include "Rtc.h"
#include "Settings.h"
#include "TextRenderer.h"
#include "WebUi.h"
#include "WifiSetup.h"

static void onCommand(int argc, char* argv[]);

Max7221Chain display;
TextRenderer text(display);
Settings settings;
Console console(onCommand);

// ---- Network / time state ----
enum class Net { NoCreds, Connecting, Online };
static Net net = Net::NoCreds;
static bool timeValid = false;
enum class TimeSource { None, Rtc, Ntp };
static TimeSource timeSource = TimeSource::None;
static volatile bool ntpSynced = false;  // set by the SNTP callback, handled in loop()

// ---- What the display shows ----
// Auto: driven by the state above. Debug: frozen by a debug command.
// PinToggle: SPI released, one tile signal toggled slowly for measuring.
enum class View { Auto, Debug, PinToggle };
static View view = View::Auto;
enum class Face { None, Message, ApSetup, NoCreds, Connecting, WaitTime, Clock, Temperature };
static Face face = Face::None;
static bool messageLoop = false;  // repeat the current message until "msg stop"
static String messageText;        // what is scrolling now (for the status API)

static int togglePin = -1;
static uint32_t lastToggle = 0, lastReinit = 0, lastNetPoll = 0;

// ------------------------------------------------------------------ helpers

static const char* wifiStatusName(wl_status_t s) {
  switch (s) {
    case WL_IDLE_STATUS: return "idle";
    case WL_NO_SSID_AVAIL: return "network not found";
    case WL_CONNECTED: return "connected";
    case WL_CONNECT_FAILED: return "connect failed";
#ifdef ESP32
    case WL_CONNECTION_LOST: return "connection lost";
#else
    case WL_WRONG_PASSWORD: return "wrong password";
#endif
    case WL_DISCONNECTED: return "disconnected";
    default: return "?";
  }
}

static void printTime() {
  if (!timeValid) {
    Serial.println(F("time: not synced yet"));
    return;
  }
  time_t now = time(nullptr);
  char buf[40];
  strftime(buf, sizeof(buf), "%Y-%m-%d %H:%M:%S %Z", localtime(&now));
  Serial.printf("time: %s (from %s)\n", buf, timeSource == TimeSource::Ntp ? "NTP" : "RTC");
}

static const char* timeSourceName() {
  return timeSource == TimeSource::Ntp ? "ntp" : timeSource == TimeSource::Rtc ? "rtc" : "none";
}

// Probe the RTC and, if it holds a valid time, use it until NTP syncs.
// If the chip doesn't answer (not wired, J_RTC on DOUT, no pull-ups), nothing changes.
static void loadTimeFromRtc() {
  time_t utc = 0;
  rtc::Status st = rtc::begin(utc);
  Serial.printf("[rtc] PCF8563 on SDA=GPIO%u SCL=GPIO%u: %s\n", PIN_RTC_SDA, PIN_RTC_SCL,
                rtc::statusName(st));
  if (st != rtc::Status::Ok) return;
  timeval tv = {utc, 0};
  settimeofday(&tv, nullptr);
  timeValid = true;
  timeSource = TimeSource::Rtc;
  Serial.print(F("[rtc] clock set, "));
  printTime();
}

static void printRtc() {
  time_t utc = 0;
  rtc::Status st = rtc::read(utc);
  Serial.printf("rtc: %s\n", rtc::statusName(st));
  if (st != rtc::Status::Ok) return;
  char buf[40];
  strftime(buf, sizeof(buf), "%Y-%m-%d %H:%M:%S %Z", localtime(&utc));
  long diff = (long)(utc - time(nullptr));
  Serial.printf("rtc time: %s", buf);
  if (timeValid) Serial.printf("  (%+ld s vs system clock)", diff);
  Serial.println();
}

// 0.01 degC -> "23.4", rounded to one decimal.
static void formatTemp(int centiC, char* buf, size_t size) {
  int tenths = (abs(centiC) + 5) / 10;
  snprintf(buf, size, "%s%d.%d", centiC < 0 && tenths ? "-" : "", tenths / 10, tenths % 10);
}

static void printTemp() {
  String address = blesensor::address();
  Serial.printf("sensor: %s\n", address.isEmpty() ? "none found yet" : address.c_str());
  blesensor::Reading r;
  if (!blesensor::latest(r)) {
    Serial.println(F("temp: no recent reading"));
    return;
  }
  char temp[12];
  formatTemp(r.centiC, temp, sizeof(temp));
  Serial.printf("temp: %s C, humidity %u %%, battery %u mV, read %lu s ago\n", temp, r.humidity,
                r.batteryMv, (unsigned long)r.ageS);
}

static void applyTimezone() {
#ifdef ESP32
  configTzTime(settings.tz, NTP_SERVER_1, NTP_SERVER_2);
#else
  configTime(settings.tz, NTP_SERVER_1, NTP_SERVER_2);
#endif
}

// The callbacks run in the network stack's context (another task on the ESP32),
// so they only set a flag.
static void watchNtp() {
#ifdef ESP32
  sntp_set_time_sync_notification_cb([](timeval*) { ntpSynced = true; });
#else
  settimeofday_cb([](bool fromSntp) {
    if (fromSntp) ntpSynced = true;
  });
#endif
}

static void onNtpSync() {
  bool first = timeSource != TimeSource::Ntp;
  timeValid = true;
  timeSource = TimeSource::Ntp;
  Serial.print(first ? F("\n[ntp] synced, ") : F("\n[ntp] resynced, "));
  printTime();
  // Re-probe on each sync, so an RTC connected later is picked up too.
  if (rtc::write(time(nullptr))) Serial.println(F("[rtc] updated from NTP"));
}

// Scroll a message (once, or until stopped), then return to the automatic face.
static void scrollMessage(const char* msg, bool loop) {
  if (view != View::Auto) return;
  text.startScroll(msg, SCROLL_STEP_MS);
  face = Face::Message;
  messageLoop = loop;
  messageText = msg;
}

static void endMessage() {
  if (face != Face::Message) return;
  text.stop();
  face = Face::None;
  messageLoop = false;
  messageText = "";
}

// ------------------------------------------------------------------ display

static void renderAuto(uint32_t now) {
  if (face == Face::Message) {
    if (text.tick() && !messageLoop) endMessage();
    return;
  }

  // With the RTC the clock can be valid while offline: keep showing it, unless no
  // Wi-Fi is stored at all (then the setup instructions matter more).
  bool showSetup = wifisetup::apActive() && net != Net::Online &&
                   !(timeValid && net != Net::NoCreds);
  Face want = showSetup                ? Face::ApSetup
              : timeValid              ? Face::Clock
              : net == Net::NoCreds    ? Face::NoCreds
              : net == Net::Connecting ? Face::Connecting
                                       : Face::WaitTime;
  blesensor::Reading room;
  if (want == Face::Clock && time(nullptr) % TEMP_PERIOD_S >= TEMP_PERIOD_S - TEMP_SHOW_S &&
      blesensor::latest(room))
    want = Face::Temperature;
  bool entered = want != face;
  face = want;

  switch (want) {
    case Face::ApSetup:
      if (entered) {
        String m = "WiFi setup: join " + wifisetup::apSsid() + ", open " + wifisetup::apIp();
        text.startScroll(m.c_str(), SCROLL_STEP_MS);
      }
      text.tick();
      break;

    case Face::NoCreds:
      if (entered) text.startScroll("WiFi? Connect USB, type help", SCROLL_STEP_MS);
      text.tick();
      break;

    case Face::Connecting: {
      static uint32_t last = 0;
      static int dots = 0;
      if (entered || now - last >= 400) {
        last = now;
        dots = entered ? 1 : dots % 3 + 1;
        char buf[4] = "...";
        buf[dots] = 0;
        text.drawText(buf, (NUM_COLS - TextRenderer::textWidth("...")) / 2);
        display.flush();
      }
      break;
    }

    case Face::WaitTime:
      if (entered) {
        text.drawClock(-1, 0, true);
        display.flush();
      }
      break;

    case Face::Clock: {
      static int lastKey = -1;
      timeval tv;
      gettimeofday(&tv, nullptr);
      tm* t = localtime(&tv.tv_sec);
      bool colon = tv.tv_usec < 500000;  // on for the first half of each second
      int key = (t->tm_hour * 60 + t->tm_min) * 2 + colon;
      if (entered || key != lastKey) {
        lastKey = key;
        text.drawClock(t->tm_hour, t->tm_min, colon);
        display.flush();
      }
      break;
    }

    case Face::Temperature:
      if (entered) {
        char buf[12];
        formatTemp(room.centiC, buf, sizeof(buf) - 1);
        strcat(buf, "\xB0");  // degree sign
        text.drawCentered(buf);
        display.flush();
      }
      break;

    default:
      break;
  }
}

// ------------------------------------------------------------------ network

static void pollNet() {
  static wl_status_t lastStatus = WL_NO_SHIELD;
  wl_status_t st = WiFi.status();
  if (st != lastStatus) {
    lastStatus = st;
    Serial.printf("\n[wifi] %s\n", wifiStatusName(st));
  }

  Net n = !wifisetup::hasCredentials() ? Net::NoCreds
          : st == WL_CONNECTED         ? Net::Online
                                       : Net::Connecting;
  if (n == net) return;
  net = n;
  if (n == Net::Online) {
    String ip = WiFi.localIP().toString();
    Serial.printf("[wifi] connected to \"%s\", IP %s\n", WiFi.SSID().c_str(), ip.c_str());
    Serial.printf("[web] http://%s/  or  http://%s.local/\n", ip.c_str(), HOSTNAME);
    if (face != Face::Message) scrollMessage(("IP " + ip).c_str(), false);  // don't cut off a user message
  }
}

// ------------------------------------------------------------------ debug

static void orientationTest() {
  display.fill();
  display.flush();
  delay(1000);
  for (int c = 0; c < NUM_COLS; c++) {
    display.clear();
    display.setColumn(c, 0xFF);
    display.flush();
    delay(60);
  }
  for (int r = 0; r < 8; r++) {
    display.clear();
    for (int c = 0; c < NUM_COLS; c++) display.setPixel(c, r, true);
    display.flush();
    delay(150);
  }
}

static void stopPinToggle() {
  if (view != View::PinToggle) return;
  display.reclaimPins();
  display.reinit();
  togglePin = -1;
}

static void resumeAuto() {
  stopPinToggle();
  display.setDisplayTest(false);
  text.stop();
  view = View::Auto;
  face = Face::None;
  messageLoop = false;
  messageText = "";
}

// ------------------------------------------------------------------ shared actions

String app::jsonEscape(const String& in) {
  String out;
  out.reserve(in.length() + 8);
  for (char c : in) {
    if (c == '"' || c == '\\') out += '\\', out += c;
    else if (static_cast<uint8_t>(c) < 0x20) out += ' ';
    else out += c;
  }
  return out;
}

namespace app {

void showMessage(const char* msg, bool loop) {
  if (view != View::Auto) resumeAuto();
  scrollMessage(msg, loop);
}

void stopMessage() { endMessage(); }

void setBrightness(int level) {
  settings.intensity = constrain(level, 0, 15);
  settings.save();
  display.setIntensity(settings.intensity);
}

void setTimezone(const char* tz) {
  strncpy(settings.tz, tz, sizeof(settings.tz) - 1);
  settings.tz[sizeof(settings.tz) - 1] = 0;
  settings.save();
  applyTimezone();
  if (face != Face::Message) face = Face::None;  // force clock redraw
}

// The main loop is blocked while firmware arrives, so draw directly.
void updateProgress(int percent) {
  static int lastFilled = -1;
  int filled = constrain(percent, 0, 100) * NUM_COLS / 100;
  blesensor::setPaused(true);  // until updateFailed() or the reboot
  if (percent == 0) resumeAuto();
  else if (filled == lastFilled) return;
  lastFilled = filled;
  display.clear();
  for (int c = 0; c < NUM_COLS; c++) {
    bool solid = c < filled || c == 0 || c == NUM_COLS - 1;
    display.setColumn(c, solid ? 0x3C : 0x24);  // 4 rows high, outlined
  }
  display.flush();
}

void updateFailed() {
  blesensor::setPaused(false);
  showMessage("Update failed", false);
}

String statusJson() {
  char timeBuf[24] = "";
  if (timeValid) {
    time_t now = time(nullptr);
    strftime(timeBuf, sizeof(timeBuf), "%H:%M:%S", localtime(&now));
  }
  String j = "{";
  j += "\"synced\":" + String(timeValid ? "true" : "false");
  j += ",\"timeSource\":\"" + String(timeSourceName()) + "\"";
  j += ",\"rtc\":" + String(rtc::present() ? "true" : "false");
  j += ",\"time\":\"" + String(timeBuf) + "\"";
  j += ",\"ssid\":\"" + jsonEscape(wifisetup::storedSsid()) + "\"";
  j += ",\"ip\":\"" + WiFi.localIP().toString() + "\"";
  j += ",\"rssi\":" + String(WiFi.RSSI());
  j += ",\"brightness\":" + String(settings.intensity);
  j += ",\"tz\":\"" + jsonEscape(settings.tz) + "\"";
  j += ",\"message\":\"" + jsonEscape(messageText) + "\"";
  j += ",\"loop\":" + String(messageLoop ? "true" : "false");
  j += ",\"wifi\":\"" + String(wifiStatusName(WiFi.status())) + "\"";
  j += ",\"ap\":" + String(wifisetup::apActive() ? "true" : "false");
  j += ",\"apSsid\":\"" + jsonEscape(wifisetup::apSsid()) + "\"";
  blesensor::Reading r;
  if (blesensor::latest(r)) {
    char temp[12];
    formatTemp(r.centiC, temp, sizeof(temp));
    j += ",\"room\":{\"temp\":" + String(temp) + ",\"humidity\":" + String(r.humidity) +
         ",\"batteryMv\":" + String(r.batteryMv) + ",\"age\":" + String(r.ageS) + "}";
  } else {
    j += ",\"room\":null";
  }
  j += ",\"ota\":" + String(ota::enabled() ? "true" : "false");
  j += ",\"chip\":\"" + String(CHIP_NAME) + "\"";
  j += ",\"fw\":\"" + ESP.getSketchMD5() + "\"";  // MD5 of the running firmware.bin
  j += ",\"heap\":" + String(ESP.getFreeHeap());
  j += ",\"uptime\":" + String(millis() / 1000);
  j += "}";
  return j;
}

}  // namespace app

// ------------------------------------------------------------------ commands

static void help() {
  Serial.println(F(
      "commands:\n"
      "  wifi scan                 list networks\n"
      "  wifi set <ssid> [pass]    connect and remember (use \"quotes\" for spaces)\n"
      "  wifi status               connection info\n"
      "  wifi forget               erase stored credentials (opens setup network)\n"
      "  wifi ap on|off            open/close the setup network manually\n"
      "  msg <text>                scroll a message once, then back to the clock\n"
      "  msg loop <text>           scroll a message repeatedly\n"
      "  msg stop                  stop the message\n"
      "  time                      show current time\n"
      "  rtc                       show RTC status and time\n"
      "  rtc sync                  write the current time to the RTC\n"
#ifdef ESP32
      "  temp                      show the Xiaomi sensor's last reading\n"
      "  temp now                  read the sensor now\n"
#endif
      "  tz [<POSIX TZ>]           show/set time zone, e.g. CET-1CEST,M3.5.0,M10.5.0/3\n"
      "  bright [<0-15>]           show/set brightness\n"
      "  ota                       show whether updates over Wi-Fi are on\n"
      "  ota password <pw>         allow updates with this password (8+ characters)\n"
      "  ota off                   refuse updates\n"
      "  reboot\n"
      "debug:\n"
      "  test on|off | fill | clear | sweep | pin load|din|clk|off\n"
      "  spi [<Hz>]                show/set the display's SPI clock until reboot\n"
      "  run                       leave debug, back to the clock"));
}

static void wifiStatus() {
  String ssid = wifisetup::storedSsid();
  Serial.printf("ssid:   %s\n", ssid.isEmpty() ? "(none stored)" : ssid.c_str());
  Serial.printf("status: %s\n", wifiStatusName(WiFi.status()));
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("ip:     %s\n", WiFi.localIP().toString().c_str());
    Serial.printf("rssi:   %d dBm\n", WiFi.RSSI());
    Serial.printf("web:    http://%s/  or  http://%s.local/\n",
                  WiFi.localIP().toString().c_str(), HOSTNAME);
  }
  if (wifisetup::apActive())
    Serial.printf("setup:  network \"%s\", http://%s/\n", wifisetup::apSsid().c_str(),
                  wifisetup::apIp().c_str());
  printTime();
}

static void wifiScan() {
  Serial.println(F("scanning..."));
#ifdef ESP32
  // The ESP32 can't scan during a connection attempt. It is retried after the scan.
  if (WiFi.status() != WL_CONNECTED) {
    WiFi.disconnect();
    delay(100);
  }
#endif
  int n = WiFi.scanNetworks();
  if (n < 0) {
    Serial.println(F("scan failed, try again"));
    return;
  }
  if (n == 0) {
    Serial.println(F("no networks found"));
    return;
  }
  for (int i = 0; i < n; i++)
    Serial.printf("  %4d dBm  %-4s  %s\n", WiFi.RSSI(i),
                  WiFi.encryptionType(i) == WIFI_ENC_OPEN ? "open" : "", WiFi.SSID(i).c_str());
  WiFi.scanDelete();
}

static void onCommand(int argc, char* argv[]) {
  String cmd = argv[0];
  cmd.toLowerCase();
  String sub = argc > 1 ? String(argv[1]) : String();
  sub.toLowerCase();

  if (cmd == "help" || cmd == "?") {
    help();
  } else if (cmd == "wifi" && sub == "scan") {
    wifiScan();
  } else if (cmd == "wifi" && sub == "set" && argc >= 3) {
    wifisetup::connect(argv[2], argc >= 4 ? argv[3] : "");
  } else if (cmd == "wifi" && sub == "status") {
    wifiStatus();
  } else if (cmd == "wifi" && sub == "forget") {
    wifisetup::forget();
  } else if (cmd == "wifi" && sub == "ap" && argc >= 3) {
    String onoff = argv[2];
    onoff == "on" ? wifisetup::startAp() : wifisetup::stopAp();
  } else if (cmd == "msg") {
    if (argc < 2) {
      Serial.println(F("usage: msg <text> | msg loop <text> | msg stop"));
    } else if (sub == "stop" && argc == 2) {
      app::stopMessage();
    } else {
      bool loop = sub == "loop" && argc >= 3;
      app::showMessage(console.rest(loop ? 2 : 1), loop);
    }
  } else if (cmd == "time") {
    printTime();
  } else if (cmd == "rtc") {
    if (argc >= 2 && String(argv[1]) == "sync") {
      if (!timeValid) Serial.println(F("no valid time to write yet"));
      else Serial.println(rtc::write(time(nullptr)) ? F("rtc: written") : F("rtc: write failed"));
    }
    printRtc();
  } else if (cmd == "temp") {
    if (sub == "now") {
      blesensor::readNow();
      Serial.println(F("reading the sensor, type temp in a few seconds"));
    }
    printTemp();
  } else if (cmd == "tz") {
    if (argc >= 2) app::setTimezone(argv[1]);
    Serial.printf("tz: %s\n", settings.tz);
    printTime();
  } else if (cmd == "bright") {
    if (argc >= 2) app::setBrightness(atoi(argv[1]));
    Serial.printf("brightness: %u\n", settings.intensity);
  } else if (cmd == "ota") {
    if (sub == "password" && argc >= 3) {
      if (!ota::setPassword(argv[2])) {
        Serial.printf("password must have at least %u characters\n", ota::MIN_PASSWORD);
        return;
      }
      Serial.println(F("ota: password saved"));
    } else if (sub == "off") {
      ota::disable();
    }
    Serial.printf("ota: %s\n", ota::enabled() ? "on" : "off");
    Serial.printf("firmware: %s, %u bytes\n", ESP.getSketchMD5().c_str(), ESP.getSketchSize());
  } else if (cmd == "reboot") {
    Serial.println(F("rebooting"));
    delay(100);
    ESP.restart();
  } else if (cmd == "test" && (sub == "on" || sub == "off")) {
    stopPinToggle();
    display.setDisplayTest(sub == "on");
    view = View::Debug;
  } else if (cmd == "fill" || cmd == "clear") {
    stopPinToggle();
    cmd == "fill" ? display.fill() : display.clear();
    display.flush();
    view = View::Debug;
  } else if (cmd == "sweep") {
    stopPinToggle();
    display.setDisplayTest(false);
    orientationTest();
    resumeAuto();
  } else if (cmd == "spi") {
    if (argc >= 2) display.setClock(constrain(atol(argv[1]), 1000L, 1000000L));
    Serial.printf("spi: %lu Hz\n", (unsigned long)display.clock());
  } else if (cmd == "pin" && argc >= 2) {
    if (sub == "off") {
      stopPinToggle();
      view = View::Debug;
    } else {
      int p = sub == "load" ? PIN_LOAD : sub == "din" ? PIN_DIN : sub == "clk" ? PIN_CLK : -1;
      if (p < 0) {
        Serial.println(F("usage: pin load|din|clk|off"));
        return;
      }
      stopPinToggle();
      display.releasePins();
      digitalWrite(PIN_LOAD, LOW);
      togglePin = p;
      lastToggle = millis();
      digitalWrite(togglePin, HIGH);
      view = View::PinToggle;
      Serial.printf("toggling GPIO%d (%s) every 2 s; 'pin off' to stop\n", p, sub.c_str());
    }
  } else if (cmd == "run" || cmd == "hello") {
    resumeAuto();
  } else {
    Serial.println(F("unknown command, type help"));
  }
}

// ------------------------------------------------------------------ main

void setup() {
  settings.load();
  // Initialise the display first so any boot-time garbage is cleared quickly.
  display.begin(settings.intensity);
  text.drawCentered("Hi!");
  display.flush();

  Serial.begin(115200);
  delay(50);
  Serial.printf("\n\nMarVin2 LED clock  on %s  (LOAD=GPIO%u, DIN=GPIO%u, CLK=GPIO%u, SPI %lu Hz)\n",
                CHIP_NAME, PIN_LOAD, PIN_DIN, PIN_CLK, (unsigned long)SPI_HZ);
  Serial.printf("brightness %u, tz %s\n", settings.intensity, settings.tz);

  watchNtp();
  applyTimezone();
  loadTimeFromRtc();

  wifisetup::begin();
  webui::begin();
  blesensor::begin();
  Serial.println(F("type help for commands"));
  delay(1000);  // leave "Hi!" up for a moment
  console.prompt();
}

void loop() {
  console.poll();
  wifisetup::loop();
  webui::loop();
  uint32_t now = millis();

  if (ntpSynced) {
    ntpSynced = false;
    onNtpSync();
  }

  if (now - lastNetPoll >= 250) {
    lastNetPoll = now;
    pollNet();
  }

  switch (view) {
    case View::Auto:
      renderAuto(now);
      break;
    case View::Debug:
      break;
    case View::PinToggle:
      if (now - lastToggle >= 2000) {
        lastToggle = now;
        bool high = !digitalRead(togglePin);
        digitalWrite(togglePin, high);
        Serial.printf("GPIO%d %s\n", togglePin, high ? "HIGH" : "LOW");
      }
      return;  // don't touch SPI while toggling
  }

  // Re-send control registers so a tile powered after boot recovers.
  if (now - lastReinit >= 1000) {
    lastReinit = now;
    display.reinit();
  }
}
