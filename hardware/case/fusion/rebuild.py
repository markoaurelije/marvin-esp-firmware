"""Rebuild the case in the active Fusion design. Set HERE to this folder, BOARDS to the STEP
file with both boards, placed as in the clock (x right, y up, z = 0 at the back of the LED tile), and
MODULE to the STEP file of the USB module (hardware/usb-module/kicad/marvin2_usb_module.step).
Run it from a Fusion script with: exec(open(path).read(), {'HERE': ..., 'BOARDS': ..., 'MODULE': ..., 'WHAT': ...})
WHAT is 'boards' (import only), 'case' or 'test' (the front test print, after the case).
The case fits LED tile rev 2.3 (with slots) and carrier rev 2.1.
Add 'VERSION': 'nuts' to all of them for the older version with nuts instead of threads in the plastic. That
one fits LED tile rev 2.2 (with 3.2 mm holes).
Each takes about a minute in a new design; it gets slower the more often it runs in the same one."""
import adsk.core, adsk.fusion

VERSION = globals().get('VERSION', 'threads')
TEST = ('Front test', 'Thread test')
g = {'__name__': 'case', 'VERSION': VERSION}


def part(f):
    exec(compile(open(HERE + '/' + f).read(), f, 'exec'), g)


part('caselib.py')
part('usb_module.py')
root, design, app = g['root'], g['design'], g['app']
if not any(o.component.name.startswith('marvin2_') for o in root.occurrences):
    app.importManager.importToTarget2(app.importManager.createSTEPImportOptions(BOARDS), root)
design.timeline.moveToEnd()
if WHAT == 'boards' and not any(o.component.name == 'USB module' for o in root.occurrences):
    g['load_module'](MODULE)
if WHAT == 'boards':                # the 3D file shows LEDs 1.1 mm high, the real ones (XL-3216UWC) have 0.8 mm
    led = [o.component for o in root.allOccurrences if o.component.name.startswith('LED_1206')][0]
    h = led.bRepBodies.item(0).boundingBox.maxPoint.z
    if h > .081:
        col = adsk.core.ObjectCollection.createWithArray(list(led.bRepBodies))
        i = led.features.scaleFeatures.createInput(col, led.originConstructionPoint, adsk.core.ValueInput.createByReal(1))
        i.setToNonUniform(*[adsk.core.ValueInput.createByReal(v) for v in (1, 1, .08 / h)])
        led.features.scaleFeatures.add(i)
for o in list(root.occurrences):
    if not o.component.name.startswith('marvin2_') and o.component.name != 'USB module' and (WHAT == 'case' or o.component.name.startswith(TEST)):
        o.deleteMe()


def volumes():
    """Volume of every component that this step must not change."""
    mine = TEST if WHAT == 'test' else None
    v = {}
    for o in root.allOccurrences:
        n = o.fullPathName
        if (n.startswith('marvin2_') or mine) and not (mine and n.startswith(mine)):
            v[o.component.name + '/' + o.component.id] = round(sum(b.volume for b in o.component.bRepBodies), 7)
    return v


before = volumes()
if WHAT != 'boards':
    part('build_case.py' if WHAT == 'case' else 'build_test.py')
after = volumes()
changed = [k for k in before if after.get(k) != before[k]]
if changed or not all(v > 0 for k, v in after.items() if k.startswith('LED_1206')):
    raise RuntimeError('this step changed other parts: %s' % changed)
print(WHAT, 'done;', len(after), 'other components unchanged')
bad = [design.timeline.item(i).name for i in range(design.timeline.count) if design.timeline.item(i).healthState in (1, 2)]
print('failed features:', bad, '| loose sketches:', g['LOOSE'])
