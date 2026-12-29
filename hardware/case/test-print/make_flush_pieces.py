"""Two sets of nine test pieces that lie directly on the LEDs and cover the whole matrix:
1-3 coloured x 0/2/4 transparent layers of 0.2 mm. The second set has thin separators that
reach 0.6 mm down between the LEDs. Notches in the handling strip above the matrix, seen
from the front: left = coloured layers, right = transparent layers.
Coordinates: as on the print bed, front face down: x right, y down the tile (KiCad - 100).
Run: python3 make_flush_pieces.py"""
import json, math, os, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
L, R2 = .2, math.sqrt(.5)
X0, X1, Y0, Y1, TAB = .2, 85.55, 0., 29.5, -4.     # parts below the matrix start at y = 30.1
WALL, DEEP = .45, .6


def outline(c, t):
    p = [(X0, TAB)]
    for n, mid in ((c, 15), (t, 70)):
        for i in range(n):
            x = mid + 3 * (i - (n - 1) / 2)
            p += [(x - .6, TAB), (x - .6, TAB + 1.5), (x + .6, TAB + 1.5), (x + .6, TAB)]
    return p + [(X1, TAB), (X1, Y1), (X0, Y1)]


def triangles(p):
    cr = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    ix, out = list(range(len(p))), []
    while len(ix) > 3:
        for k in range(len(ix)):
            i, j, m = ix[k-1], ix[k], ix[(k+1) % len(ix)]
            a, b, c = p[i], p[j], p[m]
            if cr(a, b, c) > 1e-9 and not any(cr(a, b, p[q]) >= -1e-9 and cr(b, c, p[q]) >= -1e-9 and cr(c, a, p[q]) >= -1e-9
                                             for q in ix if q not in (i, j, m)):
                out.append((i, j, m)); ix.pop(k); break
        else:
            raise RuntimeError('triangulation failed')
    return out + [tuple(ix)]


def solid(p, z0, z1):
    n, f = len(p), triangles(p)
    t = [(a, c, b) for a, b, c in f] + [(a+n, b+n, c+n) for a, b, c in f]
    for i in range(n):
        j = (i + 1) % n
        t += [(i, j, j+n), (i, j+n, i+n)]
    e = [(q[k], q[(k+1) % 3]) for q in t for k in range(3)]
    assert len(set(e)) == len(e) and all((b, a) in set(e) for a, b in e), 'mesh not closed'
    return [(x, y, z) for z in (z0, z1) for x, y in p], t


def clip(p, q, m=.3):
    d, t0, t1 = (q[0]-p[0], q[1]-p[1]), 0., 1.
    for k, lo, hi in ((0, X0+m, X1-m), (1, Y0+m, Y1-m)):
        a, b = sorted(((lo-p[k])/d[k], (hi-p[k])/d[k]))
        t0, t1 = max(t0, a), min(t1, b)
    return ((p[0]+d[0]*t0, p[1]+d[1]*t0), (p[0]+d[0]*t1, p[1]+d[1]*t1)) if t1 > t0 else None


def separators():
    """Wall centre lines. u runs along the LEDs (upper left to lower right), v across."""
    led = [(2.625 + 3.5*c, 2.562 + 3.5*r) for r in range(8) for c in range(24)]
    uv = [((x+y)*R2, (x-y)*R2) for x, y in led]
    xy = lambda u, v: ((u+v)*R2, (u-v)*R2)
    h, seg = 3.5*R2, []
    vs = sorted({round(v, 4) for u, v in uv})
    for v in [vs[0]-h/2] + [q + h/2 for q in vs]:
        seg.append((xy(-100, v), xy(200, v)))                       # between neighbours side by side
    have = {(round(u, 2), round(v, 2)) for u, v in uv}
    for u, v in uv:
        if any(abs(a-u-2*h) < .05 and abs(b-v) < .05 for a, b in have):
            seg.append((xy(u+h, v-h/2), xy(u+h, v+h/2)))            # between neighbours end to end
    seg = [q for q in (clip(*q) for q in seg) if q and math.dist(*q) > .8]
    # clearance to LED bodies (3.2 x 1.6) and solder lands (4.2 x 1.4)
    worst = 9
    for (ax, ay), (bx, by) in seg:
        for k in range(101):
            x, y = ax+(bx-ax)*k/100, ay+(by-ay)*k/100
            for lx, ly in led:
                if abs(lx-x) + abs(ly-y) < 6:
                    du, dv = abs(x-lx+y-ly)*R2, abs(x-lx-y+ly)*R2
                    for a, b in ((1.6, .8), (2.1, .7)):
                        worst = min(worst, math.hypot(max(du-a, 0), max(dv-b, 0)) - WALL/2)
    print('%d separators, smallest gap to LEDs and solder %.2f mm' % (len(seg), worst))
    out = []
    for (ax, ay), (bx, by) in seg:
        n = math.dist((ax, ay), (bx, by)); dx, dy = (bx-ax)/n*WALL/2, (by-ay)/n*WALL/2
        out.append([(ax+dy, ay-dx), (bx+dy, by-dx), (bx-dy, by+dx), (ax-dy, ay+dx)])
    return out


def build(path, grid):
    res, items, cfg, inst, oid, k = [], [], [], [], 1, 0
    for t in (0, 2, 4):
        for c in (1, 2, 3):
            p, comps, parts, top = outline(c, t), '', '', (c+t)*L
            todo = [('coloured', 1, [solid(p, 0, c*L)])]
            if t:
                todo.append(('transparent', 2, [solid(p, c*L, top)]))
            if grid:
                todo.append(('separators', 1, [solid(q, top, top+DEEP) for q in grid]))
            for name, fil, shells in todo:
                v, f = [], []
                for a, b in shells:
                    f += [tuple(i+len(v) for i in q) for q in b]; v += a
                res.append('<object id="%d" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>' % (oid,
                    ''.join('<vertex x="%.4f" y="%.4f" z="%g"/>' % q for q in v), ''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % q for q in f)))
                comps += '<component objectid="%d"/>' % oid
                parts += '<part id="%d" subtype="normal_part"><metadata key="name" value="%s"/><metadata key="extruder" value="%d"/></part>' % (oid, name, fil)
                oid += 1
            res.append('<object id="%d" type="model"><components>%s</components></object>' % (oid, comps))
            items.append('<item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %g %g 0" printable="1"/>' % (oid, 12 + 92*(k % 2), 32 + 37*(k//2)))
            cfg.append('<object id="%d"><metadata key="name" value="%d coloured, %d transparent"/><metadata key="extruder" value="1"/>%s</object>' % (oid, c, t, parts))
            inst.append('<model_instance><metadata key="object_id" value="%d"/><metadata key="instance_id" value="0"/></model_instance>' % oid)
            oid += 1; k += 1
    s = json.load(open(HERE + '/../fusion/bambu_a1_settings.json'))
    s.update(wall_generator='arachne', wipe_tower_x=['205'], wipe_tower_y=['100'])   # arachne prints the thin walls
    H = '<?xml version="1.0" encoding="UTF-8"?>\n'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', H + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', H + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', H + '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021"><metadata name="Application">BambuStudio-02.00.00.00</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>%s</resources><build>%s</build></model>' % (''.join(res), ''.join(items)))
        z.writestr('Metadata/project_settings.config', json.dumps(s, indent=1))
        z.writestr('Metadata/model_settings.config', H + '<config>%s<plate><metadata key="plater_id" value="1"/>%s</plate></config>' % (''.join(cfg), ''.join(inst)))


build(HERE + '/front_test_flush.3mf', None)
build(HERE + '/front_test_flush_separators.3mf', separators())
