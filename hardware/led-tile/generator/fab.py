# JLCPCB BOM + CPL from the board (front SMD parts that carry an LCSC number)
import sys; sys.path.insert(0,'/g')
import pcbnew, csv, collections, re
import design as D
LC={p['ref']:p['lcsc'] for p in D.parts}; LC.update({D.led_ref(c,r):D.LED['lcsc'] for c in range(D.COLS) for r in range(D.ROWS)})
b=pcbnew.LoadBoard('/w/marvin2_led_tile.kicad_pcb')
CORR={'SOT-23':180}      # KiCad footprint -> LCSC's footprint of the same part. The driver (C17348851) and the LED (C965828) need none. check.py compares them
key=lambda r:(lambda m:(m.group(1),int(m.group(2))))(re.match(r'([A-Z]+)(\d+)',r))
rows=[]; bom=collections.OrderedDict()
for fp in sorted(b.GetFootprints(),key=lambda f:key(f.GetReference())):
    ref=fp.GetReference(); lc=LC.get(ref,'')
    if not lc or fp.IsFlipped(): continue
    name=fp.GetFPID().GetLibItemName().wx_str(); rot=(fp.GetOrientationDegrees()+sum(v for k,v in CORR.items() if name.startswith(k)))%360; p=fp.GetPosition()
    rows.append([ref,'%.3fmm'%pcbnew.ToMM(p.x),'%.3fmm'%-pcbnew.ToMM(p.y),'Top','%g'%rot]); bom.setdefault((fp.GetValue(),name,lc),[]).append(ref)
with open('/h/fab/JLCPCB_CPL.csv','w',newline='') as f: w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']); w.writerows(rows)
with open('/h/fab/JLCPCB_BOM.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
    for (v,n,lc),refs in bom.items(): w.writerow([v,','.join(refs),n,lc])
print(len(rows),'placements',len(bom),'lines')
