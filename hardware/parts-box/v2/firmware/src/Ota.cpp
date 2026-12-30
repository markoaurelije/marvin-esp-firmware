#include "Ota.h"
#include <Arduino.h>
#include <Update.h>
#include <esp_ota_ops.h>

static const char USER[] = "ota", REALM[] = "Parts box update";
static const uint32_t SHOW_MS = 120000, PROVEN_MS = 30000;
static WebServer *web;
static Box *box;
static String password, error;
static bool received = false, writing = false;      // an allowed file came with this request; it is being stored
static uint32_t shownAt = 0, restartAt = 0;

// A new firmware has to run for 30 seconds. If it crashes before that, the ESP32 goes back to the old one.
extern "C" bool verifyRollbackLater() { return true; }

static void show(const char *big, const char *small) {
  box->message = big;
  box->message2 = small;
  shownAt = 0;
  box->redraw();
}

static bool allowed() { return web->authenticate(USER, password.c_str()); }

static void askPassword() {
  if (web->hasHeader("Authorization")) delay(500);   // slows down guessing
  show(password.c_str(), "Update, user: ota");
  shownAt = millis() | 1;
  web->requestAuthentication(DIGEST_AUTH, REALM, "The password is on the screen of the box, the user is ota.\n");
}

static void failed(const String &why) {
  error = why;
  writing = false;
  Update.abort();
  Serial.printf("Update: failed, %s\n", error.c_str());
  show("", "");
}

class UpdateHandler : public RequestHandler {
 public:
  bool canHandle(WebServer &, HTTPMethod m, const String &uri) override { return m == HTTP_POST && uri == "/update"; }
  bool canUpload(WebServer &, const String &uri) override { return uri == "/update"; }

  void upload(WebServer &, const String &, HTTPUpload &up) override {
    if (up.status == UPLOAD_FILE_START) {
      if (received || !web->hasHeader("X-Parts-Box") || !allowed()) return;   // handle() gives the answer
      received = true;
      error = "";
      Serial.println("Update: receiving");
      show("Updating", "Don't pull out the cable");
      writing = Update.begin(UPDATE_SIZE_UNKNOWN);
      if (!writing) failed(Update.errorString());
    } else if (!writing) {
      return;
    } else if (up.status == UPLOAD_FILE_WRITE) {
      if (Update.write(up.buf, up.currentSize) != up.currentSize) failed(Update.errorString());
    } else if (up.status == UPLOAD_FILE_END) {
      if (!Update.end(true)) return failed(Update.errorString());
      writing = false;
      Serial.printf("Update: %u bytes stored\n", (unsigned)up.totalSize);
    } else {
      failed("the connection was lost");
      received = false;                              // handle() is not called then
    }
  }

  bool handle(WebServer &, HTTPMethod m, const String &uri) override {
    if (!canHandle(*web, m, uri)) return false;
    bool got = received;
    received = false;
    if (!got && !allowed()) askPassword();
    else if (!got) web->send(400, "text/plain", "No file, or the header X-Parts-Box is missing.\n");
    else if (!error.isEmpty()) web->send(500, "text/plain", "The update failed: " + error + ". The box keeps its old firmware.\n");
    else {
      web->send(200, "text/plain", "Stored. The box starts again.\n");
      show("Starting again", "");
      restartAt = (millis() + 800) | 1;
    }
    return true;
  }
};

static const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Parts box update</title><body style="font:16px system-ui,sans-serif;max-width:30rem;margin:0 auto;padding:1rem">
<h1>New firmware</h1><form><p><input type="file" name="firmware" accept=".bin" required></p><button>Update</button></form><p id="s" role="status"></p>
<p><a href="/">Back to the parts</a></p>
<script>document.forms[0].onsubmit=e=>{e.preventDefault();const s=document.getElementById('s'),x=new XMLHttpRequest(),b=e.target.querySelector('button');
b.disabled=true;x.open('POST','/update');x.setRequestHeader('X-Parts-Box','1');
x.upload.onprogress=p=>s.textContent=Math.round(p.loaded/p.total*100)+' %';
x.onload=()=>{s.textContent=x.responseText;b.disabled=false};x.onerror=()=>{s.textContent='The connection was lost. Try again.';b.disabled=false};
x.send(new FormData(e.target))}</script></body></html>)HTML";

void otaBegin(WebServer &server, Box &b, const String &key) {
  web = &server; box = &b; password = key;
  server.on("/update", HTTP_GET, [] {
    if (!allowed()) return askPassword();
    show("", "");
    web->sendHeader("Cache-Control", "no-store");
    web->send_P(200, "text/html; charset=utf-8", PAGE);
  });
  server.addHandler(new UpdateHandler);
}

void otaLoop() {
  static bool proven = false;
  if (!proven && millis() > PROVEN_MS) {
    proven = true;
    esp_ota_mark_app_valid_cancel_rollback();
  }
  if (shownAt && millis() - shownAt > SHOW_MS) show("", "");
  if (restartAt && (int32_t)(millis() - restartAt) >= 0) ESP.restart();
}
