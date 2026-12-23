#include "Ota.h"
#include <StreamString.h>
#ifdef ESP32
#include <Update.h>
#else
#include <Updater.h>
#endif
#include "App.h"
#include "DigestAuth.h"
#include "Settings.h"

namespace {

const char USER[] = "ota";
const char REALM[] = "MarVin2 update";  // part of the stored hash: don't change

HttpServer* web = nullptr;
bool writing = false;   // an authorised upload is being written to flash
bool received = false;  // the current request carried an authorised upload
String error;           // why it failed ("" = fine so far)
uint32_t restartAt = 0;  // 0 = not scheduled

#ifdef ESP32
String nonce;  // from the last login challenge, "" = none yet

bool checkLogin() {
  return digest::verify(web->header("Authorization"), web->method() == HTTP_POST ? "POST" : "GET",
                        "/update", USER, REALM, settings.otaHash, nonce);
}

void requestLogin(const char* message) {
  char buf[33];
  snprintf(buf, sizeof(buf), "%08lx%08lx%08lx%08lx", (unsigned long)esp_random(),
           (unsigned long)esp_random(), (unsigned long)esp_random(), (unsigned long)esp_random());
  nonce = buf;
  web->sendHeader("WWW-Authenticate",
                  String("Digest realm=\"") + REALM + "\", qop=\"auth\", nonce=\"" + nonce + "\"");
  web->send(401, "text/plain", message);
}

String hashPassword(const char* password) { return digest::credentialHash(USER, REALM, password); }
size_t uploadSpace() { return UPDATE_SIZE_UNKNOWN; }  // the whole spare app partition
size_t requestLength(const HTTPUpload&) { return web->clientContentLength(); }
#else
bool checkLogin() { return web->authenticateDigest(USER, settings.otaHash); }
void requestLogin(const char* message) { web->requestAuthentication(DIGEST_AUTH, REALM, message); }
String hashPassword(const char* password) {
  return ESP8266WebServer::credentialHash(USER, REALM, password);
}
size_t uploadSpace() { return (ESP.getFreeSketchSpace() - 0x1000) & 0xFFFFF000; }
size_t requestLength(const HTTPUpload& up) { return up.contentLength; }
#endif

bool authorised() { return ota::enabled() && checkLogin(); }

void refuse() {
  if (!ota::enabled())
    return web->send(403, "text/plain", "updates are off: set a password over USB (ota password <pw>)\n");
  requestLogin("wrong or missing password\n");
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
      if (!Update.begin(uploadSpace(), U_FLASH)) return fail();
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
      if (size_t length = requestLength(up)) app::updateProgress(up.totalSize * 100 / length);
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

#ifdef ESP32
// server.on() with an upload callback also calls that callback for bodies that aren't
// multipart (such as the empty first request of a digest login), where upload() is a
// null reference. This handler only accepts multipart uploads.
class UpdateHandler : public RequestHandler {
 public:
  bool canHandle(HTTPMethod method, String uri) override {
    return method == HTTP_POST && uri == "/update";
  }
  bool canUpload(String uri) override { return uri == "/update"; }
  bool handle(WebServer&, HTTPMethod method, String uri) override {
    if (!canHandle(method, uri)) return false;
    onPost();
    return true;
  }
  void upload(WebServer&, String, HTTPUpload&) override { onUpload(); }
};
#endif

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
  String h = hashPassword(password);
  strlcpy(settings.otaHash, h.c_str(), sizeof(settings.otaHash));
  settings.save();
  return true;
}

void disable() {
  settings.otaHash[0] = 0;
  settings.save();
}

void attach(HttpServer& server) {
  web = &server;
  server.on("/update", HTTP_GET, [] {
    if (!authorised()) return refuse();
    web->send_P(200, "text/html; charset=utf-8", FORM);
  });
#ifdef ESP32
  server.addHandler(new UpdateHandler);  // owned by the server from here on
#else
  server.on("/update", HTTP_POST, onPost, onUpload);
#endif
}

void loop() {
  if (restartAt && static_cast<int32_t>(millis() - restartAt) >= 0) {
    Serial.println(F("[ota] rebooting into the new firmware"));
    Serial.flush();
    ESP.restart();
  }
}

}  // namespace ota
