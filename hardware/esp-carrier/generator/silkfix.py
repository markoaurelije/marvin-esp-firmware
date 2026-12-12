import pcbnew,sys
sys.path.insert(0,'/g')
from pcbnew import VECTOR2I_MM as V
b=pcbnew.LoadBoard(sys.argv[1])
import design as D
mv={'MarVin2 ESP Carrier':(165.3,127.6),'rev %s  %s'%(D.REV,D.DATE[:7]):(165.3,130.2),'ESP-12F / LM339 / AMS1117':(165.3,132.0),
    'DISPLAY':(124.5,131.4),'TOP':(124.5,132.8)}
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetText() in mv and d.GetLayer()==pcbnew.B_SilkS:
        d.SetPosition(V(*mv[d.GetText()]))
for d in b.GetDrawings():
    if d.GetClass()=='PCB_SHAPE' and d.GetLayer()==pcbnew.B_SilkS:
        bb=d.GetBoundingBox()
        if 116.0<pcbnew.ToMM(bb.GetX()) and pcbnew.ToMM(bb.GetRight())<120.0 and 124.0<pcbnew.ToMM(bb.GetY())<131: d.Move(V(6.5,0))
for fp in b.GetFootprints():
    if fp.GetReference() in ('J3','J4','J5','SW1','SW2','D2','R3','U3'):
        fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    for f in (fp.Reference(),fp.Value()):
        if f.GetLayer() in (pcbnew.F_Fab,pcbnew.F_SilkS) and f.IsMirrored(): f.SetMirrored(False)
b.Save(sys.argv[1])
