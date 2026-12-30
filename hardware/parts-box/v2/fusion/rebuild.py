"""Rebuild version 2 of the parts box in the active Fusion design.
Run it from a Fusion script with: exec(open(path).read(), {'HERE': <this folder>, 'WHAT': 'box'})
WHAT is 'new' (opens a new, empty design; run this first), 'box' (all parts), 'test' (rings for the test print,
after the box) or 'export' (print files, after both).
It only works in a design that 'new' has made, so it can't damage another one."""
import adsk.core, adsk.fusion

app = adsk.core.Application.get()
if WHAT == 'new':
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    d_ = adsk.fusion.Design.cast(app.activeProduct)
    d_.designType = adsk.fusion.DesignTypes.ParametricDesignType
    d_.attributes.add('partsbox', 'version', '2')
else:
    d_ = adsk.fusion.Design.cast(app.activeProduct)
    mark = d_ and d_.attributes.itemByName('partsbox', 'version')
    if not mark or mark.value != '2':
        raise RuntimeError('this is not a design for version 2; run WHAT = "new" first')
    g = {'__name__': 'box', 'HERE': HERE}

    def part(f):
        exec(compile(open(HERE + '/' + f).read(), f, 'exec'), g)

    part('../../../case/fusion/caselib.py')
    root, design = g['root'], g['design']
    design.timeline.moveToEnd()
    if WHAT != 'export':
        for o in list(root.occurrences):
            if WHAT == 'box' or o.component.name.startswith('Test '):
                o.deleteMe()
    part({'box': 'build_box.py', 'test': 'build_test.py', 'export': 'export.py'}[WHAT])
    bad = [design.timeline.item(i).name for i in range(design.timeline.count) if design.timeline.item(i).healthState in (1, 2)]
    print(WHAT, 'done | failed features:', bad, '| loose sketches:', g['LOOSE'])
    for o in root.occurrences:
        for b in o.component.bRepBodies:
            q, p = b.boundingBox.maxPoint, b.boundingBox.minPoint
            print('  %-16s %-12s %6.1f cm3, faces %4d, solid %s, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
                o.component.name, b.name, b.volume, b.faces.count, b.isSolid, p.x * 10, q.x * 10, p.y * 10, q.y * 10, p.z * 10, q.z * 10))
