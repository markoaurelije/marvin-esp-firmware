"""Version 2 of the parts box: the box of version 1 that knows its lid, and a stand for the 3.5 inch screen
beside it. Run by rebuild.py.

The box comes from ../../fusion/build_box.py. New are the windows in the lid, the sensors in the centre holder
and, for boxes that are printed from now on, a flat channel for the ribbon cable below the base. A base of
version 1 can be used as it is. The window code comes from ../firmware/src/LidCode.h.

Stand: y up along the screen, z from its front to the back, so x is to the LEFT when you look at the screen. It is
drawn lying on its face, the way it is printed, and beside the box."""
import re

V1 = HERE + '/../../fusion/build_box.py'
src = open(V1).read()
exec(compile(src[:src.index('\nbuild_base()\n')], V1, 'exec'), globals())      # its last lines start the build

code = open(HERE + '/../firmware/src/LidCode.h').read()
PATTERN = re.search(r'LID_PATTERN\[\] = "([01]{24})"', code).group(1)
SENSORS = [int(k) for k in re.search(r'LID_SENSORS\[\] = \{([\d, ]+)\}', code).group(1).split(',')]

for n_, e_, u_, c_ in (
    # sizes of version 1 that change
    ('arm_slot', '0.9 mm', 'mm', 'free space behind a click arm; less than in version 1, for the windows'),
    ('holder_e', '2.5 mm', 'mm', 'thickness of the edge of the holder, with the sensors in it'),
    # sensors QRE1113GR: 3.6 mm along the radius, 4.8 mm across with its legs, 1.7 mm high
    ('sen_r', '39.4 mm', 'mm', 'middle of the sensors and of the windows in the lid'),
    ('sen_l', '3.9 mm', 'mm', 'pocket for a sensor, along the radius'),
    ('sen_w', '5.2 mm', 'mm', 'pocket for a sensor, across, with its legs'),
    ('sen_d', '0.5 mm', 'mm', 'from the bottom of the holder to the face of the sensor'),
    ('sen_t', '1.7 mm', 'mm', 'height of a sensor'),
    ('wire_w', '4.5 mm', 'mm', 'groove for its wires'),
    ('wire_h', '1.3 mm', 'mm', 'groove for its wires'),
    ('code_w', '2.6 mm', 'mm', 'windows in the lid, along the radius'),
    ('code_a', '9 deg', 'deg', 'windows in the lid, along the turn; the fields are 15 deg'),
    # ribbon cable, 10 wires, 12.7 x 1 mm
    ('rib_cw', '13.6 mm', 'mm', 'channel for the ribbon cable'),
    ('rib_ch', '1.6 mm', 'mm', 'channel for the ribbon cable'),
    ('tie_w', '4.5 mm', 'mm', 'cable tie that holds the ribbon cable'),
    # pin on the hub, so that the holder only fits in the one right direction; in the two wrong ones it hits plastic
    ('key_a', '-60 deg', 'deg', 'where the pin is; 120 and 240 deg further there must be no opening in the holder'),
    ('key_d', '4 mm', 'mm', 'pin'),
    ('key_h', '1.2 mm', 'mm', 'pin'),
    ('key_gap', '0.4 mm', 'mm', 'gap around and above the pin'),
    # screen board, KeDei 3.5 inch, version 6.3, measured on 2026-12-30; for another board measure yours
    ('pcb_l', '86.14 mm', 'mm', 'screen board, length - measured'),
    ('pcb_w', '56.4 mm', 'mm', 'screen board, width - measured'),
    ('pcb_t', '1.62 mm', 'mm', 'screen board, thickness of the bare board - measured'),
    ('lcd_t', '5.7 mm', 'mm', 'from the board to the front of the glass - measured'),
    ('pcb_gap', '0.4 mm', 'mm', 'gap around the board, each side'),
    ('win_l', '77 mm', 'mm', 'window; the picture is 73.4 x 49 mm'),
    ('win_w', '51.5 mm', 'mm', 'window'),
    ('win_x', '-2.65 mm', 'mm', 'middle of the picture to the left of the middle of the board, seen from the front - measured'),
    ('win_y', '-0.35 mm', 'mm', 'middle of the picture above the middle of the board - measured'),
    # stand
    ('st_y', '-220 mm', 'mm', 'where the stand is drawn'),
    ('st_wall', '2 mm', 'mm', 'walls'),
    ('st_front', '1.2 mm', 'mm', 'front, over the edge of the glass'),
    ('st_deep', '46 mm', 'mm', 'depth without the cover'),
    ('st_tilt', '30 deg', 'deg', 'the screen leans back by this angle; more than 45 deg would need supports'),
    ('cov_t', '2.4 mm', 'mm', 'cover'),
    ('foam', '0.5 mm', 'mm', 'free height above the board for a strip of foam'),
):
    param(n_, e_, u_, c_)


