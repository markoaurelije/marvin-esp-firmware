#!/usr/bin/env python3
"""Which part goes into which compartment. Reads the parts lists of the boards, checks that every part
has a compartment and that the quantities for 3 clocks fit, and writes compartments.csv and labels.txt
(one text per line, for the LetraTag). Run: python3 make_table.py"""
import csv, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
CLOCKS = 3

# ring, position, label, key in the lists (LCSC number or a name below), size of one part in mm
# (length, width, height, from the package, rounded up), tape (width, pitch; 0 = not in tape)
LAYOUT = [
    ('outer', 1, 'ESP32-C3', 'C19949072', (24, 16, 3.5), 0),
    ('outer', 2, '1F 5.5V', 'C30768635', (19.5, 19.5, 6.5), 0),
    ('outer', 3, 'USB-C', 'C165948', (9, 7.4, 3.3), (16, 12)),
    ('outer', 4, 'PL2303', 'C50734', (10.5, 8, 2), (16, 12)),
    ('outer', 5, '', None, None, 0),
    ('outer', 6, '', None, None, 0),
    ('outer', 7, 'IS31FL', 'C506251', (6, 6, 0.9), (16, 8)),
    ('outer', 8, '', None, None, 0),
    ('outer', 9, 'INA226', 'C49851', (5, 3.1, 1.1), (12, 8)),
    ('outer', 10, '', None, None, 0),
    ('outer', 11, 'LDL1117', 'C435835', (6.7, 7.3, 1.8), (12, 8)),
    ('outer', 12, 'DS18B20', 'DS18B20', (5, 6.2, 1.75), (12, 8)),
    ('outer', 13, 'SS34', 'C8678', (5.6, 2.9, 2.6), (12, 4)),
    ('outer', 14, 'Fuse 2A', 'C20812', (4.8, 3.5, 1.5), (12, 8)),
    ('outer', 15, 'Button', 'C318884', (6.5, 5.2, 1.6), (12, 8)),
    ('outer', 16, 'LDR', 'C10081', (36, 5.2, 2.5), 0),
    ('outer', 17, 'M3x5', 'M3x5', (8, 5.5, 5.5), 0),
    ('outer', 18, 'M3x8', 'M3x8', (8, 6, 6), 0),
    ('outer', 19, 'Feet', 'feet', (8, 8, 3), 0),
    ('outer', 20, 'LED white', 'C965828', (3.4, 1.7, 1.1), (8, 4)),
    ('outer', 21, 'LED white', 'C965828', (3.4, 1.7, 1.1), (8, 4)),
    ('outer', 22, 'LED white', 'C965828', (3.4, 1.7, 1.1), (8, 4)),
    ('outer', 23, '', None, None, 0),
    ('inner', 1, '0R1 1206', 'C188071', (3.3, 1.7, 0.7), (8, 4)),
    ('inner', 2, '27R 1206', 'C17946', (3.3, 1.7, 0.7), (8, 4)),
    ('inner', 3, '1k 1206', 'C4410', (3.3, 1.7, 0.7), (8, 4)),
    ('inner', 4, '1k5 1206', 'C26030', (3.3, 1.7, 0.7), (8, 4)),
    ('inner', 5, '4k7 1206', 'C17936', (3.3, 1.7, 0.7), (8, 4)),
    ('inner', 6, '10k 1206', 'C17902', (3.3, 1.7, 0.7), (8, 4)),
    ('inner', 7, '27k 1206', 'C17943', (3.3, 1.7, 0.7), (8, 4)),
    ('inner', 8, '47k 0805', 'C17713', (2.2, 1.4, 0.6), (8, 4)),
    ('inner', 9, '100k 0805', 'C149504', (2.2, 1.4, 0.6), (8, 4)),
    ('inner', 10, '100n 0805', 'C28233', (2.2, 1.4, 1.3), (8, 4)),
    ('inner', 11, '470n 0805', 'C13967', (2.2, 1.4, 1.3), (8, 4)),
    ('inner', 12, '1u 0805', 'C28323', (2.2, 1.4, 1.3), (8, 4)),
    ('inner', 13, '22u 0805', 'C98190', (2.2, 1.5, 1.45), (8, 4)),
    ('inner', 14, '100n 1206', 'C24497', (3.4, 1.8, 1.4), (8, 4)),
    ('inner', 15, '1u 1206', 'C1848', (3.4, 1.8, 1.8), (8, 4)),
    ('inner', 16, '22u 1206', 'C12891', (3.4, 1.8, 1.8), (8, 4)),
    ('inner', 17, 'LED green', 'C2297', (2.1, 1.4, 1.2), (8, 4)),
    # the smallest chips: an inner compartment is open in full, an outer one goes 18 mm on below the lid
    ('inner', 18, 'UMH3N', 'C62892', (2.2, 2.2, 1.1), (8, 4)),
    ('inner', 19, 'USBLC6', 'C2687116', (3, 3, 1.5), (8, 4)),
    ('inner', 20, 'XC6206', 'C5446', (3, 3, 1.3), (8, 4)),
    ('inner', 21, 'RX8111', 'C2929261', (3.4, 1.7, 1.1), (8, 4)),
] + [('inner', k, '', None, None, 0) for k in range(22, 24)]
NOT_IN_BOX = {'C5221411': 'cable'}

