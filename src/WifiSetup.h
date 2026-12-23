#pragma once
#include <Arduino.h>

// Wi-Fi station management with an access-point fallback for setup.
//
// - Boot: connect to the stored network. If none is stored, or no connection
//   is made within AP_FALLBACK_MS, open the setup network (AP + captive DNS).
// - While the setup network is up, the stored network is retried only when
//   no client is connected to the AP (scanning disturbs the AP's clients).
// - Once the station connects, the AP stays up for AP_LINGER_MS (so the setup
//   page can show the result) and is then turned off.
namespace wifisetup {

void begin();
void loop();

// Store credentials and connect (also works while the AP is up).
void connect(const char* ssid, const char* pass);
// Erase stored credentials and open the setup network.
void forget();

void startAp();
void stopAp();
bool apActive();
String apSsid();
String apIp();

bool hasCredentials();
String storedSsid();  // "" if none; also valid while not connected

}  // namespace wifisetup
