#include "WebUi.h"
#include <ESP8266WebServer.h>
#include <ESP8266mDNS.h>
#include "App.h"
#include "config.h"

namespace {

ESP8266WebServer server(80);

const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MarVin2</title>
<style>
:root{color-scheme:light dark;--a:#d33}
body{font:16px system-ui,sans-serif;max-width:28rem;margin:0 auto;padding:1rem}
h1{font-size:1.3rem;margin:0 0 .2rem}
#clock{font:700 2.6rem ui-monospace,monospace;color:var(--a);letter-spacing:.1em}
.muted{opacity:.65;font-size:.85rem}
fieldset{border:1px solid #8884;border-radius:.6rem;margin:1rem 0;padding:.8rem}
legend{font-weight:600;padding:0 .3rem}
input,select,button{font:inherit;padding:.45rem .6rem;border-radius:.4rem;border:1px solid #8886}
input[type=text]{width:100%;box-sizing:border-box}
input[type=range]{width:100%;padding:0}
.row{display:flex;gap:.5rem;margin-top:.5rem;flex-wrap:wrap}
button{cursor:pointer;background:var(--a);color:#fff;border:0}
button.alt{background:#8883;color:inherit}
#toast{min-height:1.2em;font-size:.85rem}
</style></head><body>
<h1>MarVin2</h1>
<div id="clock">--:--</div>
<div class="muted" id="info">connecting...</div>

<fieldset><legend>Message</legend>
<input type="text" id="text" maxlength="150" placeholder="Text to scroll">
<div class="row">
<button onclick="msg(0)">Show once</button>
<button onclick="msg(1)">Loop</button>
<button class="alt" onclick="post('/api/stop')">Stop</button>
</div>
<div class="muted" id="cur"></div>
</fieldset>

<fieldset><legend>Brightness <span id="bv"></span></legend>
<input type="range" id="bright" min="0" max="15"
 oninput="bv.textContent=this.value" onchange="post('/api/bright',{value:this.value})">
</fieldset>

<fieldset><legend>Time zone</legend>
<select id="tzsel" onchange="if(this.value)tz.value=this.value">
<option value="">Presets...</option>
<option value="UTC0">UTC</option>
<option value="GMT0BST,M3.5.0/1,M10.5.0">London</option>
<option value="CET-1CEST,M3.5.0,M10.5.0/3">Central Europe</option>
<option value="EET-2EEST,M3.5.0/3,M10.5.0/4">Eastern Europe</option>
<option value="EST5EDT,M3.2.0,M11.1.0">US Eastern</option>
<option value="PST8PDT,M3.2.0,M11.1.0">US Pacific</option>
</select>
<div class="row"><input type="text" id="tz" style="flex:1">
<button onclick="post('/api/tz',{tz:tz.value})">Save</button></div>
</fieldset>
<div id="toast"></div>

<script>
const $=id=>document.getElementById(id);
let editing=false;
function toast(t){$('toast').textContent=t;setTimeout(()=>$('toast').textContent='',2500)}
async function post(url,data){
 try{const r=await fetch(url,{method:'POST',body:new URLSearchParams(data||{})});
  toast(r.ok?'OK':'Error: '+await r.text());refresh()}catch(e){toast('Device unreachable')}
}
function msg(loop){const t=$('text').value.trim();if(t)post('/api/msg',{text:t,loop})}
async function refresh(){
 try{const s=await (await fetch('/api/status')).json();
  $('clock').textContent=s.synced?s.time:'--:--';
  $('info').textContent=`${s.ssid} · ${s.ip} · ${s.rssi} dBm · up ${Math.floor(s.uptime/60)} min`;
  $('cur').textContent=s.message?(s.loop?'Looping: ':'Showing: ')+s.message:'';
  if(document.activeElement!==$('bright')){$('bright').value=s.brightness;$('bv').textContent=s.brightness}
  if(document.activeElement!==$('tz'))$('tz').value=s.tz;
 }catch(e){$('info').textContent='device unreachable'}
}
$('text').addEventListener('keydown',e=>{if(e.key==='Enter')msg(0)});
refresh();setInterval(refresh,2000);
</script></body></html>)HTML";

void ok() { server.send(200, "text/plain", "ok"); }
void bad(const char* why) { server.send(400, "text/plain", why); }

}  // namespace

namespace webui {

void begin() {
  server.on("/", HTTP_GET, [] { server.send_P(200, "text/html; charset=utf-8", PAGE); });

  server.on("/api/status", HTTP_GET,
            [] { server.send(200, "application/json", app::statusJson()); });

  server.on("/api/msg", HTTP_POST, [] {
    String text = server.arg("text");
    text.trim();
    if (text.isEmpty()) return bad("text is empty");
    app::showMessage(text.c_str(), server.arg("loop") == "1");
    ok();
  });

  server.on("/api/stop", HTTP_POST, [] {
    app::stopMessage();
    ok();
  });

  server.on("/api/bright", HTTP_POST, [] {
    if (!server.hasArg("value")) return bad("missing value");
    int v = server.arg("value").toInt();
    if (v < 0 || v > 15) return bad("value must be 0..15");
    app::setBrightness(v);
    ok();
  });

  server.on("/api/tz", HTTP_POST, [] {
    String tz = server.arg("tz");
    tz.trim();
    if (tz.isEmpty() || tz.length() > 63) return bad("tz must be 1..63 chars");
    app::setTimezone(tz.c_str());
    ok();
  });

  server.onNotFound([] { server.send(404, "text/plain", "not found"); });
  server.begin();

  if (MDNS.begin(HOSTNAME)) MDNS.addService("http", "tcp", 80);
}

void loop() {
  server.handleClient();
  MDNS.update();
}

}  // namespace webui
