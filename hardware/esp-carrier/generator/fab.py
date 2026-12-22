# JLCPCB BOM + CPL from the board (top-side SMD parts that carry an LCSC number)
import sys; sys.path.insert(0,'/g')
import pcbnew, csv, collections, re
import design as D
LC={p['ref']:p['lcsc'] for p in D.parts}
b=pcbnew.LoadBoard('/w/marvin2_esp_carrier.kicad_pcb')
# D_SMA: 0 (JLC SMA land patterns match KiCad pad 1 = cathode); check in JLC's preview
CORR={'SOT-223':180,'SOT-23':180,'SOIC':270,'VSSOP-10':270}
def key(r): m=re.match(r'([A-Z]+)(\d+)',r); return (m.group(1),int(m.group(2)))
rows=[]; bom=collections.OrderedDict()
for fp in sorted(b.GetFootprints(),key=lambda f:key(f.GetReference())):
    lc=LC.get(fp.GetReference(),'')
    if not lc or fp.IsFlipped(): continue
    name=fp.GetFPID().GetLibItemName().wx_str()
    rot=fp.GetOrientationDegrees()
    for k,v in CORR.items():
        if name.startswith(k): rot+=v
    rot%=360
    p=fp.GetPosition()
    rows.append([fp.GetReference(),'%.3fmm'%pcbnew.ToMM(p.x),'%.3fmm'%-pcbnew.ToMM(p.y),'Top','%g'%rot])
    bom.setdefault((fp.GetValue(),name,lc),[]).append(fp.GetReference())
with open('/h/fab/JLCPCB_CPL.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']); w.writerows(rows)
with open('/h/fab/JLCPCB_BOM.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
    for (v,n,lc),refs in bom.items(): w.writerow([v,','.join(refs),n,lc])
print(len(rows),'placements',len(bom),'lines')
