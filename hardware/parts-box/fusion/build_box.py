"""Parts box for the MarVin2 clocks: base with two rings of compartments, turning lid, centre
holder, white centre plate, swappable label plates, a lock slider and a carrying handle. Run by rebuild.py.

Stacking: the centre holder reaches into the open middle of the box above. Three lugs on it
grip behind three tabs there, after a turn of 60 degrees. The lock slider sits in the slot of the
closed position. Pushed up it first blocks the lid, then it goes into the box above. The handle goes on
the top box in the same way as another box.

Axes: z up, z = 0 is the bottom of the base. The parts are modelled where they sit in the box.
Position k is at k * 15 degrees from the x axis; position 0 is the closed one.

The slope for the labels: s runs up the slope, n points out of it, both from the point
(x_s, z_s), the lower end of the slot for the label plates. sl(n, s) gives (x, z)."""
import math

Z = lambda c: c.zConstructionAxis
P3 = adsk.core.Point3D.create

for n_, e_, u_, c_ in (
    ('n_pos', '24', '', 'positions of the lid, one is the closed one; the outline has as many sides'),
    ('r_max', '123.9 mm', 'mm', 'middle of a side of the outline, the corners are at 125 mm'),
    ('floor_t', '1.2 mm', 'mm', 'floor'),
    ('z_top', '23.6 mm', 'mm', 'top of all walls, the lid lies on it'),
    ('wall', '1.2 mm', 'mm', 'walls between the compartments'),
    ('r_in1', '44 mm', 'mm', 'inner ring starts'),
    ('r_in2', '72.5 mm', 'mm', 'inner ring ends'),
    ('r_out1', 'r_in2 + wall', 'mm', 'outer ring starts'),
    ('rim_wall', '1.6 mm', 'mm', 'wall below the labels'),
    ('hub_r', '34 mm', 'mm', 'hub in the middle, the lid turns around it'),
    ('hub_t', '8 mm', 'mm', 'wall of the hub, holds the bolts'),
    ('lid_t', '2.6 mm', 'mm', 'lid'),
    ('lid_play', '0.2 mm', 'mm', 'free height above the lid; must stay well below the thinnest part, 0.5 mm'),
    ('lid_gap', '0.15 mm', 'mm', 'gap between hub and lid, all around; smaller = less play sideways'),
    ('open_r1', '44 mm', 'mm', 'opening of the lid, inner end'),
    ('open_r2', '96 mm', 'mm', 'opening of the lid, outer end'),
    ('click_d', '0.6 mm', 'mm', 'how far a click arm bends; more = stiffer clicks'),
    ('arm_t', '2.2 mm', 'mm', 'thickness of a click arm; more = stiffer clicks'),
    ('arm_a', '34 deg', 'deg', 'length of a click arm'),
    ('arm_slot', '1.2 mm', 'mm', 'free space behind a click arm'),
    ('holder_r', '43.5 mm', 'mm', 'centre holder, holds the lid down; the box above stands on it'),
    ('holder_e', '2.2 mm', 'mm', 'thickness of its edge'),
    ('bolt_t', '2.6 mm', 'mm', 'from the top of a bolt head to the hub; the rest of the 8 mm is thread in the plastic'),
    ('neck_r', '40.2 mm', 'mm', 'part of the holder that reaches into the box above'),
    ('lug_r', '42.2 mm', 'mm', 'lugs on it'),
    ('tab_r', '40.6 mm', 'mm', 'tabs in the bottom of the box above, inside'),
    ('lug_a', '40 deg', 'deg', 'length of a lug and of a tab'),
    ('lug_play', '0.3 mm', 'mm', 'free height between lugs and tabs'),
    ('plate_r', '38 mm', 'mm', 'white centre plate'),
    ('plate_t', '1.2 mm', 'mm', 'white centre plate'),
    ('rim_h', '1.5 mm', 'mm', 'rim above the white plate'),
    ('tap_d', '3.3 mm', 'mm', 'hole for an M4 thread, cut with a tap'),
    ('bolt_d', '4.5 mm', 'mm', 'M4 passes through here'),
    ('head_d', '8.9 mm', 'mm', 'room for the countersunk head, about 8 mm wide'),
    ('bolt_r', '30.3 mm', 'mm', 'bolts of the centre holder'),
    ('lab_w', '25.6 mm', 'mm', 'label plate, width; more would leave too little plastic between the slots'),
    ('lab_h', '12.4 mm', 'mm', 'label plate, height; the LetraTag tape is 12 mm'),
    ('lab_t', '1.2 mm', 'mm', 'label plate, thickness'),
    ('lab_side', '0.2 mm', 'mm', 'gap at each side of a label plate'),
    ('lab_deep', '0.4 mm', 'mm', 'gap above a label plate, the tape needs some of it'),
    ('lip_t', '1 mm', 'mm', 'lips that hold the label plates'),
    ('lip_w', '1 mm', 'mm', 'how far the lips reach over a label plate'),
    ('spring', '0.7 mm', 'mm', 'nub on the spring arm of a label plate; 0.4 mm of it only fill the gaps, the rest presses'),
    ('slot_l', '2 * lab_h + 0.3 mm', 'mm', 'slot for two label plates, one above the other'),
    ('z_s', 'z_top - slot_l * cos(45 deg)', 'mm', 'lower end of the slot'),
    ('x_s', 'r_max - (lab_t + lab_deep + lip_t) / cos(45 deg)', 'mm', 'lower end of the slot'),
    ('x_in', 'x_s + z_s - rim_wall / cos(45 deg)', 'mm', 'inside of the slope: x + z'),
    ('x_low', '118 mm', 'mm', 'outer ring, widest point'),
    ('scoop', '4 mm', 'mm', 'slanted outer edge of the floor'),
    ('lid_r', 'x_s + z_s - 0.6 mm - z_top', 'mm', 'lid, lower edge; its edge follows the slope, so the labels pass'),
    ('z_lid', 'z_top + lid_t', 'mm', 'top of the lid'),
    ('z_hub', 'z_lid + lid_play', 'mm', 'top of the hub, the holder lies on it'),
    ('z_stack', 'z_hub + holder_e', 'mm', 'the box above stands at this height'),
    ('z_ring', 'z_stack - 0.2 mm', 'mm', 'top of the ring on the lid; it only carries the box above when that tips'),
    ('z_lug', 'z_stack + 0.8 mm + lug_r - tab_r + lug_play', 'mm', 'lugs are full width from here'),
    ('z_rim', 'z_lug + 1.6 mm', 'mm', 'top of the centre holder'),
    ('z_plate', 'z_rim - rim_h - plate_t', 'mm', 'the white plate lies here'),
    ('cave', '5.2 mm', 'mm', 'open middle in the bottom, for the holder of the box below'),
    ('grip_h', '4.9 mm', 'mm', 'the edge of the base is cut under up to this height, for the fingers'),
    ('grip_a', '52 deg', 'deg', 'slant of that undercut'),
    ('lock_t', '1.2 mm', 'mm', 'lock slider, thickness'),
    ('lock_side', '0.3 mm', 'mm', 'gap at each side of the lock slider'),
    ('lock_l', '25 mm', 'mm', 'lock slider, length'),
    ('lock_w', '16 mm', 'mm', 'its tongue'),
    ('rib_w', '14 mm', 'mm', 'rib on its back, blocks the lid'),
    ('rib_d', '1.4 mm', 'mm', 'rib on its back'),
    ('lock_b', '19 mm', 'mm', 'its lower part is this wide as thick as with the rib'),
    ('lock_bh', '11 mm', 'mm', 'height of that part; it stops below the lid, so the slider can not come out'),
    ('lock_arm', '1.2 mm', 'mm', 'its two spring arms; more = stiffer clicks'),
    ('lock_n', '0.8 mm', 'mm', 'nubs on them; what goes beyond lock_side is the bend, more = stiffer clicks'),
    ('lock_y', '4.6 mm', 'mm', 'middle of the nubs, from the lower end of the slider'),
    ('lock_d', '0.7 mm', 'mm', 'depth of the notches in the slot'),
    ('lock_s1', '4.5 mm', 'mm', 'pushed up this far it blocks the lid'),
    ('lock_s2', '13.2 mm', 'mm', 'pushed up this far it also holds the box above'),
    ('x_b', 'x_s + z_s - z_stack', 'mm', 'where the slider enters the box above'),
    ('hand_r', '47 mm', 'mm', 'disc of the carrying handle'),
    ('hand_t', '4 mm', 'mm', 'thickness of the disc'),
    ('z_hand', 'z_stack + cave + hand_t', 'mm', 'top of the disc'),
    ('hand_w', '24 mm', 'mm', 'arm of the disc, for the lock slider'),
    ('grip_w', '16 mm', 'mm', 'width of the grip, its thickness on the print bed'),
):
    param(n_, e_, u_, c_)
