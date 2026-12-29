"""Test print for the front: three loose pieces with 1, 2 and 3 coloured layers. Behind them each
has what the case has: one clear layer and a clear window with walls around it for every LED. All
three are as thick as the front of the case, so the LEDs sit at the same distance as in the clock.
A piece lies on the LEDs with the smooth side up. The windows at the first and the last LED are
open, for lining it up. Holes in the strip above the LEDs give the number of coloured layers.

Thread test: four posts like the ones in the case and a block like its foot, with holes of different
size for M3 bolts, which cut their own thread. Rings and a strip stand for the boards, so the same
bolts can be tried.
Uses the parameters of build_case.py."""

u = lambda a, b: '(%s cell_l %s cell_s) * cos(45 deg)' % (a, b)


def cell(col, row):
    cx, cy = '2.625 mm + %d * pitch' % col, '-2.562 mm - %d * pitch' % row
    return ('poly', [('%s + %s' % (cx, u('', '+')), '%s + %s' % (cy, u('-', '+'))),
                     ('%s + %s' % (cx, u('', '-')), '%s + %s' % (cy, u('-', '-'))),
                     ('%s + %s' % (cx, u('-', '-')), '%s + %s' % (cy, u('', '-'))),
                     ('%s + %s' % (cx, u('-', '+')), '%s + %s' % (cy, u('', '+')))])


win = rect('0.5 mm', '85.25 mm', '-29.2 mm', '-0.45 mm')
for n in (1, 2, 3):
    c = comp('Front test %d coloured' % n).component
    za, zb, zl = 'z_face - %d * layer' % n, 'z_face - %d * layer' % (n + 1), 'z_led + led_air'
    prism(c, 'z', 'z_face', zl, rect('0.2 mm', '85.55 mm', '-29.6 mm', '4 mm'), NEW, name='plate')
    body = c.bRepBodies.item(0); body.name = 'coloured'
    f = prism(c, 'z', zl, zb, cell(0, 0), CUT, [body], 'light cell')
    col = adsk.core.ObjectCollection.create(); col.add(f)
    pi = c.features.rectangularPatternFeatures.createInput(col, c.xConstructionAxis, VI.createByString('24'),
        VI.createByString('pitch'), adsk.fusion.PatternDistanceType.SpacingPatternDistanceType)
    pi.setDirectionTwo(c.yConstructionAxis, VI.createByString('8'), VI.createByString('-pitch'))
    pi.patternComputeOption = adsk.fusion.PatternComputeOptions.IdenticalPatternCompute
    c.features.rectangularPatternFeatures.add(pi).name = 'light cells 24 x 8'
    prism(c, 'z', za, zb, win, CUT, [body], 'room for the clear layer')
    clr_ = prism(c, 'z', za, zb, win, NEW, name='clear layer').bodies.item(0)
    prism(c, 'z', zb, zl, rect('0.4 mm', '85.35 mm', '-29.4 mm', '-0.3 mm'), JOIN, [clr_], 'clear windows')
    i = c.features.combineFeatures.createInput(clr_, adsk.core.ObjectCollection.createWithArray([body]))
    i.operation, i.isKeepToolBodies = CUT, True
    c.features.combineFeatures.add(i).name = 'minus the light walls'
    for q in c.bRepBodies:
        if q.name != 'coloured':
            q.name = 'transparent'
    prism(c, 'z', 'z_led - 1 mm', 'z_face + 1 mm', [cell(0, 0), cell(23, 7)], CUT, list(c.bRepBodies), 'open windows')
    prism(c, 'z', 'z_led - 1 mm', 'z_face + 1 mm', [circ('%g mm' % (42.875 + 4 * (k - (n - 1) / 2)), '2 mm', '1.6 mm') for k in range(n)], CUT, [body], 'number')

if design.userParameters.itemByName('post_d'):
    PX = [(k, '%d mm' % (12 + 11 * k), d) for k, d in enumerate(('2.4 mm', '2.53 mm', '2.6 mm', '2.7 mm'))]     # like the case: the one with three dots
    PY = '-70 mm'
    c = comp('Thread test posts').component
    prism(c, 'z', 'z_face', 'pcb', rect('6 mm', '51 mm', '-78 mm', '-64 mm'), NEW, name='plate')
    body = c.bRepBodies.item(0); body.name = 'posts'
    prism(c, 'z', 'pcb + 0.4 mm', 'post_end', [circ(x, PY, 'post_d') for k, x, d in PX], JOIN, [body], 'posts')
    prism(c, 'z', 'post_end - 0.5 mm', 'z_face - cover_s', [circ(x, PY, d) for k, x, d in PX], CUT, [body], 'holes for the bolts')
    prism(c, 'z', 'z_face - cover_s - 0.4 mm', 'z_face - cover_s', [circ(x, PY, '3.2 mm') for k, x, d in PX], CUT, [body], 'free space below the bolts')
    zp = ev('post_end')
    chamfer(c, edges_where(body, lambda p, q, e: abs(p.z - zp) < 1e-5 and e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType and e.geometry.radius < .2), '0.4 mm')
    prism(c, 'z', 'pcb - 0.5 mm', 'pcb + 0.6 mm', [circ('%s + %g mm' % (x, 1.8 * (i - k / 2)), '-76 mm', '1.2 mm') for k, x, d in PX for i in range(k + 1)], CUT, [body], 'dots')
    c = comp('Thread test block').component
    prism(c, 'z', '0 mm', '-11 mm', rect('56 mm', '80 mm', '-78 mm', '-78 mm + h_ro - wall'), NEW, name='block')
    body = c.bRepBodies.item(0); body.name = 'block'
    prism(c, 'y', '-78.5 mm', '-78 mm + h_ro - wall - 0.8 mm', [circ('62 mm', '-5.5 mm', '2.53 mm'), circ('74 mm', '-5.5 mm', '2.7 mm')], CUT, [body], 'holes for the bolts')
    prism(c, 'y', '-78 mm + h_ro - wall - 1.3 mm', '-78 mm + h_ro - wall - 0.8 mm', [circ(x, '-5.5 mm', '3.2 mm') for x in ('62 mm', '74 mm')], CUT, [body], 'free space above the bolts')
    y0 = ev('-78 mm')
    chamfer(c, edges_where(body, lambda p, q, e: abs(p.y - y0) < 1e-5 and e.geometry.curveType == adsk.core.Curve3DTypes.Circle3DCurveType), '0.4 mm')
    prism(c, 'z', '-10.4 mm', '-12 mm', [circ(x, '-76 mm', '1.2 mm') for x in ('62 mm', '73.1 mm', '74.9 mm')], CUT, [body], 'dots')
    c = comp('Thread test strip').component
    prism(c, 'z', '0 mm', '-pcb', rect('6 mm', '51 mm', '-94 mm', '-84 mm'), NEW, name='strip')
    prism(c, 'z', '1 mm', '-pcb - 1 mm', [circ(x, '-89 mm', '3.2 mm') for k, x, d in PX], CUT, [c.bRepBodies.item(0)], 'holes')
    c = comp('Thread test rings').component
    prism(c, 'z', '0 mm', '-(pcb + spacer)', [q for k, x, d in PX for q in (circ(x, '-101 mm', 'ring_d'), circ(x, '-101 mm', 'post_d + 0.4 mm'))], NEW, name='rings', ring=True)
