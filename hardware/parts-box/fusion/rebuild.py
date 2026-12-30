"""Rebuild the parts box in the active Fusion design, a new empty one or one made by this script.
Run it from a Fusion script with: exec(open(path).read(), {'HERE': <this folder>, 'WHAT': 'box'})
WHAT is 'box' (all parts), 'test' (the small test print, after the box) or 'export' (print files, after both).
It uses the helpers of the clock case, ../../case/fusion/caselib.py."""
import adsk.core, adsk.fusion

MINE = ('Base', 'Lid', 'Centre holder', 'Centre plate', 'Label plate', 'Lock slider', 'Handle ', 'Test ')
g = {'__name__': 'box', 'HERE': HERE}


def part(f):
    exec(compile(open(HERE + '/' + f).read(), f, 'exec'), g)


part('../../case/fusion/caselib.py')
root, design = g['root'], g['design']
if root.bRepBodies.count or any(not o.component.name.startswith(MINE) for o in root.occurrences):
    raise RuntimeError('this design holds other parts; open a new empty design first')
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
        print('  %-14s %-12s %6.1f cm3, faces %4d, solid %s, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
            o.component.name, b.name, b.volume, b.faces.count, b.isSolid, p.x * 10, q.x * 10, p.y * 10, q.y * 10, p.z * 10, q.z * 10))