def comp_of(name):
    return [o for o in root.occurrences if o.component.name == name][0].component


def single(c, name=None):
    if c.bRepBodies.count != 1:
        raise RuntimeError('%s has %d bodies' % (c.name, c.bRepBodies.count))
    if name:
        c.bRepBodies.item(0).name = name
    return c.bRepBodies.item(0)


def at_field(c, body, k, name):
    if k % 24:
        turn(c, [body], '%d deg' % (15 * k), name)


def revolve_at(r, pts, c, name):
    """A round part around an upright axis at the radius r: made in the middle, then moved out."""
    f = revolve(c, pts, NEW, name=name)
    i = c.features.moveFeatures.createInput2(coll([f.bodies.item(0)]))
    i.defineAsTranslateXYZ(VI.createByString(r), VI.createByString('0 mm'), VI.createByString('0 mm'), True)
    c.features.moveFeatures.add(i).name = name + ' outwards'
    return f


# ---------------------------------------------------------------- base: channel for the ribbon at position 22
def more_base():
    c = comp_of('Base')
    body = single(c)
    up = one(prism(c, 'z', '0 mm', 'rib_ch + 1.2 mm', rect('r_in1 - 0.7 mm', 'x_low - scoop + 1 mm', '-(rib_cw / 2 + 1.2 mm)', 'rib_cw / 2 + 1.2 mm'), NEW, name='floor above the ribbon'), 'floor')
    # flat through the base, and a bit out of the inner wall, so that the ribbon gets past the holder of a box below
    t = one(prism(c, 'z', '-1 mm', 'rib_ch', rect('r_in1 - 5 mm', 'r_max + 6 mm', '-rib_cw / 2', 'rib_cw / 2'), NEW, name='channel for the ribbon'), 'channel')
    e = one(prism(c, 'z', '-1 mm', 'cave', rect('r_in1 - 5 mm', 'r_in1 - 0.6 mm', '-rib_cw / 2', 'rib_cw / 2'), NEW, name='ribbon beside a box below'), 'channel')
    combine(c, t, [e], JOIN, 'way of the ribbon')
    turn(c, [up, t], '-30 deg', 'ribbon to position 22')
    combine(c, body, [up], JOIN, 'floor above the ribbon')
    combine(c, body, [t], CUT, 'channel for the ribbon')
    pin = one(revolve_at('bolt_r', [('0 mm', 'z_hub - 0.5 mm'), ('key_d / 2', 'z_hub - 0.5 mm'), ('key_d / 2', 'z_hub + key_h - 0.4 mm'), ('key_d / 2 - 0.4 mm', 'z_hub + key_h'), ('0 mm', 'z_hub + key_h')], c, 'pin'), 'pin')
    turn(c, [pin], 'key_a', 'pin to its place')
    combine(c, body, [pin], JOIN, 'pin for the holder')
    single(c, 'base')


# ---------------------------------------------------------------- lid: windows
def more_lid():
    c = comp_of('Lid')
    body = single(c)
    wins = []
    for k, bit in enumerate(PATTERN):
        if bit == '0':
            w = one(revolve(c, [('sen_r - code_w / 2', 'z_top - 1 mm'), ('sen_r + code_w / 2', 'z_top - 1 mm'), ('sen_r + code_w / 2', 'z_lid + 1 mm'), ('sen_r - code_w / 2', 'z_lid + 1 mm')], NEW, name='window %d' % k, angle='code_a'), 'window')
            at_field(c, w, k, 'window to field %d' % k)
            wins.append(w)
    combine(c, body, wins, CUT, 'windows of the code')
    single(c)


