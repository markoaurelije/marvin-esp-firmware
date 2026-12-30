"""Draws how the KeDei screen is connected to an ESP32 board: python3 tools/screen_wiring.py 38 ../renders/screen_wiring.svg"""
import sys
# Pins from the USB socket to the antenna, USB socket up, seen from above: left and right side
BOARDS = {
    "38": ("ESP32 board with 38 pins (DevKitC, WROVER-E or WROOM)",
           "CLK D0 D1 15 2 0 4 16 17 5 18 19 GND 21 RX TX 22 23 GND".split(), "5V CMD D3 D2 13 GND 12 14 27 26 25 33 32 35 34 VN VP EN 3V3".split()),
    "30": ("ESP32 board with 30 pins (DevKit V1)",
           "3V3 GND D15 D2 D4 RX2 TX2 D5 D18 D19 D21 RX0 TX0 D22 D23".split(), "VIN GND D13 D12 D14 D27 D26 D25 D33 D32 D35 D34 VN VP EN".split()),
}
kind, target = sys.argv[1], sys.argv[2]
title, left, right = BOARDS[kind]
WIRES = [  # screen, GPIO or power, colour, name of the colour
    ("5V", "5V", "#e02020", "red"), ("GND", "GND", "#111111", "black"), ("GND2", "GND", "#666666", "black, second one"), ("CLK", 18, "#d9a400", "yellow"), ("MISO", 19, "#1a9a3c", "green"),
    ("MOSI", 23, "#1f6fe0", "blue"), ("L_CS", 26, "#f07818", "orange"), ("T_CS", 27, "#8a3fc0", "purple"), ("IRQ", 4, "#8c8c8c", "grey")]
COLOR = {w[0]: w[2] for w in WIRES}
P, W, H = 36, 1400, 1840                     # pitch of the pins: 14 pixels are 1 mm
o = []
def text(x, y, s, size=22, color="#222", anchor="start", weight=400, extra=""):
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>')
def rect(x, y, w, h, fill, stroke="none", r=0, sw=2):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

rect(0, 0, W, H, "#ffffff")
text(50, 70, "Screen to ESP32: 8 wires", 44, weight=700)
text(50, 108, title, 24, "#555")

# ESP32
ex, ew, ey = 640, 392, 150
eh = 38 * P // 2 + 40 if kind == "38" else 15 * P + 40
rect(ex, ey, ew, eh, "#1d2733", r=12)
rect(ex + ew / 2 - 45, ey - 18, 90, 60, "#c9ced4", "#8b929a", 6); text(ex + ew / 2, ey + 20, "USB", 22, "#333", "middle", 700)
rect(ex + 100, ey + eh - 330, 192, 300, "#c9ced4", "#8b929a", 4)
text(ex + ew / 2, ey + eh - 190, "ESP32", 32, "#444", "middle", 700); text(ex + ew / 2, ey + eh - 50, "antenna", 20, "#444", "middle")
def number(label): return label.lstrip("D")
used, pins = {}, []
for side, labels in (("l", left), ("r", right)):
    ground = False
    for i, label in enumerate(labels):
        x, y = (ex + 20 if side == "l" else ex + ew - 20), ey + 38 + i * P
        wire = None
        for screen, gpio, *_ in WIRES:
            if screen == "5V": hit = side == "r" and label in ("5V", "VIN")
            elif screen == "GND": hit = side == "r" and label == "GND"
            elif screen == "GND2": hit = side == "l" and label == "GND" and not ground
            else: hit = number(label) == str(gpio)
            if hit: wire = screen
        if wire == "GND2": ground = True
        if wire: used[wire] = (x, y)
        pins.append((x, y, side, label, wire))
assert len(used) == 9, used

# Screen
sx, sy = 102, 1030
rect(sx, sy, 1196, 740, "#15171a", r=10)
text(sx + 1160, sy + 560, "KeDei", 26, "#e8e8e8", "end"); text(sx + 1160, sy + 600, "3.5 inch SPI TFTLCD", 30, "#e8e8e8", "end", 700)
text(sx + 1160, sy + 640, "480*320 16bit/18bit", 26, "#e8e8e8", "end"); text(sx + 1160, sy + 680, "version 6.3 2016/11/1", 26, "#e8e8e8", "end")
text(0, 0, "Raspberry Pi", 60, "#e8e8e8", "middle", extra=f'font-family="serif" transform="translate({sx+75} {sy+370}) rotate(90)"')
for i in range(3):
    rect(sx + 250, sy + 130 + i * 195, 80, 150, "#33373c", "#777", 3); text(0, 0, "74HC595", 20, "#aaa", "middle", extra=f'transform="translate({sx+284} {sy+205+i*195}) rotate(90)"')
text(sx + 640, sy + 420, "Back of the screen", 34, "#ffffff", "middle", 700); text(sx + 640, sy + 458, "socket strips at the top", 24, "#bbb", "middle")
c4, c2, row = sx + 51 * 14, sx + round(76.4 * 14), sy + 32
hole = {}
def socket(cx, names):
    n = len(names[0])
    rect(cx - n * P / 2 - 4, row - P / 2 - 4, n * P + 8, 2 * P + 8, "#2b2e33", "#9aa0a6", 4)
    for j in range(2):
        for i in range(n):
            hole[names[j][i] + ("2" if names[j][i] + "" in hole else "")] = (cx + (i - (n - 1) / 2) * P, row + j * P)
