"""Small test print, cut out of the finished parts: the middle of the base and of the lid (fit, clicks,
play), the slot of the closed position with the pocket for the lock below it, and the bottom ring of a
box above, to try the lugs. The centre holder, the white plate, the lock slider and two label plates
are printed with it as they are, so they can be used in the real box. Run it after the box."""
T = adsk.fusion.TemporaryBRepManager.get()
BO = adsk.fusion.BooleanTypes
P3 = adsk.core.Point3D.create
mm = lambda e: ev(e)
Z_CUT = mm('z_hub - 13 mm')               # the test hub is lower than the real one


def body_of(name):
    return T.copy([o for o in root.occurrences if o.component.name == name][0].component.bRepBodies.item(0))


def cyl(r, z0, z1):
    return T.createCylinderOrCone(P3(0, 0, z0), r, P3(0, 0, z1), r)


def box(x0, x1, y0, y1, z0, z1):
    b = adsk.core.OrientedBoundingBox3D.create(P3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
        adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), x1 - x0, y1 - y0, z1 - z0)
    return T.createBox(b)


def put(name, b):
    c = comp(name).component
    f = c.features.baseFeatures.add()
    f.startEdit()
    c.bRepBodies.add(b, f)
    f.finishEdit()
    for x in c.bRepBodies:
        x.name = name.lower()
    return c


b = body_of('Base')
T.booleanOperation(b, cyl(4.8, Z_CUT, 4), BO.IntersectionBooleanType)
T.booleanOperation(b, cyl(4.8, Z_CUT - .12, Z_CUT), BO.UnionBooleanType)
put('Test base', b)

b = body_of('Lid')
T.booleanOperation(b, cyl(5.4, 0, 4), BO.IntersectionBooleanType)
put('Test lid', b)

b = body_of('Base')                       # closed position: slot for a label plate or the slider, pocket below
T.booleanOperation(b, box(9.05, 12.6, -1.62, 1.62, 0, 2.36), BO.IntersectionBooleanType)
put('Test lock', b)

b = body_of('Base')                       # bottom ring of a box above
T.booleanOperation(b, cyl(4.6, 0, .5), BO.IntersectionBooleanType)
put('Test stack ring', b)