# ---------------------------------------------------------------- centre holder: sensors
def more_holder():
    c = comp_of('Centre holder')
    body = single(c)
    cuts = []
    for k in SENSORS:
        s = one(prism(c, 'z', 'z_hub - 1 mm', 'z_hub + sen_d + sen_t', rect('sen_r - sen_l / 2', 'sen_r + sen_l / 2', '-sen_w / 2', 'sen_w / 2'), NEW, name='sensor %d' % k), 'tool')
        w = one(prism(c, 'z', 'z_hub - 1 mm', 'z_hub + wire_h', rect('hub_r - hub_t - 3 mm', 'sen_r', '-wire_w / 2', 'wire_w / 2'), NEW, name='wires of sensor %d' % k), 'tool')
        combine(c, s, [w], JOIN, 'sensor %d with wires' % k)
        at_field(c, s, k, 'sensor to field %d' % k)
        cuts.append(s)
    # a cable tie through two slots holds the ribbon; it lies in a groove, so the white plate stays flat
    t = one(prism(c, 'z', 'z_plate - 1.6 mm', 'z_plate + 0.1 mm', rect('-tie_w / 2', 'tie_w / 2', '-9.5 mm', '9.5 mm'), NEW, name='groove for the cable tie'), 'tool')
    s = [one(prism(c, 'z', 'z_hub - 1 mm', 'z_plate', rect('-tie_w / 2', 'tie_w / 2', a, b), NEW, name='slot for the cable tie'), 'tool') for a, b in (('-9.5 mm', '-7.3 mm'), ('7.3 mm', '9.5 mm'))]
    combine(c, t, s, JOIN, 'way of the cable tie')
    turn(c, [t], '-30 deg', 'towards position 22')
    k = one(prism(c, 'z', 'z_hub - 1 mm', 'z_hub + key_h + key_gap', circ('bolt_r', '0 mm', 'key_d + 2 * key_gap'), NEW, name='recess for the pin'), 'tool')
    turn(c, [k], 'key_a', 'recess to its place')
    a = one(prism(c, 'z', 'z_plate - 0.6 mm', 'z_plate + 0.1 mm', ('poly', [('24 mm', '0 mm'), ('18 mm', '4 mm'), ('18 mm', '1.2 mm'), ('11 mm', '1.2 mm'), ('11 mm', '-1.2 mm'), ('18 mm', '-1.2 mm'), ('18 mm', '-4 mm')]), NEW, name='arrow to the lock slider'), 'tool')
    combine(c, body, cuts + [t, k, a], CUT, 'openings')
    single(c, 'holder')


# ---------------------------------------------------------------- stand for the screen
# The socket strip of the board is at the top; the firmware turns the picture. On the side with x < 0, the right
# one when you look at the screen, the USB cable goes in.
PILLARS = [('', '14 mm', '4 mm'), ('-', '26.2 mm', '1.6 mm')]
BLOCKS = [(sg, y, w) for sg in ('', '-') for y, w in (('-1.5 mm', '4 mm'), ('37 mm', '5 mm'))]


