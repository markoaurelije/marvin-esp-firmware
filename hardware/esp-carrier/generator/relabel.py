# re-run reference placement on the routed board (no reroute)
import sys; sys.path.insert(0,'/g')
import pcbnew
from silk import place_refs
from placement import BOTTOM
b=pcbnew.LoadBoard(sys.argv[1])
obst=[]; rm=[]
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetLayer()==pcbnew.F_SilkS:
        if d.GetText()=='J1': rm.append(d); continue
        bb=d.GetBoundingBox(); M=pcbnew.ToMM; obst.append((M(bb.GetX()),M(bb.GetY()),M(bb.GetRight()),M(bb.GetBottom())))
for d in rm: b.Remove(d)
for fp in b.GetFootprints():
    rt=fp.Reference()
    if fp.GetReference() not in BOTTOM: rt.SetLayer(pcbnew.F_SilkS); rt.SetTextSize(pcbnew.VECTOR2I_MM(0.8,0.8)); rt.SetTextThickness(pcbnew.FromMM(0.15))
place_refs(b,(106.7,116.2,183.3,149.3),obst)
for fp in b.GetFootprints():
    if fp.GetReference() in BOTTOM or fp.GetReference().startswith('H'): fp.Reference().SetVisible(False)
b.Save(sys.argv[1])
