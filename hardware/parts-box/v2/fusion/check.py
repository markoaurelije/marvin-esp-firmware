"""Checks of version 2 in the model, after the box is built. Changes nothing. Run it from a Fusion script with:
exec(open(path).read(), {'HERE': <this folder>})
Points 1 to 7, 9 and 10 are those of version 1 (../../fusion/check.py), the others are new."""
import re

src = open(HERE + '/../../fusion/check.py').read().replace("HERE + '/../../case/", "HERE + '/../../../case/")
i8, i9, i_h, i10 = (src.index(t) for t in ("print('8. Carrying handle", "print('9. Bolts", "top = z0 + mm('cave') + 1.15", "print('10. Sizes')"))
exec(compile(src[:i8] + src[i9:i_h] + src[i10:], 'check of version 1', 'exec'), globals())      # there is no handle

FAIL = []


def want(ok, text):
    print('   %s %s' % ('ok  ' if ok else 'BAD ', text))
    if not ok:
        FAIL.append(text)


deg = lambda n: math.degrees(g['design'].userParameters.itemByName(n).value)
code = open(HERE + '/../firmware/src/LidCode.h').read()
PATTERN = re.search(r'LID_PATTERN\[\] = "([01]{24})"', code).group(1)
SENSORS = [int(k) for k in re.search(r'LID_SENSORS\[\] = \{([\d, ]+)\}', code).group(1).split(',')]
zh, zt, zl, z0, rs = mm('z_hub'), mm('z_top'), mm('z_lid'), mm('z_stack'), mm('sen_r')
NAMES = {'base': PART['Base'], 'lid': PART['Lid'], 'holder': PART['Centre holder'], 'plate': PART['Centre plate']}


def box(x0, x1, y0, y1, z0_, z1):
    return T.createBox(adsk.core.OrientedBoundingBox3D.create(P3((x0 + x1) / 20, (y0 + y1) / 20, (z0_ + z1) / 20), V3(1, 0, 0), V3(0, 1, 0), (x1 - x0) / 10, (y1 - y0) / 10, (z1 - z0_) / 10))


hits = lambda b, names: {n: round(vol(T.copy(b), names[n]), 3) for n in names if vol(T.copy(b), names[n]) >= .001}

print('11. Code of the lid: a spot of 2.4 x 1.2 mm below each sensor, part of it that hits plastic')
bad = 0
for p in range(24):
    for off in (-1.5, 0, 1.5):
        l = rot(new('Lid'), p * P + off)
        for k in SENSORS:
            spot = rot(box(rs - 1.2, rs + 1.2, -.6, .6, zt + .2, zl - .2), k * P)
            full = spot.volume * 1000
            bad += abs(vol(spot, l) / full - int(PATTERN[(k - p) % 24])) > .01
want(bad == 0, 'all 24 positions x 5 sensors read as in LidCode.h, also with the lid 1.5 deg off (wrong: %d)' % bad)
w = [vol(rot(box(rs - 1.2, rs + 1.2, -1.5, 1.5, zt - 8, zt - .1), k * P), PART['Base']) for k in SENSORS]
want(max(w) < .001, 'nothing within 8 mm below the lid: seen through a window, the nearest plastic is 11 mm away from a sensor')

print('12. Sensors: 3.6 x 2.9 mm, 4.8 mm with legs, 1.7 mm high')
a = math.radians(P / 2)
BOLTS = [rot(bolt(mm('bolt_r'), 0, zh + mm('bolt_t') - .15), P / 2 + 120 * k) for k in range(3)]
for k in SENSORS:
    b = rot(box(rs - 1.8, rs + 1.8, -2.4, 2.4, zh + mm('sen_d'), zh + mm('sen_d') + 1.7), k * P)
    r = rot(box(mm('hub_r - hub_t') - 1, rs - 1.9, -1.5, 1.5, zh + .05, zh + 1.2), k * P)
    want(not hits(b, NAMES) and not hits(r, NAMES) and all(vol(T.copy(r), q) < .001 for q in BOLTS), 'field %2d: sensor and way for its wires are free %s' % (k, hits(b, NAMES)))
