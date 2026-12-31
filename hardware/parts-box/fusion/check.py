"""Checks in the model, after the box is built. Changes nothing. Run it from a Fusion script with:
exec(open(path).read(), {'HERE': <this folder>})"""
import adsk.core, adsk.fusion, math

g = {'__name__': 'box', 'HERE': HERE}
exec(compile(open(HERE + '/../../case/fusion/caselib.py').read(), 'caselib.py', 'exec'), g)
root, ev = g['root'], g['ev']
T = adsk.fusion.TemporaryBRepManager.get()
BO = adsk.fusion.BooleanTypes
P3, V3 = adsk.core.Point3D.create, adsk.core.Vector3D.create
mm = lambda e: ev(e) * 10
PART = {o.component.name: o.component.bRepBodies.item(0) for o in root.occurrences}
new = lambda n: T.copy(PART[n])
P = 360 / 24


def vol(a, b, op=BO.IntersectionBooleanType):
    """Volume of a and b together in mm3; a is used up."""
    T.booleanOperation(a, b, op)
    return a.volume * 1000 if a.faces.count else 0.0


def rot(b, deg):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(deg), V3(0, 0, 1), P3(0, 0, 0))
    T.transform(b, m)
    return b


def move(b, x, y, z):
    m = adsk.core.Matrix3D.create()
    m.translation = V3(x / 10, y / 10, z / 10)
    T.transform(b, m)
    return b


def cyl(r, z0, z1):
    return T.createCylinderOrCone(P3(0, 0, z0 / 10), r / 10, P3(0, 0, z1 / 10), r / 10)


def ring(r0, r1, z0, z1):
    a = cyl(r1, z0, z1)
    T.booleanOperation(a, cyl(r0, z0 - 1, z1 + 1), BO.DifferenceBooleanType)
    return a


zt, zl, zh = mm('z_top'), mm('z_lid'), mm('z_hub')
hub = mm('hub_r')

print('1. Parts in place, overlap in mm3 (0 = free)')
for a, b in (('Base', 'Lid'), ('Base', 'Centre holder'), ('Lid', 'Centre holder'), ('Lid', 'Centre plate')):
    print('   %-14s %-14s %.3f' % (a, b, vol(new(a), new(b))))
print('   Centre holder / Centre plate %.3f (6 ribs, meant to grip)' % vol(new('Centre holder'), new('Centre plate')))

print('2. Lid turning a full click, overlap with base and holder; the nubs bend away')
worst = 0
no_nub = new('Lid')
T.booleanOperation(no_nub, cyl(hub + mm('lid_gap') - .05, 0, 40), BO.DifferenceBooleanType)
lifted = move(T.copy(no_nub), 0, 0, mm('lid_play') - .001)
for k in range(0, 31):
    a = k * P / 30
    worst = max(worst, vol(rot(T.copy(no_nub), a), PART['Base']), vol(rot(T.copy(lifted), a), PART['Base']), vol(rot(T.copy(lifted), a), PART['Centre holder']))
print('   without the nubs, lying and lifted: %.4f' % worst)
for a in (0, 1, 2, 3, 4, 7.5):
    print('   nubs at %4.1f deg: overlap %.3f' % (a, vol(rot(new('Lid'), a), PART['Base'])))

print('3. Which compartments the opening uncovers, area in mm2')
slab = ring(mm('r_in1') - .5, mm('x_in - z_top') + .5, zt - .5, zt - .4)          # just below the lid
void = T.copy(slab)
T.booleanOperation(void, PART['Base'], BO.DifferenceBooleanType)
lid2 = T.copy(ring(mm('r_in1') - 5, mm('lid_r') + 5, zl - .4, zl - .1))
hole = T.copy(lid2)                                                                   # where the lid is open
T.booleanOperation(hole, PART['Lid'], BO.DifferenceBooleanType)
T.booleanOperation(hole, ring(mm('r_in1') - .4, mm('open_r2') + .6, 0, 40), BO.IntersectionBooleanType)      # not the arms, not the notch of the lock
move(hole, 0, 0, (zt - .6) - (zl - .4))
print('   opening %.0f mm2, all compartments %.0f mm2' % (hole.volume * 1e3 / .3, void.volume * 1e4))
area = lambda deg: vol(rot(T.copy(hole), deg), void) * 10
print('   closed: %.3f' % area(0))
for d in (.2, .4, .5, .6, .7, .8, 1):
    print('   closed, lid %.1f deg off (%.2f mm at the rim): %.3f / %.3f' % (d, math.radians(d) * mm('open_r2'), area(d), area(-d)))
