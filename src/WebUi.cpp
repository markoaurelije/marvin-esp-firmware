#include "WebUi.h"
#include "App.h"
#include "Ota.h"
#include "Platform.h"
#include "WifiSetup.h"
#include "config.h"

namespace {

HttpServer server(80);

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
#banner{display:none;background:var(--a);color:#fff;border-radius:.6rem;padding:.7rem;margin:1rem 0}
#nets{margin:.5rem 0;max-height:14rem;overflow:auto}
.net{display:flex;justify-content:space-between;padding:.45rem .5rem;border-radius:.4rem;cursor:pointer}
.net:hover,.net.sel{background:#8883}
input[type=password]{width:100%;box-sizing:border-box;margin-top:.5rem}
</style></head><body>
<h1>MarVin2</h1>
<div id="clock">--:--</div>
<div id="room"></div>
<div class="muted" id="info">connecting...</div>
<div id="banner"><b>Setup mode.</b> Pick your Wi-Fi network below and enter its password.</div>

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
<fieldset id="wifi"><legend>Wi-Fi</legend>
<div class="muted" id="wstate"></div>
<div id="nets"></div>
<div class="row"><button class="alt" onclick="scan(1)">Scan networks</button></div>
<input type="text" id="ssid" placeholder="Network name" style="margin-top:.5rem">
<input type="password" id="pass" placeholder="Password (empty for open networks)">
<div class="row"><button onclick="join()">Connect</button></div>
<div class="muted" id="joinmsg"></div>
</fieldset>
<div id="toast"></div>
<p class="muted"><a href="/update" style="color:inherit">Firmware update</a></p>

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
  $('room').textContent=s.room?`${s.room.temp.toFixed(1)} °C · ${s.room.humidity} % humidity`:'';
  $('info').textContent=s.wifi==='connected'?`${s.ssid} · ${s.ip} · ${s.rssi} dBm · up ${Math.floor(s.uptime/60)} min`
   :`Not connected to Wi-Fi · up ${Math.floor(s.uptime/60)} min`;
  showSetup(s);
  $('cur').textContent=s.message?(s.loop?'Looping: ':'Showing: ')+s.message:'';
  if(document.activeElement!==$('bright')){$('bright').value=s.brightness;$('bv').textContent=s.brightness}
  if(document.activeElement!==$('tz'))$('tz').value=s.tz;
 }catch(e){$('info').textContent='device unreachable'}
}
async function scan(refresh){
 $('nets').textContent='Scanning...';
 try{const r=await (await fetch('/api/scan'+(refresh?'?refresh=1':''))).json();
  if(r.scanning){setTimeout(()=>scan(0),1500);return}
  $('nets').textContent=r.networks.length?'':'No networks found';
  for(const n of r.networks){
   const d=document.createElement('div');d.className='net';
   const a=document.createElement('span');a.textContent=n.ssid;
   const b=document.createElement('span');b.className='muted';b.textContent=n.rssi+' dBm'+(n.open?'':' \u{1F512}');
   d.append(a,b);
   d.onclick=()=>{$('ssid').value=n.ssid;document.querySelectorAll('.net').forEach(x=>x.classList.remove('sel'));
    d.classList.add('sel');$('pass').focus()};
   $('nets').append(d)}
 }catch(e){$('nets').textContent='Scan failed'}
}
async function join(){
 const ssid=$('ssid').value;if(!ssid){toast('Pick a network first');return}
 await post('/api/wifi',{ssid,pass:$('pass').value});
 $('joinmsg').textContent='Connecting to '+ssid+'... If this page stops responding, the device has '+
  'probably joined the network: switch back to your normal Wi-Fi and open http://marvin2.local/';
}
let setupShown=false;
function showSetup(s){
 $('banner').style.display=s.ap?'block':'none';
 if(s.ap&&!setupShown){setupShown=true;$('banner').after($('wifi'));scan(0)}
 $('wstate').textContent=(s.wifi==='connected'?'Connected to '+s.ssid+' ('+s.ip+')':
  (s.ssid?s.ssid+': '+s.wifi:'No network stored'))+(s.ap?' · setup network '+s.apSsid+' is on':'');
}
$('text').addEventListener('keydown',e=>{if(e.key==='Enter')msg(0)});
$('pass').addEventListener('keydown',e=>{if(e.key==='Enter')join()});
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

  // Network list for the setup page. The scan runs in the background:
  // the first call (or ?refresh=1) starts it and returns {"scanning":true}.
  server.on("/api/scan", HTTP_GET, [] {
    int n = WiFi.scanComplete();
    if (n == WIFI_SCAN_RUNNING) return server.send(200, "application/json", "{\"scanning\":true}");
    if (n < 0 || server.arg("refresh") == "1") {
      WiFi.scanDelete();
      WiFi.scanNetworks(true);
      return server.send(200, "application/json", "{\"scanning\":true}");
    }
    // Strongest entry per SSID, strongest first.
    int order[n];
    int count = 0;
    for (int i = 0; i < n; i++) {
      if (WiFi.SSID(i).isEmpty()) continue;  // hidden network
      int dup = -1;
      for (int k = 0; k < count; k++)
        if (WiFi.SSID(order[k]) == WiFi.SSID(i)) dup = k;
      if (dup < 0) order[count++] = i;
      else if (WiFi.RSSI(i) > WiFi.RSSI(order[dup])) order[dup] = i;
    }
    for (int a = 1; a < count; a++)
      for (int b = a; b > 0 && WiFi.RSSI(order[b]) > WiFi.RSSI(order[b - 1]); b--)
        std::swap(order[b], order[b - 1]);

    String j = "{\"scanning\":false,\"networks\":[";
    for (int k = 0; k < count; k++) {
      int i = order[k];
      if (k) j += ',';
      j += "{\"ssid\":\"" + app::jsonEscape(WiFi.SSID(i)) + "\",\"rssi\":" + String(WiFi.RSSI(i)) +
           ",\"open\":" + (WiFi.encryptionType(i) == WIFI_ENC_OPEN ? "true" : "false") + "}";
    }
    j += "]}";
    server.send(200, "application/json", j);
  });

  server.on("/api/wifi", HTTP_POST, [] {
    String ssid = server.arg("ssid");
    String pass = server.arg("pass");
    if (ssid.isEmpty() || ssid.length() > 32) return bad("ssid must be 1..32 chars");
    if (pass.length() > 64 || (pass.length() > 0 && pass.length() < 8))
      return bad("password must be empty or 8..64 chars");
    ok();  // reply first: the connection may drop when the radio changes channel
    wifisetup::connect(ssid.c_str(), pass.c_str());
  });

  ota::attach(server);

  server.onNotFound([] {
    // Captive portal: in setup mode, send any other host/path to the setup page
    // so phones pop it up automatically after joining the network.
    if (wifisetup::apActive() && server.hostHeader() != wifisetup::apIp()) {
      server.sendHeader("Location", "http://" + wifisetup::apIp() + "/", true);
      return server.send(302, "text/plain", "");
    }
    server.send(404, "text/plain", "not found");
  });
  server.begin();

  if (MDNS.begin(HOSTNAME)) MDNS.addService("http", "tcp", 80);
}

void loop() {
  server.handleClient();
  ota::loop();
#ifndef ESP32
  MDNS.update();  // the ESP32 answers in the background
#endif
}

}  // namespace webui
