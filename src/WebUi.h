#pragma once

// Small HTTP control page on port 80, also reachable as http://<HOSTNAME>.local/
//   GET  /             control page
//   GET  /api/status   JSON state
//   POST /api/msg      text=<utf-8>&loop=0|1
//   POST /api/stop
//   POST /api/bright   value=0..15
//   POST /api/tz       tz=<POSIX TZ>
//   GET  /api/scan     Wi-Fi networks (?refresh=1 rescans)
//   POST /api/wifi     ssid=...&pass=...  store and connect
//   /update            firmware update, see Ota.h
// In setup (AP) mode, unknown URLs redirect to the page (captive portal).
// No authentication except for /update: anyone on the local network can use it.
namespace webui {

void begin();
void loop();

}  // namespace webui
