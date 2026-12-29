"""The USB-C module (hardware/usb-module, rev 1.0) as one component with a body for each part.
load_module() makes it from the module's STEP file. place_module() puts it into the foot, with two
move features that follow the user parameters."""
PARTS = (('marvin2_usb_module_PCB', 'board'), ('USB_C', 'USB-C socket'), ('SSOP', 'chip PL2303HXD'), ('SOT-363', 'transistors Q31'),
         ('SOT-23', 'protection U12'), ('C_1206', 'capacitor'), ('R_1206', 'resistor'))
WIRES = [3.38 + 2.54 * k for k in (0, 1, 2, 3, 4, 6)]        # GND, GO, EN, TXD, RXD, 5V; 3V3 stays open


def load_module(path):
    """STEP file: x right, y towards the wires, z up, socket at the bottom. Here the socket looks away
    from the viewer, like in the clock: z towards the wires, y up, x = 0 in the middle."""
    tb, add = adsk.fusion.TemporaryBRepManager.get(), adsk.fusion.BooleanTypes.UnionBooleanType
    old = [o.fullPathName for o in root.occurrences]
    app.importManager.importToTarget2(app.importManager.createSTEPImportOptions(path), root)
    src = [o for o in root.occurrences if o.fullPathName not in old][0]
    P, parts = adsk.core.Point3D.create, []
    for o in root.allOccurrences:
        if o.fullPathName.startswith(src.fullPathName + '+') and o.bRepBodies.count:
            q = [tb.copy(b) for b in o.bRepBodies]
            for b in q[1:]:
                tb.booleanOperation(q[0], b, add)
            parts.append(([n for k, n in PARTS if o.component.name.startswith(k)][0], q[0]))
    board = dict(parts)['board']
    m = adsk.core.Matrix3D.create()                          # the file leaves out copper and solder mask
    m.translation = adsk.core.Vector3D.create(0, 0, .16 - board.boundingBox.maxPoint.z)
    k = tb.copy(board); tb.transform(k, m); tb.booleanOperation(board, k, add)
    for x in WIRES:                                          # assumed: 1 mm high above the board, 0.8 mm below it
        for z, h in ((.16, .1), (0, -.08)):
            parts.append(('solder joint (assumed)', tb.createCylinderOrCone(P(x / 10, -.18, z), .085, P(x / 10, -.18, z + h), .05)))
    q = board.boundingBox
    m.setWithArray([-1, 0, 0, (q.minPoint.x + q.maxPoint.x) / 2, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1])
    c = comp('USB module').component
    f = c.features.baseFeatures.add()
    f.name = 'from its STEP file'
    f.startEdit()
    for n, b in parts:
        tb.transform(b, m)
        c.bRepBodies.add(b, f)
    f.finishEdit()
    for b, (n, _) in zip(list(c.bRepBodies), parts):
        b.name = n
    src.deleteMe()


def place_module(y, z):
    """y, z: where the lower edge of the board on the side of the wires goes, as expressions."""
    o = [o for o in root.occurrences if o.component.name == 'USB module'][0]
    c = o.component
    M = c.features.moveFeatures
    if not M.count:
        what = adsk.core.ObjectCollection.createWithArray(list(c.bRepBodies))
        i = M.createInput2(what)
        i.defineAsRotate(c.xConstructionAxis.createForAssemblyContext(o), VI.createByString('tilt'))
        M.add(i).name = 'level with the desk'
        i = M.createInput2(what)
        i.defineAsTranslateXYZ(*[VI.createByString(e) for e in ('usb_cx', y, z)], True)
        M.add(i).name = 'into the foot'
    return c