socket(c4, (["L_CS", "T_CS", "IRQ", "GND"], ["GND", "CLK", "MISO", "MOSI"]))
socket(c2, (["5V", "5V"], ["NC", "NC"]))
for (x, y) in hole.values(): rect(x - 10, y - 10, 20, 20, "#000", "#666", 2, 1)
def label(cx, names, w, y):
    n = len(names[0]); rect(cx - n * w / 2, y, n * w, 76, "none", "#e8e8e8", 0, 3)
    for j in range(2):
        for i in range(n):
            s = names[j][i]; free = s == "NC"
            text(cx + (i - (n - 1) / 2) * w, y + 30 + j * 34, s, 24, "#8a8f95" if free else "#ffffff", "middle", 700)
label(c4, (["L_CS", "T_CS", "IRQ", "GND"], ["GND", "CLK", "MISO", "MOSI"]), 78, row + 78)
label(c2, (["5V", "5V"], ["NC", "NC"]), 60, row + 78)

# Wires: sideways out of the ESP32, down, across, down into the socket. The lower row is reached between two holes.
low = ey + eh
base = 990
route = {"5V": ("r", 4, 0), "GND": ("r", 3, 0), "T_CS": ("r", 2, 1), "L_CS": ("r", 1, 2), "CLK": ("l", 3, 6), "GND2": ("l", 5, 7), "IRQ": ("l", 4, 5), "MISO": ("l", 2, 4), "MOSI": ("l", 1, 3)}
for name in ("GND2", "IRQ", "CLK", "MISO", "MOSI", "L_CS", "T_CS", "GND", "5V"):
    side, lane, channel = route[name]
    (x, y), (hx, hy) = used[name], hole["5V2" if name == "5V" else name]
    lx = ex - 10 - lane * 26 if side == "l" else ex + ew + 10 + lane * 26
    cy = low + (base - low) * (channel + .5) / 8 if kind == "30" else 890 + channel * 15.5
    pts = [(x, y), (lx, y), (lx, cy)]
    pts += [(hx - P / 2, cy), (hx - P / 2, hy), (hx, hy)] if hy > row else [(hx, cy), (hx, hy)]
    d = f"M{x} {y}"
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        def near(p, q):
            l = max(abs(p[0] - q[0]), abs(p[1] - q[1])); r = min(9, l / 2); return (q[0] + (p[0] - q[0]) * r / l, q[1] + (p[1] - q[1]) * r / l) if l else q
        s, e = near(a, b), near(c, b)
        d += f" L{s[0]:.1f} {s[1]:.1f} Q{b[0]:.1f} {b[1]:.1f} {e[0]:.1f} {e[1]:.1f}"
    d += f" L{pts[-1][0]} {pts[-1][1]}"
    dash = ' stroke-dasharray="14 8"' if name == "IRQ" else ""
    o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="13"/><path d="{d}" fill="none" stroke="{COLOR[name]}" stroke-width="7" stroke-linecap="round"{dash}/>')
    o.append(f'<circle cx="{hx}" cy="{hy}" r="8" fill="{COLOR[name]}" stroke="#fff" stroke-width="2.5"/>')
for x, y, side, lab, wire in pins:
    o.append(f'<circle cx="{x}" cy="{y}" r="{10 if wire else 7}" fill="{COLOR[wire] if wire else "#6b7580"}" stroke="{"#fff" if wire else "none"}" stroke-width="2.5"/>')
    text(x + (20 if side == "l" else -20), y + 8, lab, 25 if wire else 18, "#fff" if wire else "#8d98a3", "start" if side == "l" else "end", 700 if wire else 400)

# Table and warnings
text(50, 175, "Screen", 22, "#555", weight=700); text(200, 175, "ESP32", 22, "#555", weight=700); text(340, 175, "Wire", 22, "#555", weight=700)
for i, (s, g, c, n) in enumerate(WIRES):
    y = 210 + i * 36
    pin = next(p[3] for p in pins if p[4] == s)
    o.append(f'<line x1="340" y1="{y-8}" x2="385" y2="{y-8}" stroke="{c}" stroke-width="8"{" stroke-dasharray=\'12 7\'" if s == "IRQ" else ""}/>')
    text(50, y, s.rstrip("2"), 26, weight=700); text(200, y, pin, 26, weight=700); text(395, y, n, 20, "#555")
text(50, 536, "IRQ is only for the touch test,", 20, "#555"); text(50, 562, "it can be left out.", 20, "#555")
warn = ["Connect both GND wires. With one", "bad GND the screen stays white.", "", "Pull out USB before you", "connect or change a wire.", "", "5V only to 5V. All other wires", "carry 3.3 V: never 5 V on them.", "", "Colours are a suggestion,", "the names count."]
if kind == "38": warn += ["", "Not the ESP32 pin named CLK:", "CLK of the screen goes to 18."]
rect(40, 590, 400, 30 + 28 * len(warn), "#fff5e0", "#e0a030", 8)
for i, s in enumerate(warn): text(58, 624 + i * 28, s, 22, weight=700 if i in (0, 1, 3, 4) else 400)
text(50, H - 30, "Pins of the screen as printed on its back. Compare the pin names on your ESP32 board too: boards differ.", 21, "#555")
open(target, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">\n' + "\n".join(o) + "\n</svg>\n")
