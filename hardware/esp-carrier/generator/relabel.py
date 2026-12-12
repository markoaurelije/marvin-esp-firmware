# re-run reference placement on the routed board (no reroute)
import sys; sys.path.insert(0,'/g')
import pcbnew
from silk import place_refs
b=pcbnew.LoadBoard(sys.argv[1])
obst=[]; rm=[]
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetLayer()==pcbnew.F_SilkS:
        if d.GetText()=='J1': rm.append(d); continue
        bb=d.GetBoundingBox(); M=pcbnew.ToMM; obst.append((M(bb.GetX()),M(bb.GetY()),M(bb.GetRight()),M(bb.GetBottom())))
for d in rm: b.Remove(d)
for fp in b.GetFootprints():
    rt=fp.Reference()
    if fp.GetReference() not in ('J3','J4','J5','SW1','SW2','D2','R3','U3'): rt.SetLayer(pcbnew.F_SilkS); rt.SetTextSize(pcbnew.VECTOR2I_MM(0.8,0.8)); rt.SetTextThickness(pcbnew.FromMM(0.15))
place_refs(b,(106.7,116.2,183.3,149.3),obst)
for fp in b.GetFootprints():
    if fp.GetReference() in ('J3','J4','J5','SW1','SW2','D2','R3','U3'): fp.Reference().SetVisible(False)
b.Save(sys.argv[1])
b=pcbnew.LoadBoard(sys.argv[1])
for fp in b.GetFootprints():
    if fp.GetReference()=='R3': fp.Reference().SetPosition(pcbnew.VECTOR2I_MM(170.0,122.0))
b.Save(sys.argv[1])
b=pcbnew.LoadBoard(sys.argv[1])
for fp in b.GetFootprints():
    if fp.GetReference() in ('R12','R17'):
        for g in [g for g in fp.GraphicalItems() if g.GetLayer()==pcbnew.F_SilkS and g.GetClass()!='PCB_FIELD']: fp.Remove(g)
b.Save(sys.argv[1])