A = [area(k * P) for k in range(1, 24)]
print('   positions 1 to 23: %.0f to %.0f mm2' % (min(A), max(A)))
other = 0
for k in range(1, 24):
    h = rot(T.copy(hole), k * P)
    T.booleanOperation(h, void, BO.IntersectionBooleanType)
    for f in h.vertices:
        q = f.geometry
        d = (math.degrees(math.atan2(q.y, q.x)) - k * P + 180) % 360 - 180
        other = max(other, abs(d))
print('   farthest uncovered point from the middle of the position: %.2f deg (limit %.2f)' % (other, P / 2))

print('4. Lid on the walls')
print('   lies on the walls: gap %.2f mm; box upside down: %.2f mm' % (mm('z_top') - zt, mm('lid_play')))
print('   overlap of lid and outer wall %.2f mm, inner wall %.2f mm' % (mm('lid_r') - mm('x_in - z_top'), 1.4))

print('5. Label plates in their slots, overlap in mm3')
lab = T.copy(PART['Label plate'])
nub = T.copy(lab)
T.booleanOperation(lab, T.createBox(adsk.core.OrientedBoundingBox3D.create(P3(15 + ev('lab_w') + .5, .5, .06), V3(1, 0, 0), V3(0, 1, 0), 1, 3, 1)), BO.DifferenceBooleanType)
xs, zs, c45 = ev('x_s'), ev('z_s'), math.sqrt(.5)


def placed(b, s, n=.01, at=P, bottom=0):
    """Plate on the slope, s mm above the lower end of the slot, n mm off its floor, position at / 15 degrees."""
    m = adsk.core.Matrix3D.create()                       # plate x -> +y (reads from outside), y -> up the slope
    ex, ey, ez = V3(0, 1, 0), V3(-c45, 0, c45), V3(c45, 0, c45)
    o = P3(xs + (n / 10) * c45 - (s / 10) * c45, 0, zs + (n / 10) * c45 + (s / 10) * c45)
    o = P3(o.x + bottom / 10 * c45, -(15 + ev('lab_w') / 2), o.z - bottom / 10 * c45)
    m.setWithCoordinateSystem(o, ex, ey, ez)
    b = T.copy(b)
    T.transform(b, m)
    return b if at is None else rot(b, at)


h = mm('lab_h')
print('   lower %.4f, upper %.4f' % (vol(placed(lab, .05), PART['Base']), vol(placed(lab, h + .15), PART['Base'])))
print('   with nub: %.3f (spring, bends by %.2f mm)' % (vol(placed(nub, .05), PART['Base']), mm('spring - 2 * lab_side')))
w = 0
for s in range(0, 45, 1):
    b = placed(lab, .05 + s)
    w = max(w, vol(T.copy(b), PART['Lid']), vol(T.copy(b), rot(new('Lid'), P)), vol(T.copy(b), rot(new('Lid'), P / 2)), vol(T.copy(b), PART['Centre holder']), vol(T.copy(b), PART['Base']))
print('   sliding up out of the slot, over the lid: %.4f' % w)
print('   gap between lid edge and labels: %.2f mm' % ((mm('x_s + z_s') - mm('lid_r') - zt) * c45))

print('6. Lock slider in the closed position, overlap in mm3')
z0 = mm('z_stack')
upper = move(new('Base'), 0, 0, z0)                                        # the box above
no_arm = T.copy(PART['Lock slider'])                                       # without its springy nubs
play = ev('lock_side - lab_side')
for x in (15 + play - .5, 15 + ev('lab_w') - play + .5):
    T.booleanOperation(no_arm, T.createBox(adsk.core.OrientedBoundingBox3D.create(P3(x, 3 + ev('lock_y'), .06), V3(1, 0, 0), V3(0, 1, 0), 1, .4, 1)), BO.DifferenceBooleanType)