H = '180 deg / n_pos'                     # half a position


def sl(n, s):
    return ('x_s + ((%s) - (%s)) * cos(45 deg)' % (n, s), 'z_s + ((%s) + (%s)) * cos(45 deg)' % (n, s))


def one(f, name):
    b = f.bodies.item(0); b.name = name
    return b


def revolve(c, pts, op, bodies=None, name=None, angle='360 deg', sym=True):
    """Turn a polygon in the x-z plane around the z axis, by the whole angle, half of it to each side."""
    sk, _ = sketch(c, 'y', '0 mm', [('poly', pts)], name)
    i = c.features.revolveFeatures.createInput(sk.profiles.item(0), Z(c), op)
    full = angle == '360 deg'              # Fusion counts a symmetric angle to each side
    i.setAngleExtent(sym and not full, VI.createByString('(%s) / 2' % angle if sym and not full else angle))
    if bodies:
        i.participantBodies = bodies
    f = c.features.revolveFeatures.add(i)
    if name:
        f.name = name
    return f


def coll(items):
    return adsk.core.ObjectCollection.createWithArray(list(items))


def around(c, bodies, n='n_pos', name=None):
    """Copies of bodies around the z axis; returns all of them, the first ones included."""
    i = c.features.circularPatternFeatures.createInput(coll(bodies), Z(c))
    i.quantity, i.totalAngle, i.isSymmetric = VI.createByString(n), VI.createByString('360 deg'), False
    f = c.features.circularPatternFeatures.add(i)
    if name:
        f.name = name
    out = {b.entityToken: b for b in list(bodies) + list(f.bodies)}
    return list(out.values())


