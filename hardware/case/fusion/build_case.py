"""MarVin2 desk case for LED tile rev 2.3 and ESP carrier rev 2.1.
Run inside Fusion with the board STEP files imported, see rebuild.py.

Two printed parts:
- front shell: front, sides, top and floor in one piece, printed face down. A tongue at the
  back of the floor carries the USB module.
- back part: a flat plate with a hood over the USB module and the capacitor, printed with its
  inner side down.
The capacitor for the clock chip lies flat in a seat in the floor, beside the USB module.
The LEDs touch the front: each one has its own window of clear plastic with walls around it.
The bolts cut their own threads in the plastic, without drilling or tapping. The front shell has four
posts with 2.6 mm holes. They reach through the 6.5 mm wide slots of the LED tile, and four bolts
M3 x 5 from behind press carrier, spacers and LED tile onto the front. Both boards may be 10 % thinner
or thicker than 1.6 mm.
Two countersunk bolts M3 x 8 from below go through the floor and the two holes of the USB module into
the same kind of holes in the back part. They hold both. At the top the back part clicks in.

With VERSION = 'nuts' (see rebuild.py) it fits LED tile rev 2.2 with 3.2 mm holes: six countersunk bolts
M3 x 8 and six nuts. Four hang by their heads in slots in the front shell, their nuts sit behind the
carrier; two go from below into nuts in the corners of the foot, and the USB module only lies in its rails."""
THREADS = globals().get('VERSION', 'threads') == 'threads'

# Places on the boards, seen from the front, x right, y up, in mm
HO = [('12.8 mm', '3.1 mm'), ('80.3 mm', '3.1 mm'), ('12.8 mm', '-36.2 mm'), ('80.3 mm', '-36.2 mm')]
KEY = ['-', '-', '+', '-']                                  # side of each hole where the bolt head goes into its slot
BUTTONS = [('RST', 67.7, -9.0), ('FLASH', 67.7, -17.0)]
POWER_LED = (7.1, -5.6)
LDR = (69.6, -3.0)                                          # x and z: it lies in its cut-out and looks up
# The STEP file shows an ESP-12E. The metal shield of the ESPC3-12 is bigger: about x 35.6 to 50.5,
# y -15.9 to 0.7. The pocket takes the whole module up to where its flat antenna part begins.
ESP_POCKET = (34.4, 51.4, -17.1, 3.0)
DIODE = (18, 25, -38, -34)                                  # D1, up to 2.4 mm
CAP_PADS = [('-', 'plus', 58.5, -36.9), ('+', 'minus', 75.0, -36.9)]   # J8 and J9: left and right of the capacitor

