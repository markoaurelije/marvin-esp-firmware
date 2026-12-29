"""Small helpers for building parameter-driven Fusion geometry.
Every sketch point is dimensioned from the origin with an expression, so the
model follows the user parameters.

Clock axes: x right, y up, z towards the viewer; z = 0 is the back of the LED tile.
Desk axes, turned by the tilt: h = height above the desk, b = distance behind the
front lower edge. User parameters h0 and f0 connect the two."""
import adsk.core, adsk.fusion, math

app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
VI = adsk.core.ValueInput
OPS = adsk.fusion.FeatureOperations
NEW, JOIN, CUT = OPS.NewBodyFeatureOperation, OPS.JoinFeatureOperation, OPS.CutFeatureOperation
HOR = adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
VER = adsk.fusion.DimensionOrientations.VerticalDimensionOrientation
LOOSE = []  # sketches that are not fully constrained


def param(name, expr, unit='mm', comment=''):
    p = design.userParameters.itemByName(name)
    if p:
        p.expression = expr
        if comment:
            p.comment = comment
    else:
        p = design.userParameters.add(name, VI.createByString(expr), unit, comment)
    return p


def ev(expr):
    """Value of a length expression in cm."""
    return design.unitsManager.evaluateExpression(expr, 'mm')


def comp(name):
    for o in list(root.occurrences):
        if o.component.name == name:
            o.deleteMe()
    o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    o.component.name = name
    return o


def _axis(axis):
    """Unit vector of an axis and how a coordinate on it reads from the model origin."""
    t = design.userParameters.itemByName('tilt').value if axis in 'hb' else 0
    v = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1),
         'h': (0, math.cos(t), math.sin(t)), 'b': (0, math.sin(t), -math.cos(t))}[axis]
    f = {'h': '(%s) + h0', 'b': '(%s) - f0'}.get(axis, '%s')
    return v, (lambda e: f % e)


def _dot(d, v):
    return d.x * v[0] + d.y * v[1] + d.z * v[2]


def base_plane(c, axis):
    if axis in 'xyz':
        return {'x': c.yZConstructionPlane, 'y': c.xZConstructionPlane, 'z': c.xYConstructionPlane}[axis]
    name = 'desk ' + axis
    p = c.constructionPlanes.itemByName(name)
    if p:
        return p
    v, _ = _axis(axis)
    for ang in ('tilt', '-tilt'):
        i = c.constructionPlanes.createInput()
        i.setByAngle(c.xConstructionAxis, VI.createByString(ang),
                     c.xYConstructionPlane if axis == 'b' else c.xZConstructionPlane)
        p = c.constructionPlanes.add(i)
        if abs(abs(_dot(p.geometry.normal, v)) - 1) < 1e-9:
            p.name = name
            p.isLightBulbOn = False
            return p
        p.deleteMe()
    raise RuntimeError('no plane for ' + axis)


def plane_at(c, axis, expr):
    b = base_plane(c, axis)
    v, f = _axis(axis)
    s = 1 if _dot(b.geometry.normal, v) > 0 else -1
    i = c.constructionPlanes.createInput()
    i.setByOffset(b, VI.createByString(f(expr) if s > 0 else '-(%s)' % f(expr)))
    p = c.constructionPlanes.add(i)
    p.isLightBulbOn = False
    return p, s


def _map(sk, others):
    """For each sketch direction: the axis it follows and its sign."""
    out = []
    for d in (sk.xDirection, sk.yDirection):
        k = max(others, key=lambda a: abs(_dot(d, _axis(a)[0])))
        w = _dot(d, _axis(k)[0])
        if abs(abs(w) - 1) > 1e-6:
            raise RuntimeError('sketch is not aligned with ' + k)
        out.append((k, 1 if w > 0 else -1))
    return out


def _fix(sk, pt, su, sv, eu, ev_, seen):
    """Dimension a point from the origin. A second point with the same expression is
    aligned with the first one, because Fusion refuses the repeated dimension."""
    o = sk.originPoint
    gc = sk.geometricConstraints
    for val, ex, ori in ((su, eu, HOR), (sv, ev_, VER)):
        align = gc.addVerticalPoints if ori == HOR else gc.addHorizontalPoints
        first = o if abs(val) < 1e-7 else seen.get((ori, ex))
        if first:
            try:
                align(first, pt)
            except RuntimeError as err:
                if 'OVER_CONSTRAINTS' not in str(err):
                    raise
            continue
        t = adsk.core.Point3D.create(pt.geometry.x + .1, pt.geometry.y + .1, 0)
        d = sk.sketchDimensions.addDistanceDimension(o, pt, ori, t)
        d.parameter.expression = ex if ev(ex) > 0 else '-(%s)' % ex
        seen[(ori, ex)] = pt