def turn_axis(c):
    """The z axis as the main design sees it; a move refuses the component's own one."""
    return Z(c).createForAssemblyContext([o for o in root.occurrences if o.component == c][0])


def turn(c, bodies, angle, name=None):
    i = c.features.moveFeatures.createInput2(coll(bodies))
    i.defineAsRotate(turn_axis(c), VI.createByString(angle))
    f = c.features.moveFeatures.add(i)
    if name:
        f.name = name


def combine(c, target, tools, op, name=None):
    i = c.features.combineFeatures.createInput(target, coll(tools))
    i.operation = op
    f = c.features.combineFeatures.add(i)
    if name:
        f.name = name


# ---------------------------------------------------------------- base
def build_base():
    c = comp('Base').component
    def side_(m):                       # cos(m * half a position), always written with an angle below 90 deg
        m = min(m % 48, 48 - m % 48)
        q = 'r_max / cos(%s) * cos(%s * %d)' % (H, H, min(m, 24 - m))
        return q if m < 12 else '-(%s)' % q
    corner = lambda k: (side_(2 * k + 1), side_(2 * k + 1 - 12))
    outline = ('poly', [corner(k) for k in range(24)])
    body = one(prism(c, 'z', 'grip_h', 'z_s', outline, NEW, name='outline'), 'base')
    for at, high, up, slant, nm in (('z_s', 'z_top - z_s', 1, '-45 deg', 'slope for the labels'), ('grip_h', 'grip_h', -1, '-grip_a', 'grip for the fingers')):
        sk, s = sketch(c, 'z', at, [outline], nm)
        i = c.features.extrudeFeatures.createInput(sk.profiles.item(0), JOIN)
        i.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI.createByString(high)),
                           adsk.fusion.ExtentDirections.PositiveExtentDirection if s * up > 0 else adsk.fusion.ExtentDirections.NegativeExtentDirection,
                           VI.createByString(slant))
        i.participantBodies = [body]
        c.features.extrudeFeatures.add(i).name = nm

    # both rings, as full grooves; the walls come after
    revolve(c, [('r_in1', 'z_top + 1 mm'), ('r_in1', 'floor_t + 1.5 mm'), ('r_in1 + 1.5 mm', 'floor_t'),
                ('r_in2 - 1.5 mm', 'floor_t'), ('r_in2', 'floor_t + 1.5 mm'), ('r_in2', 'z_top + 1 mm')], CUT, [body], 'inner ring')
    revolve(c, [('r_out1', 'z_top + 1 mm'), ('r_out1', 'floor_t + 1.5 mm'), ('r_out1 + 1.5 mm', 'floor_t'),
                ('x_low - scoop', 'floor_t'), ('x_low', 'floor_t + scoop'), ('x_low', 'x_in - x_low'),
                ('x_in - z_top', 'z_top'), ('x_in - z_top', 'z_top + 1 mm')], CUT, [body], 'outer ring')
    prism(c, 'z', '-1 mm', 'z_top + 1 mm', circ('0 mm', '0 mm', '2 * (r_in1 - 1.4 mm)'), CUT, [body], 'open middle')

    # hub on a cone, so that the middle stays open below and prints without supports
    rw = 'r_in1 - 1.1 mm'
    revolve(c, [(rw, 'cave'), ('hub_r - hub_t', 'cave + %s - hub_r + hub_t' % rw), ('hub_r - hub_t', 'z_hub'), ('hub_r', 'z_hub'),
                ('hub_r', 'cave + 2.5 mm + %s - hub_r' % rw), (rw, 'cave + 2.5 mm')], JOIN, [body], 'hub')
    tab = one(revolve(c, [(rw, '0 mm'), ('tab_r', '0 mm'), ('tab_r', '0.8 mm'), (rw, '0.8 mm + %s - tab_r' % rw)], NEW, name='tab', angle='lug_a'), 'tab')
    combine(c, body, around(c, [tab], '3', '3 tabs'), JOIN, 'tabs for the box below')
    tool = one(prism(c, 'z', 'z_top - 1 mm', 'z_hub + 1 mm', circ('hub_r + 1.5 mm - click_d - 0.1 mm', '0 mm', '3 mm'), NEW, name='notch'), 'notch')
    combine(c, body, around(c, [tool], name='24 notches'), CUT, 'notches in the hub')
    # the holes go all the way through, so that a tap can cut the thread in full; a bolt goes about 5.5 mm deep
    tool = one(prism(c, 'z', 'z_hub - 12 mm', 'z_hub + 1 mm', circ('bolt_r', '0 mm', 'tap_d'), NEW, name='hole for a bolt'), 'hole')
    chamfer_ = one(revolve(c, [('0 mm', 'z_hub - 0.5 mm'), ('tap_d / 2', 'z_hub - 0.5 mm'), ('tap_d / 2 + 1 mm', 'z_hub + 0.5 mm'), ('0 mm', 'z_hub + 0.5 mm')], NEW, name='wide start'), 'start')
    shift_ = c.features.moveFeatures.createInput2(coll([chamfer_]))
    shift_.defineAsTranslateXYZ(VI.createByString('bolt_r'), VI.createByString('0 mm'), VI.createByString('0 mm'), True)
    c.features.moveFeatures.add(shift_).name = 'wide start to its place'
    combine(c, tool, [chamfer_], JOIN, 'hole with a wide start')
    turn(c, [tool], H, 'between two notches')
    combine(c, body, around(c, [tool], '3', '3 holes'), CUT, 'holes for the bolts')

    # walls between the compartments
    side = [('r_in1 - 0.7 mm', 'floor_t - 0.4 mm'), ('x_low + 0.5 mm', 'floor_t - 0.4 mm'), ('x_low + 0.5 mm', 'x_in - x_low'),
            ('x_in - z_top + 0.5 mm', 'z_top'), ('r_in1 - 0.7 mm', 'z_top')]
    w = one(prism(c, 'y', '-wall / 2', 'wall / 2', ('poly', side), NEW, name='wall'), 'wall')
    turn(c, [w], H, 'wall to its place')
    combine(c, body, around(c, [w], name='24 walls'), JOIN, 'walls')
    # the closed position has no compartment
    b = one(revolve(c, side, NEW, name='closed position', angle='360 deg / n_pos', sym=True), 'closed')
    combine(c, body, [b], JOIN, 'closed position')

    # slots for the label plates: room for the plate, and the window between the lips
    top = 'slot_l + 20 mm'
    a = one(prism(c, 'y', '-(lab_w / 2 + lab_side)', 'lab_w / 2 + lab_side', ('poly', [
        sl('0 mm', '0 mm'), sl('lab_t + lab_deep', '0 mm'), sl('lab_t + lab_deep', top), sl('0 mm', top)]), NEW, name='room for a label plate'), 'slot a')
    e = one(prism(c, 'y', '-(lab_w / 2 - lip_w)', 'lab_w / 2 - lip_w', ('poly', [
        sl('0.5 mm', '0 mm'), sl('lab_t + lab_deep + lip_t + 3 mm', '0 mm'), sl('lab_t + lab_deep + lip_t + 3 mm', top), sl('0.5 mm', top)]), NEW, name='window'), 'slot b')
    combine(c, a, [e], JOIN, 'slot')
    combine(c, body, around(c, [a], name='24 slots'), CUT, 'slots for the label plates')

    # closed position: groove for the thick part of the lock slider, notches on both sides where it clicks,
    # and the pocket in the bottom for the slider of the box below
    prism(c, 'y', '-(lock_b / 2 + 0.3 mm)', 'lock_b / 2 + 0.3 mm', ('poly', [
        sl('-(rib_d + 0.3 mm)', '0 mm'), sl('0.5 mm', '0 mm'), sl('0.5 mm', top), sl('-(rib_d + 0.3 mm)', top)]), CUT, [body], 'groove of the lock')
    # The notches are drawn flat, x down the slope, and then moved there. A nub sits without play on the
    # slanted sides of a notch. Between the second and the third one there is a free zone with gentle ramps, and
    # above the third one it stays free, so that the arms are never left bent when the slider is pushed too far.
    wide = 'lab_w / 2 + lab_side'
    edge = []
    for at in ('lock_y', 'lock_y + lock_s1', 'lock_y + lock_s2'):
        edge += [(at + ' - 0.85 mm', 0), (at + ' - 0.28 mm', 1)]
        if not at.endswith('lock_s2'):
            edge += [(at + ' + 0.28 mm', 1), (at + ' + 0.85 mm', 0)]
        if at.endswith('lock_s1'):
            edge += [(at + ' + 1.45 mm', 0), (at + ' + 3.65 mm', 1), ('lock_y + lock_s2 - 3.65 mm', 1), ('lock_y + lock_s2 - 1.45 mm', 0)]
    edge = [('1 mm', -1)] + edge + [('lock_y + lock_s2 + 2.6 mm', 1), ('lock_y + lock_s2 + 2.6 mm', -1)]
    y_ = {-1: wide + ' - 0.5 mm', 0: wide, 1: wide + ' + lock_d'}
    cuts = [one(prism(c, 'z', '0 mm', 'lab_t + lab_deep', ('poly', [('-(%s)' % s, '%s(%s)' % (sg, y_[k])) for s, k in edge]), NEW, name=nm), 'notches')
            for sg, nm in (('', 'notches of the lock, right'), ('-', 'notches of the lock, left'))]
    tilt_ = c.features.moveFeatures.createInput2(coll(cuts))
    tilt_.defineAsRotate(c.yConstructionAxis.createForAssemblyContext([o for o in root.occurrences if o.component == c][0]), VI.createByString('45 deg'))
    c.features.moveFeatures.add(tilt_).name = 'notches onto the slope'
    shift = c.features.moveFeatures.createInput2(coll(cuts))
    shift.defineAsTranslateXYZ(VI.createByString('x_s'), VI.createByString('0 mm'), VI.createByString('z_s'), True)
    c.features.moveFeatures.add(shift).name = 'notches to their place'
    combine(c, body, cuts, CUT, 'notches of the lock')
    sb = lambda n, s: ('x_b + ((%s) - (%s)) * cos(45 deg)' % (n, s), '((%s) + (%s)) * cos(45 deg)' % (n, s))
    deep = 'lock_l + lock_s2 - slot_l - (z_stack - z_top) / cos(45 deg) + 0.8 mm'
    prism(c, 'y', '-(lock_w / 2 + 0.4 mm)', 'lock_w / 2 + 0.4 mm', ('poly', [
        sb('-(rib_d + 0.4 mm)', '-4 mm'), sb('lock_t + 0.4 mm', '-4 mm'), sb('lock_t + 0.4 mm', deep), sb('-(rib_d + 0.4 mm)', deep)]), CUT, [body], 'pocket for the lock below')
    for b in c.bRepBodies:
        b.name = 'base'
    return c