PARAMS = [
    # what you may want to change
    ('tilt', '10 deg', 'deg', 'clock leans back by this angle'),
    ('wall', '1.6 mm', 'mm', 'walls, floor and back plate'),
    ('clr', '0.4 mm', 'mm', 'gap between LED tile and side walls'),
    ('fit', '0.2 mm', 'mm', 'gap between the two printed parts'),
    ('layer', '0.2 mm', 'mm', 'print layer height'),
    ('n_col', '2', '', 'coloured front layers'),
    ('n_clear', '1', '', 'clear layers behind them, in one piece; clear windows between the light walls follow'),
    ('grid_w', '0.8 mm', 'mm', 'light wall width'),
    ('r_out', '4 mm', 'mm', 'outer corner radius'),
    ('foot_min', '24 mm', 'mm', 'smallest foot depth, for a stable stand'),
    # USB module rev 1.0, see usb_module.py
    ('usb_len', '26.5 mm', 'mm', 'USB module board length'),
    ('usb_w', '22 mm', 'mm', 'USB module board width'),
    ('usb_t', '1.6 mm', 'mm', 'USB module board thickness'),
    ('usb_over', '1 mm', 'mm', 'USB-C socket past the board edge'),
    ('usb_hx', '8.1 mm', 'mm', 'its two M3 holes, from the middle to the left and right'),
    ('usb_hb', '3 mm', 'mm', 'its two M3 holes, from the edge with the socket'),
    ('usb_parts', '2.1 mm', 'mm', 'chip below the edge of the carrier, 2.0 mm, with its solder'),
    ('usb_gap', '1 mm', 'mm', 'room for solder under the module'),
    ('usb_wire', '1.2 mm', 'mm', 'room for a wire between that chip and the edge of the carrier'),
    ('usb_back', '1 mm', 'mm', 'wall behind the USB module board; a thicker one makes the case deeper'),
    ('usb_cx', 'tile_r / 2', 'mm', 'USB-C position, left to right'),
    ('shell_w', '9 mm', 'mm', 'USB-C shell'),
    ('shell_h', '3.2 mm', 'mm', 'USB-C shell'),
    ('plug_w', '12.4 mm', 'mm', 'plug body'),
    ('plug_h', '7 mm', 'mm', 'plug body'),
    ('plug_l', '25 mm', 'mm', 'plug body length'),
    # capacitor CDA CE5R5105HF-ZJ (datasheet)
    ('cap_d', '19.5 mm', 'mm', 'capacitor: 19.0 +/- 0.5 mm across'),
    ('cap_h', '6.5 mm', 'mm', 'capacitor: 6.0 mm high, with reserve'),
    ('cap_leg', '12 mm', 'mm', 'middle of the capacitor to the end of a leg with its wire'),
    ('cap_deep', '0.6 mm', 'mm', 'depth of its seat in the floor'),
    # bolts and nuts, all M3
    ('bolt_l', '8 mm', 'mm', '%s: M3 x 8, countersunk, DIN 7991' % ('bolts in the foot' if THREADS else 'all bolts')),
] + ([
    ('tap_d', '2.6 mm', 'mm', 'holes for the M3 bolts, which cut their own thread; the size comes from the thread test'),
    ('post_d', '6 mm', 'mm', 'posts on the front shell for the board bolts'),
    ('ring_d', '9 mm', 'mm', 'spacers around the posts, outside'),
    ('post_end', '0.4 mm - spacer', 'mm', 'end of the posts, 0.4 mm in front of the carrier'),
    ('bolt_b', '5 mm', 'mm', 'board bolts: M3 x 5, cap head, DIN 912; longer ones can reach the front'),
    ('head_h', '3 mm', 'mm', 'their heads'),
    ('bolt_free', 'z_face - cover_s - (pcb - 1.8 * pcb - spacer + 0.05 mm + bolt_b + 0.24 mm)', 'mm', 'left below the board bolts in the worst case: both boards 10 % thinner, longest bolt'),
    ('bolt_grip', 'pcb - 2.2 * pcb - spacer - 0.05 mm + bolt_b - 0.24 mm - post_end - 0.4 mm', 'mm', 'thread that holds them in the worst case: both boards 10 % thicker, shortest bolt'),
] if THREADS else [
    ('head_d', '6 mm', 'mm', 'bolt heads, at most'),
    ('key', '6 mm', 'mm', 'from the hole for the bolt head to its place'),
    ('nut_af', '5.5 mm', 'mm', 'nuts DIN 934, across the flats'),
    ('nut_h', '2.4 mm', 'mm', 'nuts DIN 934, height'),
    ('nut_fit', '0.2 mm', 'mm', 'play of the nuts in the foot'),
    ('z_bh', 'z_face - cover_s - 0.24 mm', 'mm', 'flat side of the bolt heads, when the nuts are tight'),
    ('h_nut', 'wall + 2 mm', 'mm', 'nuts in the foot, underside above the desk'),
]) + [
    # given by the boards
    ('led_h', '0.8 mm', 'mm', 'LED height (LCSC)'),
    ('pcb', '1.6 mm', 'mm', 'board thickness'),
    ('gap', '1.5 mm', 'mm', 'between tile and carrier'),
    ('spacer', '1.4 mm', 'mm', 'printed spacers, 7 whole layers; the boards then sit 0.1 mm closer than drawn'),
    ('pitch', '3.5 mm', 'mm', 'LED pitch'),
    ('tile_r', '85.75 mm', 'mm', 'LED tile width'),
    ('tile_t', '6.1 mm', 'mm', 'top edge of both boards'),
    ('tile_b', '39.5 mm', 'mm', 'lower edge of both boards, below zero'),
    ('top_over', '1.4 mm', 'mm', 'ESP module above the top edge of the boards'),
    ('front_parts', '1.4 mm', 'mm', 'tallest part on the front of the tile'),
    ('back_parts', '2.3 mm', 'mm', 'room for the parts on the carrier; the ESP module, D1 and the nuts get pockets'),
    ('esp_h', '3.2 mm', 'mm', 'ESP module height'),
    ('cover', '0.6 mm', 'mm', 'front thickness over the parts below the matrix'),
    ('led_air', '0 mm', 'mm', 'air between the LEDs and the front; whole layers only'),
    ('cover_s', '0.6 mm' if THREADS else '0.4 mm', 'mm', 'front thickness over the %s' % ('holes for the bolts' if THREADS else 'bolt heads')),
    ('base_front', '1.2 mm', 'mm', 'front thickness in front of the USB module'),
    # follows from the rest
    ('led_face', 'front_parts - led_h + 0.2 mm + cover', 'mm', 'LED tops to outer face'),
    ('skin', '(n_col + n_clear) * layer', 'mm', 'front thickness over the LEDs'),
    ('z_led', 'pcb + led_h', 'mm', 'LED tops'),
    ('z_face', 'z_led + led_face', 'mm', 'outer front face'),
    ('z_bf', 'z_face - base_front', 'mm', 'inner face in front of the USB module'),
    ('z_cb', '-(gap + pcb)', 'mm', 'carrier, side with the parts'),
    ('z_bi', 'z_cb - back_parts - 0.3 mm', 'mm', 'back plate, inside'),
    ('z_bo', 'z_bi - wall', 'mm', 'back plate, outside'),
    ('thick', 'z_face - z_bo', 'mm', 'thickness of the display part'),
    ('h_mod', 'wall + usb_gap', 'mm', 'USB module board, underside above the desk'),
    ('h_modt', 'h_mod + usb_t', 'mm', 'USB module board, top side above the desk'),
    ('h_port', 'h_modt + shell_h / 2', 'mm', 'USB-C centre above the desk'),
    ('cap_top', 'wall - cap_deep + cap_h', 'mm', 'capacitor, top side above the desk'),
    ('h_ri', '(h_modt + shell_h + 0.5 mm + cap_top + abs(h_modt + shell_h + 0.1 mm - cap_top)) / 2', 'mm', 'foot, inside height'),
    ('h_ro', 'h_ri + wall', 'mm', 'foot, outside height'),
    ('h0', '-tile_b * cos(tilt) + z_cb * sin(tilt) - (h_modt + usb_parts + usb_wire + 0.1 mm)', 'mm', 'desk height in the clock frame'),
    ('f0', '(z_face - h0 * sin(tilt)) / cos(tilt)', 'mm', 'front lower edge in the clock frame'),
    ('usb_out', '(usb_over + usb_back + 0.2 mm + abs(usb_over - usb_back - 0.2 mm)) / 2', 'mm', 'board edge to outside of the foot'),
    ('d_usb', 'h_modt * tan(tilt) + base_front / cos(tilt) + 0.2 mm + usb_len + usb_out', 'mm', 'depth the USB module needs'),
    ('cap_x', 'usb_cx + hw_mod + 1.4 mm + cap_leg', 'mm', 'capacitor, left to right'),
    ('cap_b', 'f0 + (cap_top + h0 - (z_cb - 0.3 mm) * sin(tilt)) * tan(tilt) - (z_cb - 0.3 mm) * cos(tilt) + cap_d / 2 + 0.2 mm', 'mm', 'capacitor, just behind the carrier'),
    ('d_cap', 'cap_b + cap_d / 2 + 0.35 mm + 1.2 mm', 'mm', 'depth the capacitor needs'),
    ('d_min', '(d_cap + foot_min + abs(d_cap - foot_min)) / 2', 'mm', ''),
    ('depth', '(d_usb + d_min + abs(d_usb - d_min)) / 2', 'mm', 'depth of the case on the desk'),
    ('b_modr', 'depth - usb_out', 'mm', 'USB module board, rear edge'),
    ('b_mouth', 'b_modr + usb_over', 'mm', 'USB-C opening'),
    ('b_modf', 'b_modr - usb_len', 'mm', 'USB module board, front edge'),
    ('b_scr', 'b_modr - usb_hb' if THREADS else 'depth - 4.4 mm', 'mm', 'bolts in the foot'),
    ('scr_r', 'usb_cx + usb_hx' if THREADS else 'cap_x + 11.5 mm', 'mm', 'right bolt'),
    ('scr_l', 'tile_r - scr_r', 'mm', 'left bolt'),
    ('foot_r', 'cap_x + cap_leg + 0.2 mm + wall' if THREADS else 'scr_r + 4.2 mm', 'mm', 'right side of the foot'),
    ('foot_l', 'tile_r - foot_r', 'mm', 'left side of the foot'),
    ('b_rail', 'f0 - (z_bi + 0.3 mm - (h_mod + h0) * sin(tilt)) / cos(tilt)', 'mm', 'rails end in front of the back plate'),
    ('hw_mod', 'usb_w / 2 + 0.25 mm', 'mm', 'half width of the USB module bay'),
    ('x_li', '-clr', 'mm', ''), ('x_ri', 'tile_r + clr', 'mm', ''),
    ('x_lo', 'x_li - wall', 'mm', ''), ('x_ro', 'x_ri + wall', 'mm', ''),
    ('y_ti', 'tile_t + top_over + 0.3 mm', 'mm', ''), ('y_to', 'y_ti + wall', 'mm', ''),
    ('cell_l', '(pitch * sqrt(2) - grid_w) / 2', 'mm', 'half length of a light cell'),
    ('cell_s', '(pitch / sqrt(2) - grid_w) / 2', 'mm', 'half width of a light cell'),
]
_todo = list(PARAMS)
while _todo:                       # an expression may use a parameter that comes later
    _left = []
    for q in _todo:
        try:
            param(*q)
        except RuntimeError:
            _left.append(q)
    if len(_left) == len(_todo):
        raise RuntimeError('parameters: ' + ', '.join(q[0] for q in _left))
    _todo = _left
