"""Export for printing. write_3mf() turns every object over, so that the face at its bed
height lies on the print bed, and keeps the filament number of each part. The printer
settings come from bambu_a1_settings.json: Bambu Lab A1, 0.4 mm nozzle, 0.20 mm Standard,
High Temp Plate, filament 1 = PLA Basic, filament 2 = PLA Translucent."""
import zipfile


def mesh_of(bodies, bed='z_face'):
    """One closed mesh from several bodies, in mm, turned over so that z = bed lies on 0."""
    zf = ev(bed) * 10
    V, T, seen = [], [], {}
    for b in bodies:
        k = b.meshManager.createMeshCalculator()
        k.setQuality(adsk.fusion.TriangleMeshQualityOptions.HighQualityTriangleMesh)
        m = k.calculate()
        P, I = m.nodeCoordinatesAsDouble, m.nodeIndices
        ids = []
        for i in range(0, len(P), 3):
            q = (round(P[i] * 10, 4), round(-P[i + 1] * 10, 4), round(zf - P[i + 2] * 10, 4))
            key = (b.name,) + q
            if key not in seen:
                seen[key] = len(V)
                V.append(q)
            ids.append(seen[key])
        for i in range(0, len(I), 3):
            t = (ids[I[i]], ids[I[i + 1]], ids[I[i + 2]])
            if len(set(t)) == 3:
                T.append(t)
    e = {}
    for a, b, c in T:
        for s in ((a, b), (b, c), (c, a)):
            e[s] = e.get(s, 0) + 1
    open_edges = sum(1 for (a, b), n in e.items() if e.get((b, a), 0) != n)
    return V, T, open_edges


def write_3mf(path, objects, settings):
    """objects: [(name, (x, y) on the bed, [(part name, bodies, filament number), ...], bed height), ...]
    The bed height is an expression; without it the front face lies down.
    settings: path of bambu_a1_settings.json."""
    res, items, cfg, inst, oid = [], [], [], [], 1
    for name, (px, py), parts, *bed in objects:
        comps, pc, ext = [], [], []
        for pn, bodies, fil in parts:
            V, T, bad = mesh_of(bodies, *bed)
            print('  %s / %s: %d triangles, open edges %d' % (name, pn, len(T), bad))
            ext += [(v[0], v[1]) for v in V]
            res.append('<object id="%d" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>' % (
                oid, ''.join('<vertex x="%g" y="%g" z="%g"/>' % v for v in V),
                ''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % t for t in T)))
            comps.append('<component objectid="%d" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' % oid)
            pc.append('<part id="%d" subtype="normal_part"><metadata key="name" value="%s"/><metadata key="extruder" value="%d"/></part>' % (oid, pn, fil))
            oid += 1
        x = px - (min(e[0] for e in ext) + max(e[0] for e in ext)) / 2
        y = py - (min(e[1] for e in ext) + max(e[1] for e in ext)) / 2
        res.append('<object id="%d" type="model"><components>%s</components></object>' % (oid, ''.join(comps)))
        items.append('<item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %g %g 0" printable="1"/>' % (oid, x, y))
        cfg.append('<object id="%d"><metadata key="name" value="%s"/><metadata key="extruder" value="%d"/>%s</object>' % (oid, name, parts[0][2], ''.join(pc)))
        inst.append('<model_instance><metadata key="object_id" value="%d"/><metadata key="instance_id" value="0"/></model_instance>' % oid)
        oid += 1
    H = '<?xml version="1.0" encoding="UTF-8"?>\n'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', H + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', H + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        # Bambu Studio only reads the filament numbers from files in its own dialect
        z.writestr('3D/3dmodel.model', H + '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021"><metadata name="Application">BambuStudio-02.00.00.00</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>%s</resources><build>%s</build></model>' % (''.join(res), ''.join(items)))
        z.writestr('Metadata/project_settings.config', open(settings).read())
        z.writestr('Metadata/model_settings.config', H + '<config>%s<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value=""/>%s</plate></config>' % (''.join(cfg), ''.join(inst)))


def write_step(path, name):
    o = [x for x in root.occurrences if x.component.name == name][0]
    m = design.exportManager
    m.execute(m.createSTEPExportOptions(path, o.component))


def bodies(name, part=''):
    o = [x for x in root.occurrences if x.component.name == name][0]
    return [b for b in o.component.bRepBodies if b.name.startswith(part)]


def export_case(case, settings):
    """Print file, STEP files and Fusion file of the case."""
    A, B_ = 'Front shell', 'Back part'
    write_3mf(case + '/print/marvin2_case.3mf', [
        (A, (75, 128), [('case colour', bodies(A, A), 1), ('transparent', bodies(A, 'transparent'), 2)]),
        (B_, (180, 128), [('case colour', bodies(B_), 1)], 'z_bi'),
        ('Spacers', (128, 60), [('case colour', bodies('Spacers'), 1)], '-(gap - spacer) / 2')], settings)
    for n in (A, B_, 'Spacers'):
        write_step(case + '/print/' + n.lower().replace(' ', '_') + '.step', n)
    m = design.exportManager
    m.execute(m.createFusionArchiveExportOptions(case + '/marvin2_case.f3d'))


def export_test(case, settings):
    """Print files of the front test and the thread test, after rebuild.py with WHAT = 'test'."""
    write_3mf(case + '/test-print/front_test.3mf', [
        ('%d coloured' % n, (128, 40 + 40 * n), [('coloured', bodies('Front test %d coloured' % n, 'coloured'), 1), ('transparent', bodies('Front test %d coloured' % n, 'transparent'), 2)])
        for n in (1, 2, 3)], settings)
    if any(o.component.name == 'Thread test posts' for o in root.occurrences):
        write_3mf(case + '/test-print/thread_test.3mf', [
            (n, at, [(n, bodies('Thread test ' + n), 1)], bed) for n, at, bed in (
                ('posts', (110, 128), 'z_face'), ('block', (155, 128), '0 mm'), ('strip', (110, 112), '0 mm'), ('rings', (110, 98), '0 mm'))], settings)