# ---------------------------------------------------------------- lid
def build_lid():
    c = comp('Lid').component
    bore = 'hub_r + lid_gap'
    body = one(revolve(c, [(bore, 'z_top'), ('lid_r', 'z_top'), ('lid_r - lid_t', 'z_lid'), (bore, 'z_lid')], NEW, name='disc'), 'lid')
    # ring to turn it by; it also steadies the box above
    revolve(c, [('open_r2 - 2.6 mm', 'z_lid - 0.5 mm'), ('open_r2 - 0.2 mm', 'z_lid - 0.5 mm'), ('open_r2 - 0.2 mm', 'z_ring'), ('open_r2 - 2.6 mm', 'z_ring')], JOIN, [body], 'ring')
    # opening, parallel to the walls of a compartment
    y = lambda x, d='0 mm': '(%s) * tan(%s) - (wall / 2 + (%s)) / cos(%s)' % (x, H, d, H)
    prism(c, 'z', 'z_top - 1 mm', 'z_ring + 1 mm', ('poly', [('open_r1', '-(%s)' % y('open_r1')), ('open_r2', '-(%s)' % y('open_r2')),
          ('open_r2', y('open_r2')), ('open_r1', y('open_r1'))]), CUT, [body], 'opening')
    fillet(c, edges_where(body, lambda p, q, e: abs(p.z - q.z) > .1 and p.x > ev('open_r1 - 1 mm')), '1.5 mm')
    # the rib of the lock slider goes in here
    prism(c, 'y', '-(rib_w / 2 + 0.4 mm)', 'rib_w / 2 + 0.4 mm', ('poly', [
        sl('-(rib_d + 0.3 mm)', '10 mm'), sl('5 mm', '10 mm'), sl('5 mm', '45 mm'), sl('-(rib_d + 0.3 mm)', '45 mm')]), CUT, [body], 'notch for the lock')
    # grips on both sides of the opening
    for sg, nm in (('', 'grip left'), ('-', 'grip right')):
        q = [('48 mm', y('48 mm', '-0.8 mm')), ('94.5 mm', y('94.5 mm', '-0.8 mm')), ('94.5 mm', y('94.5 mm', '-3.2 mm')), ('48 mm', y('48 mm', '-3.2 mm'))]
        prism(c, 'z', 'z_lid', 'z_ring', ('poly', [(a, '%s(%s)' % (sg, b)) for a, b in q]), JOIN, [body], nm)
    # three click arms: a slot behind each arm, a gap at its tip and a nub that drops into the notches
    ra = '%s + arm_t' % bore
    rect_ = lambda a, b: [(a, 'z_top - 1 mm'), (b, 'z_top - 1 mm'), (b, 'z_lid + 1 mm'), (a, 'z_lid + 1 mm')]
    t1 = one(revolve(c, rect_(ra, ra + ' + arm_slot'), NEW, name='slot behind an arm', angle='arm_a', sym=False), 'cut')
    t2 = one(revolve(c, rect_('hub_r - 2 mm', ra + ' + arm_slot'), NEW, name='gap at the tip', angle='2.4 deg', sym=False), 'cut')
    if t1.boundingBox.minPoint.y * t2.boundingBox.minPoint.y < 0:
        raise RuntimeError('slot and gap go to different sides')
    up = t1.boundingBox.maxPoint.y > .5       # which way Fusion turned them
    turn(c, [t1], '-arm_a' if up else 'arm_a', 'slot to its place')
    # now the arm runs along the slot and ends at the gap; its nub sits 3 degrees before the tip
    turn(c, [t1, t2], '3 deg' if up else '-3 deg', 'tip past the nub')
    nub = one(prism(c, 'z', 'z_top', 'z_lid', circ('hub_r - click_d + 1.4 mm', '0 mm', '2.8 mm'), NEW, name='nub'), 'nub')
    combine(c, body, around(c, [t1, t2], '3', '3 arms'), CUT, 'click arms')
    combine(c, body, around(c, [nub], '3', '3 nubs'), JOIN, 'nubs')
    for b in c.bRepBodies:
        b.name = 'lid'
    return c