if THREADS and (ev('bolt_free') < .02 or ev('bolt_grip') < .15):
    raise RuntimeError('board bolts: %.2f mm left below them, %.2f mm of thread' % (ev('bolt_free') * 10, ev('bolt_grip') * 10))

# desk position (h, b) in clock coordinates; the height of a desk height h at a given z
Y = lambda h, b: '((%s) + h0) * cos(tilt) - (f0 - (%s)) * sin(tilt)' % (h, b)
Z = lambda h, b: '((%s) + h0) * sin(tilt) + (f0 - (%s)) * cos(tilt)' % (h, b)
YH = lambda h, z: '((%s) + h0 - (%s) * sin(tilt)) / cos(tilt)' % (h, z)
zero = '0 mm'
mm = lambda v: '%g mm' % v
X = lambda s, d: 'usb_cx %s (%s)' % (s, d)
SIDES = (('left', '-'), ('right', '+'))


def along(x0, x1):
    """Edges that run from front to back on one of two side planes."""
    a, b = ev(x0), ev(x1)
    return lambda p, q, e: min(abs(p.x - a), abs(p.x - b)) < 1e-5 and abs(p.x - q.x) < 1e-6 and \
        abs(p.y - q.y) < .6 and abs(p.z - q.z) > .1


def desk_edges(body, fn):
    """Edges picked by their ends in desk axes: fn((x, h, b), (x, h, b)), in cm, x from the USB centre."""
    t, h_, f_, x_ = design.userParameters.itemByName('tilt').value, ev('h0'), ev('f0'), ev('usb_cx')
    k = lambda p: (p.x - x_, p.y * math.cos(t) + p.z * math.sin(t) - h_, f_ + p.y * math.sin(t) - p.z * math.cos(t))
    return edges_where(body, lambda p, q, e: fn(k(p), k(q)))


near = lambda v, ex: abs(v - ev(ex)) < 1e-5
foot_side = lambda p: near(p[0], 'foot_l - usb_cx') or near(p[0], 'foot_r - usb_cx')
HH = lambda y, z: '(%s) * cos(tilt) + (%s) * sin(tilt) - h0' % (y, z)
BB = lambda y, z: 'f0 + (%s) * sin(tilt) - (%s) * cos(tilt)' % (y, z)


