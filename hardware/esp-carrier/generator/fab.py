# JLCPCB BOM + CPL from the board: the SMD parts that carry an LCSC number, without the ones only the old tile needs (those go to old_tile_parts.csv)
import sys; sys.path.insert(0,'/g')
import pcbnew, csv, collections, re
import design as D
LC={p['ref']:p['lcsc'] for p in D.parts}
b=pcbnew.LoadBoard('/w/marvin2_esp_carrier.kicad_pcb')
# D_SMA: 0 (JLC SMA land patterns match KiCad pad 1 = cathode); check in JLC's preview
CORR={'SOT-223':180,'SOT-23':180,'SOIC':270,'VSSOP-10':270}
# One BOM and CPL per module option. U1 is the module, LEAVE_OUT the strap resistor of the other option.
OPTIONS=[('','ESP-12F','C82891',{'R21'}), ('_ESP32','ESPC3-12-N4','C19949072',{'R10'})]
def key(r): m=re.match(r'([A-Z]+)(\d+)',r); return (m.group(1),int(m.group(2)))
for suffix,u1,u1_lcsc,leave_out in OPTIONS:
    rows=[]; bom=collections.OrderedDict()
    for fp in sorted(b.GetFootprints(),key=lambda f:key(f.GetReference())):
        ref=fp.GetReference(); val=fp.GetValue(); lc=LC.get(ref,'')
        if ref=='U1': val,lc=u1,u1_lcsc
        if not lc or fp.IsFlipped() or ref in leave_out or ref in D.OLD_TILE: continue
        name=fp.GetFPID().GetLibItemName().wx_str()
        rot=fp.GetOrientationDegrees()
        for k,v in CORR.items():
            if name.startswith(k): rot+=v
        rot%=360
        p=fp.GetPosition()
        rows.append([ref,'%.3fmm'%pcbnew.ToMM(p.x),'%.3fmm'%-pcbnew.ToMM(p.y),'Top','%g'%rot])
        bom.setdefault((val,name,lc),[]).append(ref)
    with open('/h/fab/JLCPCB_CPL%s.csv'%suffix,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']); w.writerows(rows)
    with open('/h/fab/JLCPCB_BOM%s.csv'%suffix,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
        for (v,n,lc),refs in bom.items(): w.writerow([v,','.join(refs),n,lc])
    print(u1,len(rows),'placements',len(bom),'lines')
old=collections.OrderedDict()
for p in D.parts:
    if p['ref'] in D.OLD_TILE: old.setdefault((p['val'],p['fp'].split(':')[1],p['lcsc'],p['note']),[]).append(p['ref'])
with open('/h/fab/old_tile_parts.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designator','Qty','Part','Footprint','LCSC','Note'])
    for (v,n,lc,note),refs in old.items(): w.writerow([','.join(refs),len(refs),v,n,lc,note])