lock = lambda s, b=no_arm: placed(b, s, .01, 0, 30)
s1, s2 = mm('lock_s1'), mm('lock_s2')
w = max(vol(lock(k * .5 + .05), PART[n]) for k in range(int(s2 * 2) + 1) for n in ('Base', 'Lid', 'Centre holder'))
print('   sliding all the way, own box, lid closed: %.4f; box above: %.4f' % (w, max(vol(lock(k * .5 + .05), upper) for k in range(int(s2 * 2) + 1))))
for s in (.05, s1, s2):
    print('   pushed up %4.1f mm: nub %.3f; lid 1 deg off %.2f, 15 deg off %.1f; box above lifted 1 mm %.2f, turned 1 deg %.2f' % (
        s, vol(lock(s, PART['Lock slider']), PART['Base']), vol(lock(s), rot(new('Lid'), 1)), vol(lock(s), rot(new('Lid'), P)),
        vol(lock(s), move(T.copy(upper), 0, 0, 1)), vol(lock(s), rot(T.copy(upper), 1))))
print('   nubs, overlap with the slot while it slides (0 = free): ' + ', '.join('%.1f mm %.2f' % (s, vol(lock(s, PART['Lock slider']), PART['Base'])) for s in (.05, .4, 1, 2.2, 4, s1, 5, 5.5, 6.5, 7, 8, 9, 10, 11, 11.5, 12, 12.8, s2, 13.6, 14, 14.5, 15)))
print('   each arm bends by %.2f mm' % mm('lock_n - lock_side'))
first = [s / 4 for s in range(0, 60) if vol(lock(s / 4), rot(new('Lid'), P)) > .01]
print('   with the lid open it stops after %.2f mm' % (first[0] if first else -1))
out = [s / 4 for s in range(int(s2 * 4), 120) if vol(lock(s / 4), PART['Lid']) > .01]
far = [s / 20 for s in range(int(s2 * 20), 400) if vol(lock(s / 20), upper) > .01]
print('   below another box it stops after %.2f mm' % (far[0] if far else -1))
print('   with the lid closed it stops after %.2f mm, so it can not come out (last click %.1f mm)' % (out[0] if out else -1, s2))

print('7. Box above, overlap in mm3')
for n in ('Base', 'Lid', 'Centre holder', 'Centre plate'):
    print('   standing, turned home: %-14s %.4f' % (n, vol(T.copy(upper), PART[n])))
low = [vol(rot(move(T.copy(upper), 0, 0, k), -60), PART['Centre holder']) for k in (0, 1, 2, 3, 4)]
print('   lowered at -60 deg (at +60 deg): %.4f (%.2f)' % (max(low), vol(rot(T.copy(upper), 60), PART['Centre holder'])))
print('   turned from -60 to 0 deg: %.4f' % max(vol(rot(T.copy(upper), -a), PART[n]) for a in range(0, 61, 5) for n in ('Centre holder', 'Lid', 'Base')))
print('   turned past home by 1 / 2 / 3 deg: %s' % ', '.join('%.3f' % vol(rot(T.copy(upper), a), PART['Centre holder']) for a in (1, 2, 3)))
print('   lifted by 0.2 / 0.5 / 1 mm: %s' % ', '.join('%.3f' % vol(move(T.copy(upper), 0, 0, a), PART['Centre holder']) for a in (.2, .5, 1)))

print('8. Carrying handle, overlap in mm3')
disc, grip = PART['Handle disc'], PART['Handle grip']
print('   standing: ' + ', '.join('%s %.4f' % (n, vol(new(n), disc)) for n in ('Base', 'Lid', 'Centre holder', 'Centre plate', 'Handle grip')))
print('   lowered at -60 deg: %.4f' % max(vol(rot(move(T.copy(disc), 0, 0, k), -60), PART['Centre holder']) for k in (0, 1, 2, 3, 4)))
print('   turned home: %.4f; past home by 1 deg: %.3f' % (max(vol(rot(T.copy(disc), -a), PART[n]) for a in range(0, 61, 5) for n in ('Centre holder', 'Lid', 'Base')), vol(rot(T.copy(disc), 1), PART['Centre holder'])))
print('   lifted by 0.2 / 0.5 / 1 mm: ' + ', '.join('%.3f' % vol(move(T.copy(disc), 0, 0, a), PART['Centre holder']) for a in (.2, .5, 1)))
print('   lock slider sliding all the way: %.4f; pushed up, handle turned back by 1 deg: %.2f' % (max(vol(lock(k * .5 + .05), disc) for k in range(int(s2 * 2) + 1)), vol(lock(s2), rot(T.copy(disc), -1))))
print('   lid turning below it, lock down: %.4f' % max(vol(rot(new('Lid'), a), disc) for a in range(0, 360, 5)))

