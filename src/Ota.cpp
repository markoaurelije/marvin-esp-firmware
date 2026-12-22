#include "Ota.h"
#include <StreamString.h>
#include <Updater.h>
#include "App.h"
#include "Settings.h"

namespace {

const char USER[] = "ota";
const char REALM[] = "MarVin2 update";  // part of the stored hash: don't change

ESP8266WebServer* web = nullptr;
bool writing = false;   // an authorised upload is being written to flash
bool received = false;  // the current request carried an authorised upload
String error;           // why it failed ("" = fine so far)
uint32_t restartAt = 0;  // 0 = not scheduled

bool authorised() { return ota::enabled() && web->authenticateDigest(USER, settings.otaHash); }

void refuse() {
  if (!ota::enabled())
    return web->send(403, "text/plain", "updates are off: set a password over USB (ota password <pw>)\n");
  web->requestAuthentication(DIGEST_AUTH, REALM, "wrong or missing password\n");
}

void fail() {
  StreamString s;
  Update.printError(s);
  s.trim();
  error = s;
  writing = false;
  Serial.printf("\n[ota] failed: %s\n", error.c_str());
  app::updateFailed();
}

// Called repeatedly while the request body arrives, before onPost().
void onUpload() {
  HTTPUpload& up = web->upload();
  switch (up.status) {
    case UPLOAD_FILE_START: {
      if (received || !authorised()) return;  // one file per request
      received = true;
      error = "";
      Serial.printf("\n[ota] receiving %s\n", up.filename.c_str());
      app::updateProgress(0);
      uint32_t space = (ESP.getFreeSketchSpace() - 0x1000) & 0xFFFFF000;
      if (!Update.begin(space, U_FLASH)) return fail();
      writing = true;
      String md5 = web->arg("md5");
      if (md5.length() && !Update.setMD5(md5.c_str())) {
        Update.end();
        writing = false;
        error = "md5 must be 32 hex digits";
        app::updateFailed();
      }
      break;
    }
    case UPLOAD_FILE_WRITE:
      if (!writing) return;
      if (Update.write(up.buf, up.currentSize) != up.currentSize) return fail();
      if (up.contentLength) app::updateProgress(up.totalSize * 100 / up.contentLength);
      break;
    case UPLOAD_FILE_END:
      if (!writing) return;
      writing = false;
      if (!Update.end(true)) return fail();  // true: the real size is known only now
      app::updateProgress(100);
      Serial.printf("[ota] %u bytes ok\n", up.totalSize);
      break;
    case UPLOAD_FILE_ABORTED:  // connection lost: onPost() won't be called
      if (writing) {
        Update.end();
        app::updateFailed();
        Serial.println(F("\n[ota] aborted"));
      }
      writing = received = false;
      break;
  }
}

void onPost() {
  bool got = received;
  received = false;
  // Clients doing digest auth first send an empty request: it ends up here too.
  if (!got && !authorised()) return refuse();
  if (!got) return web->send(400, "text/plain", "no firmware file in the request\n");
  if (error.length()) return web->send(500, "text/plain", "update failed: " + error + "\n");
  web->send(200, "text/plain", "ok, rebooting\n");
  restartAt = millis() + 500;  // let the reply go out first
  if (!restartAt) restartAt = 1;
}

const char FORM[] PROGMEM = R"HTML(<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MarVin2 update</title></head>
<body style="font:16px system-ui,sans-serif;max-width:28rem;margin:0 auto;padding:1rem">
<h1>Firmware update</h1>
<form method="post" enctype="multipart/form-data">
<p><input type="file" name="firmware" accept=".bin" required></p>
<button>Upload and reboot</button></form></body></html>)HTML";

}  // namespace

namespace ota {

bool enabled() { return settings.otaHash[0] != 0; }

bool setPassword(const char* password) {
  if (strlen(password) < MIN_PASSWORD) return false;
  String h = ESP8266WebServer::credentialHash(USER, REALM, password);
  strlcpy(settings.otaHash, h.c_str(), sizeof(settings.otaHash));
  settings.save();
  return true;
}

void disable() {
  settings.otaHash[0] = 0;
  settings.save();
}

void attach(ESP8266WebServer& server) {
  web = &server;
  server.on("/update", HTTP_GET, [] {
    if (!authorised()) return refuse();
    web->send_P(200, "text/html; charset=utf-8", FORM);
  });
  server.on("/update", HTTP_POST, onPost, onUpload);
}

void loop() {
  if (restartAt && static_cast<int32_t>(millis() - restartAt) >= 0) {
    Serial.println(F("[ota] rebooting into the new firmware"));
    Serial.flush();
    ESP.restart();
  }
}

}  // namespace ota
