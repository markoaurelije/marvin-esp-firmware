# re-run reference placement on the routed board (no reroute)
import sys; sys.path.insert(0,'/g')
import pcbnew
from silk import place_refs
from placement import *
b=pcbnew.LoadBoard(sys.argv[1])
obst=[(NOTCH[0]-.2,YT-3,NOTCH[1]+.2,NOTCH[2]+.2),(LDR_CUT[0]-.2,YT,LDR_CUT[1]+.2,LDR_CUT[2]+.2),(180.7,127.2,X1,132.5),(184,132,X1,YB)]
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetLayer()==pcbnew.F_SilkS:
        bb=d.GetBoundingBox(); M=pcbnew.ToMM; obst.append((M(bb.GetX()),M(bb.GetY()),M(bb.GetRight()),M(bb.GetBottom())))
for fp in b.GetFootprints():
    rt=fp.Reference()
    if fp.GetReference() not in BOTTOM: rt.SetLayer(pcbnew.F_SilkS); rt.SetTextSize(pcbnew.VECTOR2I_MM(0.8,0.8)); rt.SetTextThickness(pcbnew.FromMM(0.15))
place_refs(b,(X0+.2,YT+.2,X1-.2,YB-.2),obst)
for fp in b.GetFootprints():
    if fp.GetReference() in BOTTOM or fp.GetReference().startswith('H'): fp.Reference().SetVisible(False)
for r in BOTTOM: b.FindFootprintByReference(r).Value().SetLayer(pcbnew.B_Fab)
# no free spot beside these two: upright, in the gap to the next column
for r in ('R11','R12'):
    rt=b.FindFootprintByReference(r).Reference(); rt.SetLayer(pcbnew.F_SilkS); rt.SetVisible(True); rt.SetTextSize(pcbnew.VECTOR2I_MM(0.8,0.8)); rt.SetTextThickness(pcbnew.FromMM(0.12))
    rt.SetKeepUpright(False); rt.SetTextAngleDegrees(90); rt.SetPosition(pcbnew.VECTOR2I_MM(115.7,PCB[r][1]))
b.Save(sys.argv[1])
