#include "BleSensor.h"

#ifdef ESP32
#include <NimBLEDevice.h>

namespace {

const char SERVICE[] = "ebe0ccb0-7a0a-4b0c-8a1a-6ff2997da3a6";
const char VALUES[] = "ebe0ccc1-7a0a-4b0c-8a1a-6ff2997da3a6";
constexpr uint16_t XIAOMI_SERVICE_DATA = 0xFE95;
constexpr uint16_t PRODUCT_LYWSD03MMC = 0x055B;

constexpr uint32_t READ_EVERY_MS = 5 * 60 * 1000;
constexpr uint32_t RETRY_MS = 30 * 1000;
constexpr uint32_t STALE_MS = 20 * 60 * 1000;
constexpr uint32_t SCAN_MS = 12 * 1000;
constexpr int MAX_FAILURES = 3;  // then look for a sensor again, and retry less often

// Shared between the BLE task and the main loop, guarded by mux.
portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
blesensor::Reading reading;
uint32_t readAt = 0;
bool haveReading = false;
char addressText[18] = "";

volatile bool paused = false;
// A flag, not a task notification: NimBLE waits for those itself, so sending one
// would cut a running scan or read short.
volatile bool requested = false;

bool isSensor(const NimBLEAdvertisedDevice* d) {
  std::string v = d->getServiceData(NimBLEUUID(XIAOMI_SERVICE_DATA));
  return v.size() >= 4 &&
         (static_cast<uint8_t>(v[2]) | static_cast<uint8_t>(v[3]) << 8) == PRODUCT_LYWSD03MMC;
}

// Finds the sensor with the strongest signal.
bool find(NimBLEAddress& out) {
  NimBLEScan* scan = NimBLEDevice::getScan();
  scan->setActiveScan(false);
  // Listen all the time: the sensor broadcasts only about every 2 s, and with a 50 %
  // window whole scans missed it. Scans are rare, so Wi-Fi hardly notices.
  scan->setInterval(100);
  scan->setWindow(99);
  NimBLEScanResults results = scan->getResults(SCAN_MS, false);
  int best = -1000;
  for (int i = 0; i < results.getCount(); i++) {
    const NimBLEAdvertisedDevice* d = results.getDevice(i);
    if (!isSensor(d) || d->getRSSI() <= best) continue;
    best = d->getRSSI();
    out = d->getAddress();
  }
  scan->clearResults();
  if (best == -1000) return false;
  portENTER_CRITICAL(&mux);
  strlcpy(addressText, out.toString().c_str(), sizeof(addressText));
  portEXIT_CRITICAL(&mux);
  return true;
}

bool readFrom(const NimBLEAddress& address) {
  NimBLEClient* client = NimBLEDevice::createClient();
  if (!client) return false;
  client->setConnectTimeout(20000);
  std::string v;
  if (client->connect(address)) {
    NimBLERemoteService* service = client->getService(SERVICE);
    NimBLERemoteCharacteristic* values = service ? service->getCharacteristic(VALUES) : nullptr;
    if (values) v = values->readValue();
  }
  NimBLEDevice::deleteClient(client);  // also disconnects

  // int16 temperature (0.01 degC), uint8 humidity (%), uint16 battery (mV)
  if (v.size() < 5) return false;
  const uint8_t* b = reinterpret_cast<const uint8_t*>(v.data());
  blesensor::Reading r = {};
  r.centiC = static_cast<int16_t>(b[0] | b[1] << 8);
  r.humidity = b[2];
  r.batteryMv = b[3] | b[4] << 8;
  if (r.centiC < -4000 || r.centiC > 8500 || r.humidity > 100) return false;

  portENTER_CRITICAL(&mux);
  reading = r;
  readAt = millis();
  haveReading = true;
  portEXIT_CRITICAL(&mux);
  return true;
}

void run(void*) {
  NimBLEAddress address;
  bool known = false;
  int failures = 0;  // in a row
  for (;;) {
    bool ok = false;
    requested = false;
    if (!paused) {
      if (!known) known = find(address);
      ok = known && !paused && readFrom(address);
      failures = ok ? 0 : failures + 1;
      if (failures >= MAX_FAILURES) known = false;
    }
    const uint32_t wait = ok || failures >= MAX_FAILURES ? READ_EVERY_MS : RETRY_MS;
    const uint32_t start = millis();
    while (!requested && millis() - start < wait) delay(250);
  }
}

}  // namespace

namespace blesensor {

void begin() {
  NimBLEDevice::init("");
  xTaskCreatePinnedToCore(run, "blesensor", 6144, nullptr, 1, nullptr, 0);
}

bool latest(Reading& out) {
  portENTER_CRITICAL(&mux);
  bool ok = haveReading;
  uint32_t age = millis() - readAt;
  if (ok && age > STALE_MS) ok = haveReading = false;
  if (ok) out = reading;
  portEXIT_CRITICAL(&mux);
  if (ok) out.ageS = age / 1000;
  return ok;
}

String address() {
  char buf[sizeof(addressText)];
  portENTER_CRITICAL(&mux);
  memcpy(buf, addressText, sizeof(buf));
  portEXIT_CRITICAL(&mux);
  return buf;
}

void readNow() { requested = true; }

void setPaused(bool p) { paused = p; }

}  // namespace blesensor

#else

namespace blesensor {
void begin() {}
bool latest(Reading&) { return false; }
String address() { return ""; }
void readNow() {}
void setPaused(bool) {}
}  // namespace blesensor

#endif