print('   from the sensor to the lid: %.2f mm lying, %.2f mm lifted' % (zh + mm('sen_d') - zl, zh + mm('sen_d') - zl - mm('lid_play')))
print('   lid: window to arm slot %.2f mm, window to opening %.2f mm, between two windows %.1f mm; holder above a sensor %.2f mm' % (
    rs - mm('code_w') / 2 - mm('hub_r + lid_gap + arm_t + arm_slot'), mm('open_r1') - rs - mm('code_w') / 2, 2 * rs * math.sin(math.radians((P - deg('code_a')) / 2)), mm('holder_e - sen_d - sen_t')))

print('13. Ribbon cable, 12.7 x 1 mm, below position 22')
flat = rot(box(43.2, 130, -6.35, 6.35, .2, 1.2), -30)
rise = rot(box(42.2, 43.3, -6.35, 6.35, .2, 5), -30)
want(not hits(flat, NAMES), 'fits into the channel of the base')
want(vol(T.copy(rise), PART['Base']) < .001, 'fits up along the wall in the middle')
below = {n: move(new(m), 0, 0, -z0) for n, m in (('holder below', 'Centre holder'), ('lid below', 'Lid'), ('base below', 'Base'))}
for s in (.05, mm('lock_s1'), mm('lock_s2')):
    below['slider below, %.0f mm up' % s] = move(placed(PART['Lock slider'], s, .01, 0, 30), 0, 0, -z0)
want(not hits(flat, below) and not hits(rise, below), 'clear of a box below %s %s' % (hits(flat, below), hits(rise, below)))
print('   floor above the channel %.1f mm; position 22 is %.1f mm deep, the others %.1f mm' % (1.2, zt - mm('rib_ch') - 1.2, zt - mm('floor_t')))

print('14. Stand: screen, ESP32 and socket for the ribbon')
sy = mm('st_y')
stand, cover = PART['Screen stand'], PART['Stand cover']
ST = {'stand': stand, 'cover': cover}
L, B, zp, D = mm('pcb_l') / 2, mm('pcb_w') / 2, mm('st_front + lcd_t'), mm('st_deep')
zb = zp + mm('pcb_t')
IN = [('glass', box(-L, L, -B, B, mm('st_front'), zp)), ('board', box(-L, L, -B, B, zp, zb)),
      ('chips', box(-L + 6, L - 6, -B + 6, B - 7, zb, zb + 2)),
      ('socket strip, 4 pins, with jumper wires', box(L - 12.2, L - 2.5, B - 6.1, B - .9, zb, zb + 22.5)),
      ('socket strip, 8 pins, with jumper wires', box(L - 40.2, L - 29.9, B - 6.1, B - .9, zb, zb + 22.5)),
      ('ESP32 board, 55 x 28 x 14 mm', box(-42, 13, -4, 24, D - 14, D - .05)),
      ('board with the ribbon socket, 40 x 17 x 10 mm', box(-20, 20, 26.5, 43.5, D - 10, D - .05))]
IN = [(n, move(b, 0, sy, 0)) for n, b in IN]
for i, (n, b) in enumerate(IN):
    o = [m for m, q in IN[i + 1:] if vol(T.copy(b), q) > .001]
    want(not hits(b, ST) and not o, '%s %s %s' % (n, hits(b, ST) or '', o or ''))
# edges around the picture, seen from the front with the socket strips at the top. Left is +x, the side of the strip
# with 4 pins; the firmware turns the picture for this way round. The board can move by pcb_gap to each side
LEFT, RIGHT, TOP, BOTTOM = 8.9, 3.6, 3.6, 2.9
x0, x1, y0, y1, gap = -L + RIGHT, L - LEFT, -B + BOTTOM, B - TOP, mm('pcb_gap')
pic = move(box(x0 - gap, x1 + gap, y0 - gap, y1 + gap, -5, mm('st_front') - .01), 0, sy, 0)
want(not hits(pic, ST), 'the whole picture is in the window, also with the board %.1f mm off: free edges right %.2f, left %.2f, bottom %.2f, top %.2f mm' % (
    gap, x0 - mm('win_x - win_l / 2'), mm('win_x + win_l / 2') - x1, y0 - mm('win_y - win_w / 2'), mm('win_y + win_w / 2') - y1))