# ---------------------------------------------------------------- centre holder and white plate
def build_centre():
    c = comp('Centre holder').component
    body = one(revolve(c, [('0 mm', 'z_hub'), ('holder_r', 'z_hub'), ('holder_r', 'z_stack'), ('neck_r', 'z_stack'), ('neck_r', 'z_rim'),
        ('plate_r + 0.25 mm', 'z_rim'), ('plate_r + 0.25 mm', 'z_plate'), ('0 mm', 'z_plate')], NEW, name='holder'), 'holder')
    # lugs for the box above, with a stop beside each one, where that box is straight
    lug = one(revolve(c, [('neck_r - 0.5 mm', 'z_lug - lug_r + neck_r - 0.5 mm'), ('lug_r', 'z_lug'), ('lug_r', 'z_rim - 0.8 mm'), ('lug_r - 0.8 mm', 'z_rim'),
        ('neck_r - 0.5 mm', 'z_rim')], NEW, name='lug', angle='lug_a'), 'lug')
    stop = one(revolve(c, [('neck_r - 0.5 mm', 'z_stack - 0.5 mm'), ('lug_r', 'z_stack - 0.5 mm'), ('lug_r', 'z_rim - 0.8 mm'), ('lug_r - 0.8 mm', 'z_rim'),
        ('neck_r - 0.5 mm', 'z_rim')], NEW, name='stop', angle='4 deg'), 'stop')
    turn(c, [stop], 'lug_a / 2 + 2.4 deg', 'stop to the end of the lug')
    combine(c, body, around(c, [lug, stop], '3', '3 lugs and stops'), JOIN, 'lugs and stops')
    t = one(prism(c, 'z', 'z_hub - 1 mm', 'z_hub + bolt_t', circ('bolt_r', '0 mm', 'bolt_d'), NEW, name='bolt hole'), 'hole')
    sk, s = sketch(c, 'z', 'z_hub + bolt_t', [circ('bolt_r', '0 mm', 'head_d')], 'bolt head')
    i = c.features.extrudeFeatures.createInput(sk.profiles.item(0), JOIN)
    i.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI.createByString('(head_d - bolt_d) / 2')),
                       adsk.fusion.ExtentDirections.NegativeExtentDirection if s > 0 else adsk.fusion.ExtentDirections.PositiveExtentDirection,
                       VI.createByString('-45 deg'))
    i.participantBodies = [t]
    c.features.extrudeFeatures.add(i).name = 'bolt head'
    prism(c, 'z', 'z_hub + bolt_t', 'z_plate + 1 mm', circ('bolt_r', '0 mm', 'head_d'), JOIN, [t], 'way in for the bolt')
    turn(c, [t], H, 'over the holes of the hub')
    combine(c, body, around(c, [t], '3', '3 bolts'), CUT, 'bolt holes')
    rib = one(prism(c, 'z', 'z_plate', 'z_plate + plate_t', circ('plate_r + 0.9 mm', '0 mm', '2 mm'), NEW, name='rib that holds the plate'), 'rib')
    combine(c, body, around(c, [rib], '6', '6 ribs'), JOIN, 'ribs that hold the plate')
    for b in c.bRepBodies:
        b.name = 'holder'

    c = comp('Centre plate').component
    body = one(prism(c, 'z', 'z_plate', 'z_plate + plate_t', circ('0 mm', '0 mm', '2 * plate_r'), NEW, name='plate'), 'plate')
    prism(c, 'z', 'z_plate - 1 mm', 'z_plate + plate_t + 1 mm', circ('0 mm', 'plate_r + 1 mm', '8 mm'), CUT, [body], 'notch to lift it out')


