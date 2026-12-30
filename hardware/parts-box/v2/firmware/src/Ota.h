#pragma once
#include <WebServer.h>
#include "Box.h"

// New firmware over Wi-Fi: GET /update is a page with a form, POST /update takes firmware.bin. User "ota".
// The password is the one of the box's own Wi-Fi. The screen shows it when somebody opens the page, so only
// someone who sees the box can change its firmware.
void otaBegin(WebServer &server, Box &box, const String &password);
void otaLoop();