print('9. Bolts M4 x 8, countersunk (head 8 mm wide, 2.3 mm high, 8 mm long in all)')


def bolt(x, y, top, up=1):
    q = lambda d: P3(x / 10, y / 10, (top - up * d) / 10)
    b = T.createCylinderOrCone(q(0), .4, q(.3), .4)
    T.booleanOperation(b, T.createCylinderOrCone(q(.3), .4, q(2.3), .2), BO.UnionBooleanType)
    T.booleanOperation(b, T.createCylinderOrCone(q(2.3), .2, q(8), .2), BO.UnionBooleanType)
    return b


a = math.radians(P / 2)
top = zh + mm('bolt_t') - .15              # an 8 mm head sinks a little deeper than the wide recess
b = bolt(mm('bolt_r') * math.cos(a), mm('bolt_r') * math.sin(a), top)
core = (8 - mm('bolt_t') + .15) * math.pi * (2 ** 2 - (mm('tap_d') / 2) ** 2)
print('   holder: overlap %.4f; hub: %.2f, thread alone %.2f; white plate %.4f, %.1f mm above the head' % (vol(T.copy(b), PART['Centre holder']), vol(T.copy(b), PART['Base']), core, vol(T.copy(b), PART['Centre plate']), mm('z_plate') - top))
tap = T.createCylinderOrCone(P3(mm('bolt_r') * math.cos(a) / 10, mm('bolt_r') * math.sin(a) / 10, 1.3), ev('tap_d') / 2 - .001, P3(mm('bolt_r') * math.cos(a) / 10, mm('bolt_r') * math.sin(a) / 10, zh / 10), ev('tap_d') / 2 - .001)
print('   the hole in the hub goes through: %.4f in the way' % vol(tap, PART['Base']))
top = z0 + mm('cave') + 1.15
for y in (28, 38, -28, -38):
    b = bolt(0, y, top, -1)
    print('   handle at %3d mm: disc %.4f, grip %.2f' % (y, vol(T.copy(b), disc), vol(T.copy(b), grip)))

print('10. Sizes')
f = lambda r: 2 * r * math.sin(math.radians(P / 2)) - mm('wall')
print('   outer ring %.1f to %.1f mm wide at the top, %.1f mm long there, %.1f mm at the floor' % (f(mm('r_out1')), f(mm('x_in - z_top')), mm('x_in - z_top - r_out1'), mm('x_low - scoop - r_out1 - 1.5 mm')))
print('   inner ring %.1f to %.1f mm wide, %.1f mm long; depth %.1f mm' % (f(mm('r_in1')), f(mm('r_in2')), mm('r_in2 - r_in1'), zt - mm('floor_t')))
for n, r0, r1 in (('inner', mm('r_in1'), mm('r_in2')), ('outer', mm('r_out1'), mm('x_low'))):
    v = ring(r0, r1, mm('floor_t'), zt)
    T.booleanOperation(v, PART['Base'], BO.DifferenceBooleanType)
    keep = v.volume
    if n == 'outer':                                       # leave out the room outside the slope
        cone = T.createCylinderOrCone(P3(0, 0, mm('x_in - x_low') / 10), mm('x_low') / 10, P3(0, 0, zt / 10), mm('x_in - z_top') / 10)
        T.booleanOperation(cone, cyl(mm('x_low'), 0, mm('x_in - x_low')), BO.UnionBooleanType)
        T.booleanOperation(v, cone, BO.IntersectionBooleanType)
        keep = v.volume
    print('   one compartment of the %s ring: %.1f cm3' % (n, keep / 23))
print('   height with the ring %.1f, with the holder %.1f mm; corners at %.1f mm' % (mm('z_ring'), mm('z_rim'), mm('r_max') / math.cos(math.radians(P / 2))))