# ---------------------------------------------------------------- label plate, lying flat beside the box
def build_label():
    c = comp('Label plate').component
    x0 = '150 mm'
    X = lambda e: '%s + (%s)' % (x0, e)
    body = one(prism(c, 'z', '0 mm', 'lab_t', ('poly', [
        (X('0 mm'), '0 mm'), (X('lab_w'), '0 mm'), (X('lab_w'), 'lab_h'), (X('0 mm'), 'lab_h')]), NEW, name='plate'), 'label plate')
    # spring arm at the right edge: a slit from the lower edge, and a nub
    prism(c, 'z', '-1 mm', 'lab_t + 1 mm', rect(X('lab_w - 1.5 mm'), X('lab_w - 0.9 mm'), '-1 mm', '9 mm'), CUT, [body], 'slit')
    prism(c, 'z', '0 mm', 'lab_t', ('poly', [(X('lab_w - 0.4 mm'), '0.6 mm'), (X('lab_w'), '0.6 mm'), (X('lab_w + spring'), '1.6 mm'), (X('lab_w + spring'), '2.4 mm'), (X('lab_w'), '3.4 mm'), (X('lab_w - 0.4 mm'), '3.4 mm')]), JOIN, [body], 'nub')
    e = edges_where(body, lambda p, q, e: abs(p.z - q.z) > .05 and (p.x < ev(X('0.1 mm')) or (p.x > ev(X('lab_w - 0.1 mm')) and p.y > ev('lab_h - 0.1 mm'))))
    chamfer(c, e, '0.5 mm')


