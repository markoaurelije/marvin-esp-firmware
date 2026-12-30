"""Print files (3MF) and STEP files. Every part is laid on the bed the way it is printed.
Printer settings: ../../case/fusion/bambu_a1_settings.json (Bambu Lab A1, 0.4 mm nozzle, 0.20 mm Standard,
PLA Basic), with the changes in CHANGE."""
import zipfile, json, math, os

OUT = os.path.normpath(HERE + '/..')
CHANGE = {'wall_generator': 'arachne', 'brim_type': 'no_brim', 'enable_prime_tower': '0'}
S = json.load(open(HERE + '/../../case/fusion/bambu_a1_settings.json'))
S.update(CHANGE)
# settings for single parts: solid plastic around the threads of the bolts, and a solid slider
OWN = {'Base': {'wall_loops': '3'}, 'Test base': {'wall_loops': '3'}, 'Lock slider': {'sparse_infill_density': '100%'}}


def mesh(name, flip=False, at=0, side=False):
    """Mesh of a part in mm, centred on its footprint, lowest point on 0. flip: upside down; side: on its side; at: turned by this angle."""
    b = [o for o in root.occurrences if o.component.name == name][0].component.bRepBodies
    if b.count != 1:
        raise RuntimeError('%s has %d bodies' % (name, b.count))
    k = b.item(0).meshManager.createMeshCalculator()
    k.setQuality(adsk.fusion.TriangleMeshQualityOptions.HighQualityTriangleMesh)
    m = k.calculate()
    P, I = m.nodeCoordinatesAsDouble, m.nodeIndices
    ca, sa = math.cos(math.radians(at)), math.sin(math.radians(at))
    V, T, seen, ids = [], [], {}, []
    for i in range(0, len(P), 3):
        x, y, z = P[i] * 10, P[i + 1] * 10, P[i + 2] * 10
        if flip:
            y, z = -y, -z
        if side:
            x, z = z, -x
        q = (round(x * ca - y * sa, 4), round(x * sa + y * ca, 4), round(z, 4))
        if q not in seen:
            seen[q] = len(V); V.append(q)
        ids.append(seen[q])
    for i in range(0, len(I), 3):
        t = (ids[I[i]], ids[I[i + 1]], ids[I[i + 2]])
        if len(set(t)) == 3:
            T.append(t)
    e = {}
    for t in T:
        for s in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            e[s] = e.get(s, 0) + 1
    bad = sum(1 for (a, b_), n in e.items() if e.get((b_, a), 0) != n)
    lo, hi = [min(v[j] for v in V) for j in range(3)], [max(v[j] for v in V) for j in range(3)]
    V = [(v[0] - (lo[0] + hi[0]) / 2, v[1] - (lo[1] + hi[1]) / 2, v[2] - lo[2]) for v in V]
    print('  %-16s %6d triangles, open edges %d, %.1f x %.1f x %.1f mm' % (name, len(T), bad, *[hi[j] - lo[j] for j in range(3)]))
    if bad:
        raise RuntimeError('open mesh')
    return V, T


def write(path, items, colour, more={}):
    """items: [(name, mesh, [(x, y), ...])]; each name is one object, placed once or more."""
    res, build, cfg, inst = [], [], [], []
    for oid, (name, (V, T), places) in enumerate(items, 1):
        res.append('<object id="%d" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>' % (
            oid, ''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % v for v in V), ''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % t for t in T)))
        own = ''.join('<metadata key="%s" value="%s"/>' % kv for kv in OWN.get(name, {}).items())
        cfg.append('<object id="%d"><metadata key="name" value="%s"/><metadata key="extruder" value="1"/>%s</object>' % (oid, name, own))
        for n, (x, y) in enumerate(places):
            build.append('<item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %g %g 0" printable="1"/>' % (oid, x, y))
            inst.append('<model_instance><metadata key="object_id" value="%d"/><metadata key="instance_id" value="%d"/></model_instance>' % (oid, n))
    st = dict(S, **more)
    for k, v in S.items():                   # one filament is enough
        if isinstance(v, list) and len(v) == 2 and k.startswith('filament_') and k not in ('filament_extruder_variant', 'filament_self_index'):
            st[k] = [v[0], v[0]]
    st['filament_colour'] = [colour, colour]
    h = '<?xml version="1.0" encoding="UTF-8"?>\n'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', h + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', h + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', h + '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021"><metadata name="Application">BambuStudio-02.00.00.00</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>%s</resources><build>%s</build></model>' % (''.join(res), ''.join(build)))
        z.writestr('Metadata/project_settings.config', json.dumps(st, indent=1))
        z.writestr('Metadata/model_settings.config', h + '<config>%s<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value=""/>%s</plate></config>' % (''.join(cfg), ''.join(inst)))
    print(' ', os.path.basename(path), sum(len(p) for _, _, p in items), 'pieces')


GREY, WHITE = '#8E9089', '#FFFFFF'
label = mesh('Label plate')
grid = [(20 + 29 * c, 20 + 15.5 * r) for r in range(7) for c in range(8)][:50]
write(OUT + '/print/1_base.3mf', [('Base', mesh('Base'), [(128, 128)])], GREY)
write(OUT + '/print/2_lid.3mf', [('Lid', mesh('Lid'), [(128, 128)])], GREY)
write(OUT + '/print/3_holder_and_lock.3mf', [('Centre holder', mesh('Centre holder'), [(105, 128)]), ('Lock slider', mesh('Lock slider', flip=True), [(172, 128)])], GREY)
write(OUT + '/print/4_white_plate_and_labels.3mf', [('Centre plate', mesh('Centre plate'), [(128, 190)]), ('Label plate', label, grid)], WHITE)
write(OUT + '/print/5_handle.3mf', [('Handle disc', mesh('Handle disc', flip=True), [(90, 70)]), ('Handle grip', mesh('Handle grip', side=True, at=90), [(128, 170)])], GREY,
      {'wall_loops': '4', 'sparse_infill_density': '25%'})      # it carries the whole stack
write(OUT + '/test-print/test_print.3mf', [
    ('Test base', mesh('Test base'), [(58, 70)]), ('Test lid', mesh('Test lid'), [(175, 70)]), ('Centre holder', mesh('Centre holder'), [(58, 175)]),
    ('Test stack ring', mesh('Test stack ring'), [(155, 185)]), ('Test lock', mesh('Test lock'), [(222, 157)]),
    ('Lock slider', mesh('Lock slider', flip=True), [(222, 195)]), ('Label plate', label, [(222, 220), (222, 237)])], GREY)
write(OUT + '/test-print/test_white_plate.3mf', [('Centre plate', mesh('Centre plate'), [(128, 128)])], WHITE)

m = design.exportManager
for n in ('Base', 'Lid', 'Centre holder', 'Centre plate', 'Label plate', 'Lock slider', 'Handle disc', 'Handle grip'):
    o = [x for x in root.occurrences if x.component.name == n][0]
    m.execute(m.createSTEPExportOptions(OUT + '/print/step/' + n.lower().replace(' ', '_') + '.step', o.component))
m.execute(m.createFusionArchiveExportOptions(OUT + '/marvin2_parts_box.f3d'))
