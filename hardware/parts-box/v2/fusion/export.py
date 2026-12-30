"""Print files (3MF) and STEP files of version 2. Every part is laid on the bed the way it is printed.
The functions and the printer settings are those of version 1. The white plate, the labels and the lock slider
are printed from the files of version 1."""
V1_EXPORT = open(HERE + '/../../fusion/export.py').read().replace("HERE + '/../../case/", "HERE + '/../../../case/")
exec(compile(V1_EXPORT[:V1_EXPORT.index('GREY, WHITE =')], 'export of version 1', 'exec'), globals())
OWN.update({'Centre holder': {'wall_loops': '3'}, 'Screen stand': {'wall_loops': '3'}})   # solid plastic around the threads

GREY, WHITE, BLACK = '#8E9089', '#FFFFFF', '#000000'
write(OUT + '/print/1_lid.3mf', [('Lid', mesh('Lid'), [(128, 128)])], WHITE)
write(OUT + '/print/2_holder.3mf', [('Centre holder', mesh('Centre holder'), [(128, 128)])], BLACK)
write(OUT + '/print/3_screen_stand.3mf', [('Screen stand', mesh('Screen stand'), [(128, 75)]), ('Stand cover', mesh('Stand cover', flip=True), [(128, 180)])], BLACK)
write(OUT + '/print/4_base_with_channel.3mf', [('Base', mesh('Base'), [(128, 128)])], GREY)
write(OUT + '/test-print/lid_sensing.3mf', [('Test base', mesh('Test base'), [(65, 128)]), ('Test lid', mesh('Test lid'), [(185, 128)])], WHITE)

m = design.exportManager
for n in ('Base', 'Lid', 'Centre holder', 'Screen stand', 'Stand cover'):
    o = [x for x in root.occurrences if x.component.name == n][0]
    m.execute(m.createSTEPExportOptions(OUT + '/print/step/' + n.lower().replace(' ', '_') + '.step', o.component))
m.execute(m.createFusionArchiveExportOptions(OUT + '/marvin2_parts_box_v2.f3d'))