print('   front over the edge of the board: right %.1f, left %.1f, bottom %.1f, top %.1f mm' % (
    mm('win_x - win_l / 2') + L, L - mm('win_x + win_l / 2'), mm('win_y - win_w / 2') + B, B - mm('win_y + win_w / 2')))
want(vol(new('Screen stand'), cover) < .001, 'stand and cover don\'t overlap')
want(max(vol(move(T.copy(cover), 0, 0, k), q) for k in range(0, 45, 3) for q in (stand,)) < .001, 'the cover goes in from behind')
plug = move(box(-70, -42.1, 4, 16, D - 14, D - 3), 0, sy, 0)
want(not hits(plug, ST), 'a USB plug of 12 x 11 mm goes in through the side')
sock = move(box(-10.2, 10.2, 30.6, 39.4, D, D + 9), 0, sy, 0)
want(not hits(sock, ST), 'a 2 x 5 socket with collar goes through the cover')
for sg in (1, -1):
    for y in (-1.5, 37):
        x = sg * (L + mm('pcb_gap') + 5.5)
        q = bolt(x, y + sy, D + mm('cov_t') + .15 - .3)
        h = hits(q, ST)
        want(set(h) <= {'stand'} and 15 < h.get('stand', 0) < 26, 'bolt M4 x 8 at %+.0f, %+.0f: %s' % (x, y, h))

slide = max(vol(move(T.copy(b), 0, k * math.tan(math.radians(deg('st_tilt'))), k), stand) for n, b in IN[:2] for k in (0, .5, 1, 2, 4, 6, 8, 12, 16, 20, 25, 30, 35, 40))
want(slide < .001, 'the screen slides in from behind, along the slanted walls (overlap %.3f)' % slide)
print('15. Does the stand stand? Weights: plastic 1.24 g/cm3 as if solid, screen 60 g, ESP32 10 g')
tilt = math.radians(deg('st_tilt'))
m = [(b.volume * 1.24, b.physicalProperties.centerOfMass) for b in (stand, cover)]
m += [(60, P3(0, sy / 10, zp / 10)), (10, P3(-.5, (sy + 10) / 10, (D - 7) / 10))]
M = sum(k for k, _ in m)
y_, z_ = sum(k * q.y for k, q in m) / M * 10 - sy, sum(k * q.z for k, q in m) / M * 10
hy = B + mm('pcb_gap')
along = lambda y, z: z * math.cos(tilt) + (y + hy + mm('st_wall') / math.cos(tilt) + zb * math.tan(tilt)) * math.sin(tilt)       # along the table, from the front edge to the back
length = (D + mm('cov_t')) / math.cos(tilt)
s = along(y_, z_)
high = (2 * hy + zb * math.tan(tilt) + 2 * mm('st_wall') / math.cos(tilt)) * math.cos(tilt)
print('   foot %.0f mm deep; middle of the weight %.0f mm behind its front edge; %.0f g; %.0f mm high' % (length, s, M, high))
want(8 < s < length - 8, 'the weight is well inside the foot')
print('16. The holder fits only in one direction')
pin = rot(move(cyl(mm('key_d') / 2 + .05, zh, zh + 3), mm('bolt_r'), 0, 0), deg('key_a'))
old = new('Base')
T.booleanOperation(old, T.copy(pin), BO.DifferenceBooleanType)
right, wrong = [vol(rot(new('Centre holder'), a), PART['Base']) for a in (-.5, 0, .5)], [vol(rot(new('Centre holder'), a), PART['Base']) for a in (120, 240)]
want(vol(T.copy(pin), PART['Base']) > 10, 'the pin is there')
want(max(right) < .001, 'right direction: the pin has room in its recess, also with the holder 0.5 deg off')
want(min(wrong) > 10, 'wrong directions: the holder hits the pin (%.1f and %.1f mm3)' % tuple(wrong))
want(max(vol(rot(new('Centre holder'), a), old) for a in (0, 120, 240)) < .001, 'it also fits a base without the pin, but there in all three directions')
print('RESULT of 11 to 16: %s' % ('all ok' if not FAIL else '%d BAD' % len(FAIL)))