# ---------------------------------------------------------------- lock slider, lying flat beside the box, front up
def build_lock():
    c = comp('Lock slider').component
    X = lambda e: '150 mm + (%s)' % e
    Y = lambda e: '30 mm + (%s)' % e
    m = 'lab_w / 2'
    sh = 'lock_l - 7.8 mm'                  # the wide part stays below the box above
    e0, e1 = 'lock_side - lab_side', 'lab_w - lock_side + lab_side'       # its side edges
    body = one(prism(c, 'z', '0 mm', 'lock_t', ('poly', [
        (X(e0), Y('0 mm')), (X(e1), Y('0 mm')), (X(e1), Y(sh)), (X(m + ' + lock_w / 2'), Y(sh)), (X(m + ' + lock_w / 2'), Y('lock_l - 1 mm')),
        (X(m + ' + lock_w / 2 - 1 mm'), Y('lock_l')), (X(m + ' - lock_w / 2 + 1 mm'), Y('lock_l')), (X(m + ' - lock_w / 2'), Y('lock_l - 1 mm')), (X(m + ' - lock_w / 2'), Y(sh)), (X(e0), Y(sh))]), NEW, name='slider'), 'lock slider')
    prism(c, 'z', '-rib_d', '0.2 mm', rect(X(m + ' - rib_w / 2'), X(m + ' + rib_w / 2'), Y('lock_bh - 1 mm'), Y('lock_l')), JOIN, [body], 'rib')
    prism(c, 'z', '-rib_d', '0.2 mm', rect(X(m + ' - lock_b / 2'), X(m + ' + lock_b / 2'), Y('0 mm'), Y('lock_bh')), JOIN, [body], 'thick lower part')
    flat = lambda z: (lambda p, q: abs(p.z - z) < 1e-5 and abs(q.z - z) < 1e-5)
    back, low = flat(-ev('rib_d')), flat(0)
    for y1 in (ev(Y('lock_l')), ev(Y('0 mm'))):   # slanted ends, so that it finds its way
        chamfer(c, edges_where(body, lambda p, q, e: back(p, q) and abs(p.y - y1) < 1e-5 and abs(q.y - y1) < 1e-5), '0.8 mm')
    prism(c, 'z', 'lock_t - 1.5 mm', 'lock_t + 1 mm', rect(X('5 mm'), X('lab_w - 5 mm'), Y('2 mm'), Y('6.5 mm')), CUT, [body], 'hold for a fingernail')
    # a spring arm at each side: held at the top, free at the lower end, with the nub there. Below it the
    # slider is full width again, so that it is guided at both ends
    for sg, at in (('', e0), ('-', e1)):
        x = lambda e: X('%s %s (%s)' % (at, '-' if sg else '+', e))
        prism(c, 'z', '-1 mm', 'lock_t + 1 mm', ('poly', [(x('-1 mm'), Y('2 mm')), (x('lock_arm + 0.8 mm'), Y('2 mm')), (x('lock_arm + 0.8 mm'), Y('lock_y + 10 mm')),
            (x('lock_arm'), Y('lock_y + 10 mm')), (x('lock_arm'), Y('2.8 mm')), (x('-1 mm'), Y('2.8 mm'))]), CUT, [body], 'slit')
        prism(c, 'z', '0 mm', 'lock_t', ('poly', [(x('0.4 mm'), Y('lock_y - 1.05 mm')), (x('0 mm'), Y('lock_y - 1.05 mm')), (x('-lock_n'), Y('lock_y - 0.4 mm')),
            (x('-lock_n'), Y('lock_y + 0.4 mm')), (x('0 mm'), Y('lock_y + 1.05 mm')), (x('0.4 mm'), Y('lock_y + 1.05 mm'))]), JOIN, [body], 'nub')
    if c.bRepBodies.count != 1:
        raise RuntimeError('the slider fell apart')
    y0 = ev(Y('0 mm'))
    chamfer(c, edges_where(body, lambda p, q, e: low(p, q) and abs(p.y - y0) < 1e-5 and abs(q.y - y0) < 1e-5), '0.5 mm')    # slides over the layers of the slope
    top = flat(ev('lock_t'))
    chamfer(c, edges_where(body, lambda p, q, e: top(p, q)), '0.2 mm')           # first layer on the bed, it comes out wider


