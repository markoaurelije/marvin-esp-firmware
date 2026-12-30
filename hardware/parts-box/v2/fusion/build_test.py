"""Rings for the test print, cut out of the finished base and lid: the hub with its notches and bolt holes, and
the middle of the lid with the click arms and the windows. The centre holder for the test is the real
one, print/2_holder.3mf. Whoever has a base of version 1 only needs the lid ring. Run it after the box."""
V1_TEST = open(HERE + '/../../fusion/build_test.py').read()
exec(compile(V1_TEST[:V1_TEST.index("b = body_of('Base')                       # closed position")], 'test print of version 1', 'exec'), globals())