# compartments, from fusion/check.py: narrowest width, length at the top, length on the floor, depth, volume
ROOM = {'outer': (18.0, 26.5, 38.8, 22.4, 19.0), 'inner': (10.3, 28.5, 25.5, 22.4, 8.9)}
FILL = 0.4                                  # share of the volume that loose parts fill


def lists():
    parts = {}

    def add(key, n, text, board):
        p = parts.setdefault(key, {'text': text, 'on': [], 'n': 0})
        p['n'] += n
        if board not in p['on']:
            p['on'].append(board)
    rows = lambda f: list(csv.DictReader(open(HW + '/' + f, newline='')))
    for r in rows('led-tile/fab/JLCPCB_BOM.csv'):
        size = re.match(r'[CR]_(\d{4})_', r['Footprint'])
        add(r['LCSC Part #'], len(r['Designator'].split(',')), r['Comment'] + (' ' + size.group(1) if size else ''), 'LED tile')
    for r in rows('esp-carrier/fab/LCSC_parts_ESP32.csv'):
        add(r['LCSC Part Number'], int(r['Per board']), r['Description'], 'carrier')
    for r in rows('usb-module/fab/parts.csv'):
        if r['LCSC Part Number']:
            add(r['LCSC Part Number'], int(r['Per module']), r['Description'], 'USB module')
    if any('DS18B20' in r['Part'] for r in rows('esp-carrier/fab/hand_solder_parts.csv')):
        add('DS18B20', 1, 'DS18B20Z+, SO-8 (own stock)', 'carrier')
    add('M3x5', 4, 'bolt M3 x 5, cap head, DIN 912', 'case')            # hardware/case/README.md
    add('M3x8', 2, 'bolt M3 x 8, countersunk, DIN 7991', 'case')
    add('feet', 4, 'rubber feet, about 8 mm', 'case')
    return parts


def check(ring, n, size, tape, key):
    """How n parts are stored in one compartment, and whether they fit."""
    width, top, floor, depth, vol = ROOM[ring]
    a, b, h = size
    loose = n * a * b * h / 1000 / FILL <= vol and b <= width and a <= max(top, floor)
    if key == 'C30768635':                  # flat on top of each other
        return 'loose, flat', a <= width + 2.6 and n * h <= depth      # the disc lies where the ring is 20.6 mm wide
    if not tape:
        return 'loose', loose
    tw, pitch = tape
    if key == 'C965828':                    # on edge: one layer on the floor, a shorter one above it
        across = int(width / 1.5)           # 1.5 mm for each strip
        long_, short = int(floor // pitch), 8                          # 32.9 mm are free in the upper layer
        room = across * (long_ + short)
        return 'tape, %d strips of %d and %d of %d, on edge (room for %d)' % (across, long_, math.ceil((n - across * long_) / short), short, room), loose and n <= room
    per = max(1, int(24 // pitch))
    strips = math.ceil(n / per)
    thick = h + 0.5
    return 'tape, %d x %d' % (strips, min(per, n)), loose and tw <= width and strips * thick <= depth


parts = lists()
used, out, bad = set(), [], []
for ring, pos, label, key, size, tape in LAYOUT:
    if key is None:
        out.append([pos, ring, '', 'spare', '', '', '', '', '', ''])
        continue
    if key not in parts:
        sys.exit('not in any list: ' + key)
    p, share = parts[key], sum(1 for r in LAYOUT if r[3] == key)
    n = math.ceil(p['n'] * CLOCKS / share)
    how, ok = check(ring, n, size, tape, key)
    used.add(key)
    if not ok:
        bad.append(label)
    if len(label) > 9:
        bad.append('label too long: ' + label)
    out.append([pos, ring, label, p['text'], key if re.match(r'C\d+$', key) else '', ' + '.join(p['on']), p['n'], n, how, 'yes' if ok else 'NO'])
missing = [k for k in parts if k not in used and k not in NOT_IN_BOX]
if missing or bad:
    sys.exit('no compartment: %s; does not fit: %s' % (missing, bad))
if sorted((r[0], r[1]) for r in LAYOUT) != sorted((r, k) for r in ('inner', 'outer') for k in range(1, 24)):
    sys.exit('positions are not complete')
with open(HERE + '/compartments.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['Position', 'Ring', 'Label', 'Part', 'LCSC', 'Used on', 'Per clock', 'For %d clocks, in this compartment' % CLOCKS, 'Stored as', 'Fits'])
    w.writerows(out)
labels = [r[2] for r in LAYOUT if r[2]]
open(HERE + '/labels.txt', 'w').write('\n'.join(labels + ['CLOSED']) + '\n')
print('%d kinds of parts in %d compartments, %d spare, %d labels, longest %d characters. Everything fits.' % (
    len(used), len([r for r in LAYOUT if r[3]]), len([r for r in LAYOUT if not r[3]]), len(labels) + 1, max(map(len, labels))))