# ---------------------------------------------------------------- carrying handle, on top of the box
def build_handle():
    c = comp('Handle disc').component
    up = lambda e: 'z_stack + (%s)' % e
    rw = 'r_in1 - 1.1 mm'
    body = one(revolve(c, [(rw, 'z_stack'), ('hand_r', 'z_stack'), ('hand_r', 'z_hand'), ('0 mm', 'z_hand'), ('0 mm', up('cave')), (rw, up('cave'))], NEW, name='disc'), 'disc')
    tab = one(revolve(c, [(rw, 'z_stack'), ('tab_r', 'z_stack'), ('tab_r', up('0.8 mm')), (rw, up('0.8 mm + %s - tab_r' % rw))], NEW, name='tab', angle='lug_a'), 'tab')
    combine(c, body, around(c, [tab], '3', '3 tabs'), JOIN, 'tabs as in the bottom of a box')
    prism(c, 'z', 'z_stack', 'z_hand', rect('hand_r - 2 mm', 'x_b + 7 mm', '-hand_w / 2', 'hand_w / 2'), JOIN, [body], 'arm for the lock')
    xe = ev('x_b + 7 mm')
    chamfer(c, edges_where(body, lambda p, q, e: abs(p.x - xe) < 1e-5 and abs(q.x - xe) < 1e-5 and abs(p.z - q.z) > .1), '5 mm')
    sb = lambda n, s: ('x_b + ((%s) - (%s)) * cos(45 deg)' % (n, s), 'z_stack + ((%s) + (%s)) * cos(45 deg)' % (n, s))
    deep = 'lock_l + lock_s2 - slot_l - (z_stack - z_top) / cos(45 deg) + 0.8 mm'
    prism(c, 'y', '-(lock_w / 2 + 0.4 mm)', 'lock_w / 2 + 0.4 mm', ('poly', [
        sb('-(rib_d + 0.4 mm)', '-4 mm'), sb('lock_t + 0.4 mm', '-4 mm'), sb('lock_t + 0.4 mm', deep), sb('-(rib_d + 0.4 mm)', deep)]), CUT, [body], 'pocket for the lock')
    tools = []
    for y in ('28 mm', '38 mm'):              # countersunk M4 x 8 from below into the grip
        h = one(revolve(c, [('0 mm', up('cave - 1 mm')), ('head_d / 2', up('cave - 1 mm')), ('head_d / 2', up('cave + 1 mm')), ('bolt_d / 2', up('cave + 1 mm + (head_d - bolt_d) / 2')), ('bolt_d / 2', 'z_hand + 1 mm'), ('0 mm', 'z_hand + 1 mm')], NEW, name='bolt'), 'bolt')
        i = c.features.moveFeatures.createInput2(coll([h]))
        i.defineAsTranslateXYZ(VI.createByString('0 mm'), VI.createByString(y), VI.createByString('0 mm'), True)
        c.features.moveFeatures.add(i)
        tools += around(c, [h], '2')
    combine(c, body, tools, CUT, 'bolt holes')
    c.bRepBodies.item(0).name = 'disc'

    c = comp('Handle grip').component
    zh = lambda e: 'z_hand + (%s)' % e
    half = [('46 mm', 'z_hand'), ('46 mm', zh('5 mm')), ('58 mm', zh('20 mm')), ('58 mm', zh('40 mm')), ('47 mm', zh('51 mm'))]
    inner = [('38 mm', zh('38 mm')), ('45 mm', zh('31 mm')), ('45 mm', zh('18 mm')), ('22 mm', zh('6 mm')), ('22 mm', 'z_hand')]
    neg = lambda q: [('-(%s)' % a, b) for a, b in q]
    pts = half + neg(half[::-1]) + neg(inner[::-1]) + inner
    body = one(prism(c, 'x', '-grip_w / 2', 'grip_w / 2', ('poly', pts), NEW, name='grip'), 'grip')
    gx, gz = ev('grip_w / 2'), ev('z_hand')
    chamfer(c, edges_where(body, lambda p, q, e: abs(abs(p.x) - gx) < 1e-5 and abs(p.x - q.x) < 1e-5 and max(p.z, q.z) > gz + 1e-4), '3 mm')
    prism(c, 'z', 'z_hand', 'z_hand + 11 mm', [circ('0 mm', '%s(%s)' % (sg, y), 'tap_d') for sg in ('', '-') for y in ('28 mm', '38 mm')], CUT, [body], 'holes for the bolts')


build_base()
build_lid()
build_centre()
build_label()
build_lock()
build_handle()