def build_stand():
    Y = lambda e: 'st_y + (%s)' % e
    hx, hy = 'pcb_l / 2 + pcb_gap', 'pcb_w / 2 + pcb_gap'                  # half of the room for the board
    wx = hx + ' + 10 mm'                                                  # inner side walls; the bolts are beside the board, so that it can go in
    zb = 'st_front + lcd_t + pcb_t'                                       # back of the board
    # inner faces: the lower wall is the foot. It meets the lower edge of the board and holds it from behind
    low = lambda z, d='0 mm': '-(%s) + (%s - (%s)) * tan(st_tilt) - (%s) / cos(st_tilt)' % (hy, z, zb, d)
    top = lambda z, d='0 mm': '%s + (%s - st_front) * tan(st_tilt) + (%s) / cos(st_tilt)' % (hy, z, d)       # from the front on, so that the board can slide in

    c = comp('Screen stand').component
    body = one(prism(c, 'x', '-(%s + st_wall)' % wx, '%s + st_wall' % wx, ('poly', [(Y(low('0 mm', 'st_wall')), '0 mm'), (Y('%s + st_wall / cos(st_tilt)' % hy), '0 mm'),
        (Y('%s + st_wall / cos(st_tilt)' % hy), 'st_front'), (Y(top('st_deep', 'st_wall')), 'st_deep'), (Y(low('st_deep', 'st_wall')), 'st_deep')]), NEW, name='stand'), 'stand')
    e = 'st_deep + 1 mm'
    prism(c, 'x', '-(%s)' % wx, wx, ('poly', [(Y(low('st_front')), 'st_front'), (Y(hy), 'st_front'), (Y(top(e)), e), (Y(low(e)), e)]), CUT, [body], 'inside')
    prism(c, 'z', '-1 mm', 'st_front + 1 mm', rect('win_x - win_l / 2', 'win_x + win_l / 2', Y('win_y - win_w / 2'), Y('win_y + win_w / 2')), CUT, [body], 'window')
    # ribs hold the lower edge and the sides of the board
    for sg in ('', '-'):
        prism(c, 'z', 'st_front - 0.2 mm', zb, [rect('%s(%s)' % (sg, hx), '%s(%s + 0.5 mm)' % (sg, wx), Y(a), Y(b)) for a, b in (('-20 mm', '-17 mm'), ('17 mm', '20 mm'))], JOIN, [body], 'ribs beside the board')
        prism(c, 'x', sg + '24 mm', sg + '27 mm', ('poly', [(Y(low('st_front', '0.5 mm')), 'st_front - 0.2 mm'), (Y('-(%s)' % hy), 'st_front - 0.2 mm'), (Y('-(%s)' % hy), zb + ' + 0.2 mm'), (Y(low(zb, '0.5 mm')), zb + ' + 0.2 mm')]), JOIN, [body], 'rib below the board')
    # blocks for the bolts of the cover, slanted below, so that they print without supports
    for sg, y, w in BLOCKS:
        x = lambda e: '%s(%s + 0.5 mm - (%s))' % (sg, wx, e)
        prism(c, 'y', Y('%s - %s' % (y, w)), Y('%s + %s' % (y, w)), ('poly', [(x('0 mm'), 'st_deep'), (x('10 mm'), 'st_deep'), (x('10 mm'), 'st_deep - 9 mm'), (x('0 mm'), 'st_deep - 19 mm')]), JOIN, [body], 'block for a bolt')
    prism(c, 'z', 'st_deep - 8 mm', 'st_deep + 1 mm', [circ('%s(%s - 4.5 mm)' % (sg, wx), Y(y), 'tap_d') for sg, y, w in BLOCKS], CUT, [body], 'holes for the bolts')
    prism(c, 'y', Y(hy), Y('%s + 26 mm' % hy), [rect('(%d mm) - 1.5 mm' % x, '(%d mm) + 1.5 mm' % x, '14 mm', '30 mm') for x in (-24, -16, -8, 0, 8, 16, 24)], CUT, [body], 'air slots')
    prism(c, 'x', '-(%s + st_wall + 1 mm)' % wx, '-(%s - 1 mm)' % wx, rect(Y('3 mm'), Y('17.5 mm'), 'st_deep - 16 mm', 'st_deep - 1 mm'), CUT, [body], 'opening for the USB plug')
    single(c, 'stand')

    c = comp('Stand cover').component
    z0, z1 = 'st_deep', 'st_deep + cov_t'
    body = one(prism(c, 'x', '-(%s + st_wall)' % wx, '%s + st_wall' % wx, ('poly', [(Y(low(z0, 'st_wall')), z0), (Y(top(z0, 'st_wall')), z0), (Y(top(z1, 'st_wall')), z1), (Y(low(z1, 'st_wall')), z1)]), NEW, name='cover'), 'cover')
    for sg, y, w in PILLARS:                       # press the board forward, over a strip of foam
        prism(c, 'z', zb + ' + foam', z0, rect('%s(%s - 0.4 mm)' % (sg, hx), '%s(%s - 4.4 mm)' % (sg, hx), Y('%s - %s' % (y, w)), Y('%s + %s' % (y, w))), JOIN, [body], 'pillar')
    holes = []
    for sg, y, w in BLOCKS:
        x, yy = '%s(%s - 4.5 mm)' % (sg, wx), Y(y)
        t = one(prism(c, 'z', z0 + ' - 1 mm', z1 + ' + 0.02 mm', circ(x, yy, 'bolt_d'), NEW, name='bolt'), 'hole')
        sk, s = sketch(c, 'z', z1, [circ(x, yy, 'head_d')], 'bolt head')
        i = c.features.extrudeFeatures.createInput(sk.profiles.item(0), JOIN)
        i.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI.createByString('(head_d - bolt_d) / 2')),
                           adsk.fusion.ExtentDirections.NegativeExtentDirection if s > 0 else adsk.fusion.ExtentDirections.PositiveExtentDirection, VI.createByString('-45 deg'))
        i.participantBodies = [t]
        c.features.extrudeFeatures.add(i).name = 'bolt head'
        holes.append(t)
    combine(c, body, holes, CUT, 'bolt holes')
    mm_ = lambda v: '(%s mm)' % v
    shapes = [rect('-11 mm', '11 mm', Y('30.2 mm'), Y('39.8 mm'))]                                  # socket for the ribbon, 2 x 5 pins with collar
    shapes += [rect(mm_(x) + ' - 2 mm', mm_(x) + ' + 2 mm', Y(mm_(y) + ' - 1 mm'), Y(mm_(y) + ' + 1 mm')) for x in (-36, -22, -6, 8) for y in (-5, 19.5, 25.2)]     # ESP32, cable ties
    shapes += [rect(mm_(x) + ' - 1 mm', mm_(x) + ' + 1 mm', Y(mm_(y) + ' - 1.8 mm'), Y(mm_(y) + ' + 1.8 mm')) for x in (-22, 22) for y in (29, 41)]                  # board with the socket
    prism(c, 'z', z0 + ' - 1 mm', z1 + ' + 1 mm', shapes, CUT, [body], 'openings')
    single(c, 'cover')


build_base()
more_base()
build_lid()
more_lid()
build_centre()
more_holder()
build_label()
build_lock()
build_stand()