def sketch(c, axis, at, shapes, name=None):
    """shapes: ('poly', [(a, b), ...]) or ('circ', (a, b), diameter); a, b are the
    two other axes of the same set (x, y, z or x, h, b), given as expressions."""
    p, s = plane_at(c, axis, at)
    sk = c.sketches.add(p)
    sk.isComputeDeferred = True
    others = [a for a in ('xhb' if axis in 'hb' else 'xyz') if a != axis]
    m = _map(sk, others)
    o = sk.sketchToModelSpace(sk.originPoint.geometry)
    if any(abs(_dot(o, _axis(a)[0])) > 1e-6 for a in others):
        raise RuntimeError('sketch origin is off')
    seen = {}

    def uv(q):
        d = dict(zip(others, q))
        return [(sg * ev(_axis(a)[1](d[a])), _axis(a)[1](d[a])) for a, sg in m]
    for sh in shapes:
        if sh[0] == 'poly':
            q = [uv(v) for v in sh[1]]
            P = [adsk.core.Point3D.create(u[0], v[0], 0) for u, v in q]
            L = sk.sketchCurves.sketchLines
            first = L.addByTwoPoints(P[0], P[1])
            pts = [first.startSketchPoint, first.endSketchPoint]
            for k in range(2, len(P)):
                pts.append(L.addByTwoPoints(pts[-1], P[k]).endSketchPoint)
            L.addByTwoPoints(pts[-1], pts[0])
            for pt, (u, v) in zip(pts, q):
                _fix(sk, pt, u[0], v[0], u[1], v[1], seen)
        else:
            u, v = uv(sh[1])
            ci = sk.sketchCurves.sketchCircles.addByCenterRadius(
                adsk.core.Point3D.create(u[0], v[0], 0), ev(sh[2]) / 2)
            _fix(sk, ci.centerSketchPoint, u[0], v[0], u[1], v[1], seen)
            d = sk.sketchDimensions.addDiameterDimension(ci, adsk.core.Point3D.create(u[0] + .3, v[0] + .3, 0))
            d.parameter.expression = sh[2]
    sk.isComputeDeferred = False
    if not sk.isFullyConstrained:
        LOOSE.append('%s / %s' % (c.name, name or sk.name))
    sk.isLightBulbOn = False
    if name:
        sk.name = name
    return sk, s


def rect(a0, a1, b0, b1):
    return ('poly', [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])


def circ(a, b, d):
    return ('circ', (a, b), d)


def prism(c, axis, a, b, shapes, op=JOIN, bodies=None, name=None, ring=False):
    """Extrude shapes along an axis from coordinate a to b (expressions)."""
    if op == CUT and not bodies:
        raise ValueError('a cut without bodies would go through every part: %s' % name)
    sk, s = sketch(c, axis, a, shapes if isinstance(shapes, list) else [shapes], name)
    col = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        if ring and p.profileLoops.count < 2:
            continue
        col.add(p)
    i = c.features.extrudeFeatures.createInput(col, op)
    e = '(%s) - (%s)' % (b, a)
    i.setDistanceExtent(False, VI.createByString(e if s > 0 else '-(%s)' % e))
    if bodies:
        i.participantBodies = bodies
    f = c.features.extrudeFeatures.add(i)
    if name:
        f.name = name
    return f


def edges_where(body, fn):
    col = adsk.core.ObjectCollection.create()
    for e in body.edges:
        if fn(e.startVertex.geometry, e.endVertex.geometry, e):
            col.add(e)
    return col


def fillet(c, edges, r):
    i = c.features.filletFeatures.createInput()
    i.edgeSetInputs.addConstantRadiusEdgeSet(edges, VI.createByString(r), False)
    return c.features.filletFeatures.add(i)


def chamfer(c, edges, d):
    i = c.features.chamferFeatures.createInput2()
    i.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, VI.createByString(d), True)
    return c.features.chamferFeatures.add(i)


def appearance(name_part, key):
    a = design.appearances.itemByName(key)
    if a:
        return a
    for l in app.materialLibraries:
        if 'Appearance' in l.name:
            for x in l.appearances:
                if name_part.lower() == x.name.lower():
                    return design.appearances.addByCopy(x, key)
    raise RuntimeError('no appearance ' + name_part)