def label(c, body, text, x, y, size, at, deep):
    """Engraves text on the back plate, readable from behind. It starts at x and runs towards
    smaller x, centred on y. Sizes in mm."""
    p, s = plane_at(c, 'z', at)
    sk = c.sketches.add(p)
    pt = lambda a, b_: sk.modelToSketchSpace(adsk.core.Point3D.create(a / 10, b_ / 10, ev(at)))
    t = sk.sketchTexts.createInput2(text, size / 10)
    t.isHorizontalFlip = sk.xDirection.crossProduct(sk.yDirection).z > 0      # seen from behind
    t.textStyle = adsk.fusion.TextStyles.TextStyleBold
    t.setAsMultiLine(pt(x, y - size * .75), pt(x - size * 6, y + size * .75), adsk.core.HorizontalAlignments.RightHorizontalAlignment
                     if t.isHorizontalFlip else adsk.core.HorizontalAlignments.LeftHorizontalAlignment, adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
    tx = sk.sketchTexts.add(t)
    i = c.features.extrudeFeatures.createInput(tx, CUT)
    i.setDistanceExtent(False, VI.createByReal(deep / 10 * s))
    i.participantBodies = [body]
    c.features.extrudeFeatures.add(i).name = 'label ' + text
    sk.isLightBulbOn = False


def hexa(a, b_, af, flats='a'):
    """Hexagon around (a, b), af across the flats; two flats run along the axis a or b."""
    w, r = '(%s) / 2' % af, '(%s) / (2 * cos(30 deg))' % af
    q = [(r, None, 1, 0), (r + ' / 2', w, 1, 1), (r + ' / 2', w, -1, 1), (r, None, -1, 0), (r + ' / 2', w, -1, -1), (r + ' / 2', w, 1, -1)]
    at = lambda m, d, k: m if not k else '%s %s %s' % (m, '+' if k > 0 else '-', d)
    return ('poly', [(at(a, u, i), at(b_, v, k)) if flats == 'a' else (at(a, v, k), at(b_, u, i)) for u, v, i, k in q])


# ---------- USB module, and stand-ins for plug, bolts and nuts, light sensor ----------
c = place_module(Y('h_mod', 'b_modf'), Z('h_mod', 'b_modf'))
q = [b for b in c.bRepBodies if b.name == 'board'][0].orientedMinimumBoundingBox
if max(abs(a - ev(b)) for a, b in zip(sorted((q.length, q.width, q.height)), ('usb_t', 'usb_w', 'usb_len'))) > 1e-3:
    raise RuntimeError('the USB module has another size than usb_len, usb_w and usb_t')

o = comp('USB plug'); c = o.component
prism(c, 'b', 'b_mouth + 0.3 mm', 'b_mouth + plug_l', rect(X('-', 'plug_w/2'), X('+', 'plug_w/2'), 'h_port - plug_h/2', 'h_port + plug_h/2'), NEW, name='plug')
prism(c, 'b', 'b_mouth + plug_l', 'b_mouth + plug_l + 30 mm', circ('usb_cx', 'h_port', '3.6 mm'), NEW, name='cable')

FOOT = ('scr_l', 'scr_r')


def bolts(name, axis, at, way, pts):
    """Countersunk bolts M3 x 8. at: flat side of the head, way: '+' or '-', where the thread points."""
    c = comp(name).component
    z = lambda d: '%s %s (%s)' % (at, way, d)
    prism(c, axis, at, z('1.65 mm'), [circ(u, v, '5.9 mm') for u, v in pts], NEW, name='heads')
    v = _axis(axis)[0]
    rims = [e for q in c.bRepBodies for e in q.edges if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType]
    far = (max if way == '+' else min)(_dot(e.geometry.center, v) for e in rims)
    col = adsk.core.ObjectCollection.create()
    for e in rims:
        if abs(_dot(e.geometry.center, v) - far) < .01:
            col.add(e)
    chamfer(c, col, '1.45 mm')
    prism(c, axis, z('1 mm'), z('bolt_l'), [circ(u, v, '2.95 mm') for u, v in pts], JOIN, list(c.bRepBodies), 'threads')
    prism(c, axis, z('-0.1 mm'), z('1 mm'), [hexa(u, v, '2 mm') for u, v in pts], CUT, list(c.bRepBodies), 'hex sockets')


def thread(c, dia):
    """Marks round faces of this diameter as M3 threads, for the eye only."""
    T = c.features.threadFeatures
    info = T.createThreadInfo(False, 'ISO Metric profile', 'M3x0.5', '6g')
    for q in list(c.bRepBodies):
        col = adsk.core.ObjectCollection.create()
        for f in q.faces:
            if f.geometry.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType and abs(f.geometry.radius - ev(dia) / 2) < 1e-5:
                col.add(f)
        if col.count:
            i = T.createInput(col, info)
            i.isModeled, i.isFullLength = False, True
            T.add(i).name = 'M3'


if THREADS:
    c = comp('Bolts M3 x 5 (boards)').component
    prism(c, 'z', 'z_cb - 0.01 mm', 'z_cb - head_h', [circ(x, y, '5.5 mm') for x, y in HO], NEW, name='cap heads')
    prism(c, 'z', 'z_cb - 1 mm', 'z_cb + bolt_b', [circ(x, y, '2.95 mm') for x, y in HO], JOIN, list(c.bRepBodies), 'threads')
    prism(c, 'z', 'z_cb - head_h - 0.1 mm', 'z_cb - head_h + 1.3 mm', [hexa(x, y, '2.5 mm') for x, y in HO], CUT, list(c.bRepBodies), 'hex sockets')
    thread(c, '2.95 mm')
    bolts('Bolts M3 x 8 (cover)', 'h', '0.02 mm', '+', [(x, 'b_scr') for x in FOOT])
    thread([q for q in root.occurrences if q.component.name == 'Bolts M3 x 8 (cover)'][0].component, '2.95 mm')
else:
    bolts('Bolts M3 x 8 (boards)', 'z', 'z_bh', '-', HO)
    o = comp('Nuts M3 (boards)'); c = o.component
    prism(c, 'z', 'z_cb - 0.01 mm', 'z_cb - nut_h', [q for x, y in HO for q in (hexa(x, y, 'nut_af'), circ(x, y, '3 mm'))], NEW, name='nuts', ring=True)
    bolts('Bolts M3 x 8 (cover)', 'h', '0.02 mm', '+', [(x, 'b_scr') for x in FOOT])
    o = comp('Nuts M3 (cover)'); c = o.component
    prism(c, 'h', 'h_nut', 'h_nut + nut_h', [q for x in FOOT for q in (hexa(x, 'b_scr', 'nut_af', 'b'), circ(x, 'b_scr', '3 mm'))], NEW, name='nuts', ring=True)

o = comp('Parts without a 3D model (assumed)'); c = o.component
prism(c, 'z', 'z_cb - 0.01 mm', 'z_cb - 1.5 mm', rect('34.4 mm', '51.4 mm', '-37.8 mm', '-36 mm'), NEW, name='solder joints of the USB wires')
prism(c, 'z', '-0.1 mm', 'z_cb - 2 mm', rect('3 mm', '12.4 mm', '-31 mm', '-27.6 mm'), NEW, name='wires between the boards')
prism(c, 'z', 'z_cb - 0.01 mm', 'z_cb - 2 mm', rect('2.6 mm', '13 mm', '-27.3 mm', '-23 mm'), NEW, name='wires on the carrier')
prism(c, 'z', 'z_cb - 0.9 mm', 'z_cb - esp_h - 0.1 mm', rect('35.3 mm', '50.8 mm', '-16.2 mm', '1 mm'), NEW, name='shield of the ESPC3-12, with tolerance')
prism(c, 'y', '5.2 mm', '7.3 mm', rect(mm(LDR[0] - 2.55), mm(LDR[0] + 2.55), mm(LDR[1] - 2.15), mm(LDR[1] + 2.15)), NEW, name='light sensor')

o = comp('Capacitor 1 F and its wires (assumed)'); c = o.component


def named(name, *a):
    prism(c, *a, NEW, name=name).bodies.item(0).name = name


named('capacitor', 'h', 'wall - cap_deep', 'cap_top', circ('cap_x', 'cap_b', 'cap_d'))
for s, n, x, y in CAP_PADS:
    wb, wx = BB(mm(y), 'z_cb - 1.2 mm'), 'cap_x %s 11.1 mm' % s          # the wire goes down behind the carrier, then back along the capacitor
    named(n + ' leg', 'h', 'wall - cap_deep + 0.1 mm', 'cap_top - 0.3 mm', rect('cap_x %s (cap_d / 2 + 0.05 mm)' % s, 'cap_x %s 10.8 mm' % s, 'cap_b - 0.5 mm', 'cap_b + 0.5 mm'))
    named(n + ' wire on its pad', 'z', 'z_cb - 0.01 mm', 'z_cb - 1.4 mm', rect(mm(x - .85), mm(x + .85), mm(y - 1.3), mm(y + 1.3)))
    named(n + ' wire down', 'h', '3.9 mm', HH(mm(y), 'z_cb - 1.2 mm'), circ(mm(x), wb, '1.2 mm'))
    named(n + ' wire sideways', 'x', mm(x), wx, circ(Y('4.5 mm', wb), Z('4.5 mm', wb), '1.2 mm'))
    named(n + ' wire back', 'b', wb, 'cap_b + 0.5 mm', circ(wx, '4.5 mm', '1.2 mm'))

# ---------- spacers between the boards, printed ----------
o = comp('Spacers'); c = o.component
prism(c, 'z', '-(gap - spacer) / 2', '-(gap + spacer) / 2', [q for x, y in HO for q in ((circ(x, y, 'ring_d'), circ(x, y, 'post_d + 0.4 mm')) if THREADS else (circ(x, y, '6.2 mm'), circ(x, y, '3.3 mm')))], NEW, name='spacers', ring=True)

# ---------- front shell ----------
o = comp('Front shell'); c = o.component
prism(c, 'x', 'x_lo', 'x_ro', ('poly', [
    ('y_to', 'z_face'), ('y_to', 'z_bo'), (YH(zero, 'z_bo'), 'z_bo'), (YH(zero, 'z_face'), 'z_face')]), NEW, name='outside')
body = c.bRepBodies.item(0); body.name = 'Front shell'
fillet(c, edges_where(body, along('x_lo', 'x_ro')), 'r_out')
zf = ev('z_face')
chamfer(c, edges_where(body, lambda p, q, e: abs(p.z - zf) < 1e-6 and abs(q.z - zf) < 1e-6), '0.8 mm')
prism(c, 'x', 'x_li', 'x_ri', ('poly', [
    ('y_ti', 'pcb'), ('y_ti', 'z_bo - 1 mm'), (YH('wall', 'z_bo - 1 mm'), 'z_bo - 1 mm'), (YH('wall', 'z_bf'), 'z_bf'),
    ('-tile_b - 0.4 mm', 'z_bf'), ('-tile_b - 0.4 mm', 'pcb')]), CUT, [body], 'inside')
fillet(c, edges_where(body, along('x_li', 'x_ri')), 'r_out - wall')
prism(c, 'z', 'pcb', 'z_led + led_air', rect('0.2 mm', '85.55 mm', '-29.15 mm', '-0.3 mm'), CUT, [body], 'LED pocket')
prism(c, 'z', 'pcb', 'z_face - cover', rect('1 mm', '84.75 mm', '-tile_b - 0.4 mm', '-29.75 mm'), CUT, [body], 'parts pocket')
# the strip between the two pockets stays clear of the solder pads of C2 and C4
prism(c, 'z', 'pcb', 'pcb + 0.4 mm', rect('0.2 mm', '85.55 mm', '-29.85 mm', '-29.05 mm'), CUT, [body], 'room over the solder pads')
cx, cy = '2.625 mm', '-2.562 mm'
u = lambda a, b: '(%s cell_l %s cell_s) * cos(45 deg)' % (a, b)
CELL = ('poly', [
    ('%s + %s' % (cx, u('', '+')), '%s + %s' % (cy, u('-', '+'))),
    ('%s + %s' % (cx, u('', '-')), '%s + %s' % (cy, u('-', '-'))),
    ('%s + %s' % (cx, u('-', '-')), '%s + %s' % (cy, u('', '-'))),
    ('%s + %s' % (cx, u('-', '+')), '%s + %s' % (cy, u('', '+')))])
f = prism(c, 'z', 'z_led + led_air', 'z_face - skin', CELL, CUT, [body], 'light cell')
col = adsk.core.ObjectCollection.create(); col.add(f)
pi = c.features.rectangularPatternFeatures.createInput(col, c.xConstructionAxis, VI.createByString('24'),
    VI.createByString('pitch'), adsk.fusion.PatternDistanceType.SpacingPatternDistanceType)
pi.setDirectionTwo(c.yConstructionAxis, VI.createByString('8'), VI.createByString('-pitch'))
pi.patternComputeOption = adsk.fusion.PatternComputeOptions.IdenticalPatternCompute
c.features.rectangularPatternFeatures.add(pi).name = 'light cells 24 x 8'
if THREADS:
    # Posts for the board bolts. They reach through the LED tile and end 0.4 mm in front of the carrier,
    # so the bolts press on carrier, spacers and tile and not on the posts.
    prism(c, 'z', 'z_face - cover', 'pcb', [circ(x, y, '10 mm') for x, y in HO[2:]], JOIN, [body], 'tile pads')
    prism(c, 'z', 'pcb + 0.4 mm', 'post_end', [circ(x, y, 'post_d') for x, y in HO], JOIN, [body], 'posts')
    prism(c, 'z', 'post_end - 0.5 mm', 'z_face - cover_s', [circ(x, y, 'tap_d') for x, y in HO], CUT, [body], 'holes for the bolts')
    prism(c, 'z', 'z_face - cover_s - 0.4 mm', 'z_face - cover_s', [circ(x, y, '3.2 mm') for x, y in HO], CUT, [body], 'free space below the bolts')
    zp, rt = ev('post_end'), ev('tap_d') / 2
    chamfer(c, edges_where(body, lambda p, q, e: abs(p.z - zp) < 1e-5 and e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType and abs(e.geometry.radius - rt) < 1e-5), '0.4 mm')
    # The tile has no board to the right of the upper right post. This block keeps the spacer from tipping
    # over there. It ends 0.2 mm in front of the back of the tile, so the spacer still presses on the tile.
    prism(c, 'z', 'pcb + 0.1 mm', '0.2 mm', rect('83.6 mm', 'x_ri + 0.1 mm', '1 mm', 'y_ti + 0.1 mm'), JOIN, [body], 'support for the upper right spacer')
else:
    # Slots for the bolt heads. A head goes in through the round hole and slides to its place. There
    # the slot has the shape of the head, so the bolt can't come out to the back.
    zs, w1, w0 = 'z_face - cover_s', '(head_d / 2 + 0.2 mm)', '1.7 mm'
    for k, ((x, y), sg) in enumerate(zip(HO, KEY)):
        in_, end = '%s %s key' % (x, sg), '%s %s (head_d / 2 + 0.2 mm)' % (x, '+' if sg == '-' else '-')
        if k > 1:
            prism(c, 'z', 'z_face - cover', 'pcb', [rect(*(sorted((in_ + ' %s 4.5 mm' % sg, end + ' %s 1.35 mm' % ('+' if sg == '-' else '-')), key=ev)), y + ' - 4.5 mm', y + ' + 4.5 mm')], JOIN, [body], 'tile pad %d' % k)
        Q = lambda d, z: ('%s %s' % (y, d), z)
        prism(c, 'x', end, in_, ('poly', [Q('- ' + w1, zs), Q('+ ' + w1, zs), Q('+ ' + w1, zs + ' - 0.2 mm'), Q('+ ' + w0, '%s - 0.2 mm - %s + %s' % (zs, w1, w0)), Q('+ ' + w0, 'pcb - 0.3 mm'),
              Q('- ' + w0, 'pcb - 0.3 mm'), Q('- ' + w0, '%s - 0.2 mm - %s + %s' % (zs, w1, w0)), Q('- ' + w1, zs + ' - 0.2 mm')]), CUT, [body], 'bolt slot %d' % (k + 1))
        # the upper two sit 0.5 mm higher, away from the LEDs, so no light gets into them
        prism(c, 'z', 'pcb - 0.3 mm', zs, circ(in_, y + ('' if k > 1 else ' + 0.5 mm'), 'head_d + 0.6 mm'), CUT, [body], 'way in for bolt %d' % (k + 1))
# closes the recess in the top edge of the tile, so no LED light gets to the back
prism(c, 'z', 'pcb + 0.1 mm', '-0.2 mm', rect('21.35 mm', '64.45 mm', '0.45 mm', '1.65 mm'), JOIN, [body], 'light seal')
# Fillers between the zig-zag edges of the tile and the side walls, 0.5 mm away from the tile:
# they keep LED light away from the light sensor and the slots in the back.
FILL = [[(-.6, .3), (.98, .3), (.98, 0), (-.4, -1.38), (-.6, -1.38)],
        [(-.6, -26.5), (-.4, -26.5), (1.75, -28.65), (1.75, -30), (-.6, -30)],
        [(86.35, .3), (84.4, .3), (84.4, -1.38), (86.15, -3.13), (86.35, -3.13)]]
FILL += [[(-.6, y + 1.44), (-.4, y + 1.44), (1.04, y), (-.4, y - 1.44), (-.6, y - 1.44)] for y in [-3.44 - 3.5 * k for k in range(7)]]
FILL += [[(86.35, y + 1.44), (86.15, y + 1.44), (84.71, y), (86.15, y - 1.44), (86.35, y - 1.44)] for y in [-5.19 - 3.5 * k for k in range(7)]]
prism(c, 'z', 'z_led + led_air', zero, [('poly', [(mm(a), mm(b_)) for a, b_ in q]) for q in FILL], JOIN, [body], 'light fillers')
# floor and tongue for the USB module
prism(c, 'h', zero, 'wall', rect('foot_l', 'foot_r', '6 mm', 'depth'), JOIN, [body], 'tongue')
fillet(c, desk_edges(body, lambda p, q: near(p[2], 'depth') and near(q[2], 'depth') and foot_side(p) and foot_side(q) and abs(p[1] - q[1]) > .05), '3 mm')
for n, s in SIDES:
    prism(c, 'h', 'wall - 0.5 mm', 'h_mod', rect(X(s, 'hw_mod - 1.45 mm'), X(s, 'hw_mod - 0.05 mm'), 'b_modf + 5 mm', 'b_modr'), JOIN, [body], 'module support ' + n)   # not under its soldered pins
    prism(c, 'b', '1.5 mm', 'b_rail', rect(X(s, 'hw_mod'), X(s, 'hw_mod + 1.6 mm'), 'wall - 0.5 mm', 'h_modt + 1.4 mm'), JOIN, [body], 'rail ' + n)
    prism(c, 'b', '1.5 mm', 'b_rail', rect(X(s, 'hw_mod - 1.25 mm'), X(s, 'hw_mod + 0.1 mm'), 'h_modt + 0.2 mm', 'h_modt + 1.4 mm'), JOIN, [body], 'rail lip ' + n)
    prism(c, 'b', '1.5 mm', 'b_modf - 0.2 mm', rect(X(s, 'hw_mod - 3 mm'), X(s, 'hw_mod + 0.1 mm'), 'wall - 0.5 mm', 'h_modt + 1.4 mm'), JOIN, [body], 'rail stop ' + n)
    if THREADS:                          # sloped in front, so that it prints without supports
        q = [(Y(h, d), Z(h, d)) for h, d in (('h_mod', 'b_scr - 3 mm'), ('h_mod', 'b_modr'), ('wall - 0.5 mm', 'b_modr'), ('wall - 0.5 mm', 'b_scr - 3 mm - 1.5 * (usb_gap + 0.5 mm)'))]
        prism(c, 'x', X(s, 'usb_hx - 2.8 mm'), X(s, 'hw_mod - 0.05 mm'), ('poly', q), JOIN, [body], 'pad below the bolt hole ' + n)
# seat for the capacitor, with room for its two legs
prism(c, 'h', 'wall - cap_deep', 'wall + 1 mm', [circ('cap_x', 'cap_b', 'cap_d + 0.4 mm'), rect('cap_x - cap_leg', 'cap_x + cap_leg', 'cap_b - 2.5 mm', 'cap_b + 2.5 mm')], CUT, [body], 'seat for the capacitor')
prism(c, 'h', '-1 mm', 'wall + 1.5 mm', [circ(x, 'b_scr', '3.4 mm') for x in FOOT], CUT, [body], 'bolt holes')
hd = [e for e in body.edges if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType and abs(e.geometry.radius - .17) < 1e-6]
low = min(e.geometry.center.y for e in hd)
col = adsk.core.ObjectCollection.create()
for e in hd:
    if e.geometry.center.y < low + .05:
        col.add(e)
chamfer(c, col, '1.5 mm')
# The back part slides in along the desk, over the USB module, and clicks under the top wall:
# a small ridge here, a matching groove in the edge of the back plate.
CLICK = [(8, 28), (54, 64), (75, 80)]          # not above the ESP module and the light sensor
P = lambda dy, dz: ('y_ti + (%g mm)' % dy, 'z_bi + (%g mm)' % dz)
for n, (a, b) in enumerate(CLICK):
    prism(c, 'x', mm(a), mm(b), ('poly', [P(.2, -.15), P(-.45, -.75), P(-.45, -.85), P(.2, -1.45)]), JOIN, [body], 'click ridge %d' % (n + 1))
prism(c, 'x', 'x_li + 3 mm', 'x_ri - 3 mm', ('poly', [P(-.2, -1.8), P(.4, -1.8), P(.4, -1.6), P(-.2, -1)]), CUT, [body], 'lead-in')
prism(c, 'y', 'y_ti - 0.5 mm', 'y_to + 1 mm', circ(mm(LDR[0]), mm(LDR[1]), '4.4 mm'), CUT, [body], 'light sensor hole')
# The clear part: a thin layer behind the coloured ones and a window in every light cell, down to the LEDs.
win = rect('0.5 mm', '85.25 mm', '-29.2 mm', '-0.45 mm')
za, zb = 'z_face - n_col * layer', 'z_face - skin'
prism(c, 'z', za, zb, win, CUT, [body], 'room for transparent layers')
clr_ = prism(c, 'z', za, zb, win, NEW, name='transparent layers').bodies.item(0)
prism(c, 'z', zb, 'z_led + led_air', rect('0.2 mm', '85.55 mm', '-29.4 mm', '-0.3 mm'), JOIN, [clr_], 'clear windows')
i = c.features.combineFeatures.createInput(clr_, adsk.core.ObjectCollection.createWithArray([body]))      # what the light walls leave free
i.operation, i.isKeepToolBodies = CUT, True
c.features.combineFeatures.add(i).name = 'minus the light walls'
for q in c.bRepBodies:
    if q.name != 'Front shell':
        q.name = 'transparent layers'

# ---------- back part ----------
o = comp('Back part'); c = o.component
FLOOR = 'wall + 0.25 mm'
prism(c, 'x', 'x_li + fit', 'x_ri - fit', ('poly', [('y_ti - fit', 'z_bi'), ('y_ti - fit', 'z_bo'), (YH(FLOOR, 'z_bo'), 'z_bo'), (YH(FLOOR, 'z_bi'), 'z_bi')]), NEW, name='plate')
b = c.bRepBodies.item(0); b.name = 'Back part'
fillet(c, edges_where(b, along('x_li + fit', 'x_ri - fit')), 'r_out - wall')
for n, (p, q) in enumerate(CLICK):
    prism(c, 'x', mm(p - .3), mm(q + .3), ('poly', [P(-.1, -.3), P(-.6, -.72), P(-.6, -.88), P(-.1, -1.3)]), CUT, [b], 'click groove %d' % (n + 1))
prism(c, 'x', 'x_li', 'x_ri', ('poly', [P(-.6, .1), P(-.1, .1), P(-.1, -.4), P(-.6, 0)]), CUT, [b], 'upper edge')
# foot: a bay for the module and one for the capacitor, closed behind, solid around the bolts
prism(c, 'b', '6 mm', 'depth', rect('foot_l', 'foot_r', 'wall + 0.1 mm', 'h_ro'), JOIN, [b], 'foot')
fillet(c, desk_edges(b, lambda p, q: near(p[2], 'depth') and near(q[2], 'depth') and foot_side(p) and foot_side(q) and abs(p[1] - q[1]) > .05), '3 mm')
fillet(c, desk_edges(b, lambda p, q: near(p[1], 'h_ro') and near(q[1], 'h_ro') and near(p[2], 'depth') and near(q[2], 'depth') and abs(p[0] - q[0]) > 1), '1 mm')
prism(c, 'z', 'z_bi', 'z_bi + 30 mm', rect('foot_l - 1 mm', 'foot_r + 1 mm', '-tile_b - 20 mm', '-tile_b + 15 mm'), CUT, [b], 'flat inside')
prism(c, 'b', '-5 mm', 'b_modr + 0.2 mm', rect(X('-', 'hw_mod'), X('+', 'hw_mod'), zero, 'h_modt + 0.2 mm'), CUT, [b], 'bay')          # its end stops the board when the cable is pulled
prism(c, 'b', 'b_modr', 'b_modr + 0.4 mm', rect(X('-', '8 mm'), X('+', '8 mm'), zero, 'h_modt + 0.15 mm'), CUT, [b], 'room below the socket')      # printed across the bay, it can sag a little
prism(c, 'b', '-5 mm', 'depth - wall', rect(X('-', 'hw_mod - 1.05 mm'), X('+', 'hw_mod - 1.05 mm'), 'h_modt', 'h_ri'), CUT, [b], 'bay, upper part')
for m in ('cap_x', 'tile_r - cap_x'):        # bay for the capacitor, round behind; the empty one makes the foot symmetrical
    prism(c, 'h', zero, 'h_ri', [rect(m + ' - cap_leg - 0.2 mm', m + ' + cap_leg + 0.2 mm', '2 mm', 'cap_b + 2.7 mm'), circ(m, 'cap_b', 'cap_d + 0.7 mm')], CUT, [b], 'bay for the capacitor')
if THREADS:                              # blocks above the holes of the module, sloped in front so that they print without supports
    lo, fr, hi, re = 'h_modt + 0.15 mm', 'b_scr - 2.6 mm', 'h_ri + 0.3 mm', 'depth - wall + 0.3 mm'
    q = [(Y(h, d), Z(h, d)) for h, d in ((lo, fr), (hi, '%s - (%s) + (%s)' % (fr, hi, lo)), (hi, re), (lo, re))]
    for n, s in SIDES:
        prism(c, 'x', X(s, 'usb_hx - 2.8 mm'), X(s, 'hw_mod + 0.3 mm'), ('poly', q), JOIN, [b], 'block for the bolt ' + n)
prism(c, 'b', 'depth + 1 mm', 'b_modr - 0.6 mm', rect(X('-', 'shell_w/2 + 0.3 mm'), X('+', 'shell_w/2 + 0.3 mm'), 'h_port - shell_h/2 - 0.3 mm', 'h_port + shell_h/2 + 0.3 mm'), CUT, [b], 'USB-C opening')
if ev('usb_out - usb_over') > .03:       # the socket ends more than 0.3 mm inside the wall: let the plug body in
    prism(c, 'b', 'depth + 1 mm', 'b_mouth', rect(X('-', 'plug_w/2 + 0.3 mm'), X('+', 'plug_w/2 + 0.3 mm'), 'wall', 'h_ro + 0.1 mm'), CUT, [b], 'plug recess')
if THREADS:
    prism(c, 'h', 'wall', 'h_ro - 0.8 mm', [circ(x, 'b_scr', 'tap_d') for x in FOOT], CUT, [b], 'holes for the bolts')
    prism(c, 'h', 'h_ro - 1.3 mm', 'h_ro - 0.8 mm', [circ(x, 'b_scr', '3.2 mm') for x in FOOT], CUT, [b], 'free space above the bolts')
    mouth = [e for e in b.edges if e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType and abs(e.geometry.radius - ev('tap_d') / 2) < 1e-5]
    low = min(e.geometry.center.y for e in mouth)
    col = adsk.core.ObjectCollection.createWithArray([e for e in mouth if e.geometry.center.y < low + .05])
    chamfer(c, col, '0.4 mm')
else:
    prism(c, 'h', 'wall', 'h_ro - 0.8 mm', [circ(x, 'b_scr', '3.4 mm') for x in FOOT], CUT, [b], 'bolt holes')
    # A nut slides in from the inside, up to the bolt; the bolt pulls it down onto 1.9 mm of plastic.
    w, r = '(nut_af + nut_fit) / 2', '(nut_af + nut_fit) / (2 * cos(30 deg))'
    prism(c, 'h', 'h_nut', 'h_nut + nut_h + 0.3 mm', [('poly', [(x + ' - ' + w, '2 mm'), (x + ' + ' + w, '2 mm'), (x + ' + ' + w, 'b_scr + ' + r + ' / 2'),
          (x, 'b_scr + ' + r), (x + ' - ' + w, 'b_scr + ' + r + ' / 2')]) for x in FOOT], CUT, [b], 'nut slots')
# pockets inside: ESP module, diode and nuts or bolt heads
x0, x1, y0, y1 = ESP_POCKET
prism(c, 'z', 'z_bi + 0.5 mm', 'z_cb - esp_h - 0.4 mm', rect(mm(x0), mm(x1), mm(y0), mm(y1)), CUT, [b], 'ESP pocket')
x0, x1, y0, y1 = DIODE
prism(c, 'z', 'z_bi + 0.5 mm', 'z_bi - 0.4 mm', rect(mm(x0 - .6), mm(x1 + .6), mm(y0 - 1.5), mm(y1 + .6)), CUT, [b], 'diode pocket')     # down into the bay below it
prism(c, 'z', 'z_bi + 0.5 mm', 'z_cb - head_h - 0.6 mm' if THREADS else 'z_cb - nut_h - 0.5 mm', [circ(x, y, '7 mm' if THREADS else '7.4 mm') for x, y in HO], CUT, [b], 'pockets for bolt heads' if THREADS else 'nut pockets')
prism(c, 'z', 'z_bi + 0.5 mm', 'z_bo - 1 mm', [circ(mm(x), mm(y), '2.6 mm') for n, x, y in BUTTONS], CUT, [b], 'button holes')
prism(c, 'z', 'z_bi + 0.5 mm', 'z_bo - 1 mm', circ(mm(POWER_LED[0]), mm(POWER_LED[1]), '2.5 mm'), CUT, [b], 'power LED hole')
for n, x, y in BUTTONS:
    label(c, b, n, x - 2.2, y, 2.9, 'z_bo', .4)          # must end before the thin wall over the ESP module
prism(c, 'z', 'z_bi + 0.5 mm', 'z_bo - 1 mm', [rect(mm(x), mm(x + 2), '-3 mm', '4 mm') for x in list(range(20, 32, 4)) + list(range(55, 74, 4))], CUT, [b], 'air out')
prism(c, 'z', 'z_bi + 0.5 mm', 'z_bo - 1 mm', [rect(mm(x), mm(x + 2), '-32 mm', '-25 mm') for x in list(range(20, 32, 4)) + list(range(55, 74, 4))], CUT, [b], 'air in')

# ---------- desk, only for the pictures ----------
o = comp('Desk (picture only)'); c = o.component
prism(c, 'b', '-60 mm', '110 mm', rect('-45 mm', 'tile_r + 45 mm', '-3 mm', zero), NEW, name='desk')
