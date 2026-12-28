# Carrier and module in one file: the finished carrier, unchanged, and the module 2 mm below it, held by two bridges with break-off holes.
# Used for the shared stencil. It can also be made as a board, but JLCPCB charges more for that than for two separate boards.
#   panel.py carrier.kicad_pcb module.kicad_pcb out.kicad_pcb out.kicad_pro
import sys, json, math
import pcbnew
from pcbnew import VECTOR2I_MM as V, FromMM as MM, ToMM as M
sys.path.insert(0,'/m')
from placement import X0,X1,YT,YB,OUTLINE,CX      # of the module
CAR,MOD,OUT,PRO=sys.argv[1:5]
a=pcbnew.LoadBoard(CAR); m=pcbnew.LoadBoard(MOD)
EDGE=YT-2.0                                       # lower edge of the carrier
TABS=[CX-3.8,CX+3.8]; TW=4.0                      # middle of the bridges, width. Near them are only bare pads and parts for the old tile
HOLE,PITCH,IN=0.5,0.85,0.1                        # break-off holes: their middle lies 0.1 mm inside the edge, so that no bumps stick out
# ---- outline: carrier + bridges + module, and the slot between the bridges
q=lambda p:(round(M(p.x),4),round(M(p.y),4)); segs=[(q(d.GetStart()),q(d.GetEnd())) for d in a.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts]
nxt=dict(segs); assert len(nxt)==len(segs); pts=[segs[0][0]]
while nxt[pts[-1]]!=pts[0]: pts.append(nxt[pts[-1]])
assert len(pts)==len(segs),'carrier outline is not one closed line'
low=[i for i,p in enumerate(pts) if abs(p[1]-EDGE)<1e-3]; assert len(low)==2 and pts[low[0]][0]>pts[low[1]][0],low      # runs from right to left
r,l=TABS[1]+TW/2,TABS[0]-TW/2
out=pts[:low[0]+1]+[(r,EDGE),(r,YT),(X1,YT),(X1,YB),(X0,YB),(X0,YT),(l,YT),(l,EDGE)]+pts[low[1]:]
slot=[(TABS[0]+TW/2,EDGE),(TABS[1]-TW/2,EDGE),(TABS[1]-TW/2,YT),(TABS[0]+TW/2,YT)]
for b in (a,m):
    for d in [d for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts]: b.Delete(d)
def clip(b,x0,y0,x1,y1):      # keeps the ground area of each board on its own board
    for z in b.Zones():
        if z.GetIsRuleArea(): continue
        z.Outline().RemoveAllContours(); o=z.Outline(); o.NewOutline()
        for p in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)): o.Append(MM(p[0]),MM(p[1]))
xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; clip(a,min(xs)-1,min(ys)-1,max(xs)+1,EDGE); clip(m,X0,YT,X1,YB)
# ---- the module's items, with their own net names
nets={}
def net(n):
    if n not in nets: nets[n]=pcbnew.NETINFO_ITEM(a,'USB_MODULE '+n); a.Add(nets[n])
    return nets[n]
for it in list(m.GetFootprints())+list(m.GetTracks())+list(m.GetDrawings())+list(m.Zones()):
    c=it.Duplicate(); src=[it] if isinstance(it,pcbnew.BOARD_CONNECTED_ITEM) else []; dst=[c] if src else []
    if it.GetClass()=='FOOTPRINT': src,dst=list(it.Pads()),list(c.Pads())
    names=[s.GetNetname() for s in src]; a.Add(c)
    for d,n in zip(dst,names):
        if n: d.SetNet(net(n))
        else: d.SetNetCode(0)
def loop(P):
    for i in range(len(P)):
        if math.dist(P[i],P[(i+1)%len(P)])<1e-6: continue
        s=pcbnew.PCB_SHAPE(a); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(.05)); s.SetStart(V(*P[i])); s.SetEnd(V(*P[(i+1)%len(P)])); a.Add(s)
loop(out); loop(slot)
# ---- break-off holes, and no copper around the bridges
f=pcbnew.FOOTPRINT(a); f.SetReference('BRIDGES'); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.SetPosition(V(CX,(EDGE+YT)/2)); f.SetAttributes(pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES); a.Add(f)
for t in TABS:
    for y in (EDGE-IN,YT+IN):
        for k in range(-2,3):
            p=pcbnew.PAD(f); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.F_Cu,pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(pcbnew.F_Cu,V(HOLE,HOLE)); p.SetDrillSize(V(HOLE,HOLE)); p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); f.Add(p); p.SetPosition(V(t+k*PITCH,y))
    k=pcbnew.ZONE(a); k.SetIsRuleArea(True); k.SetLayerSet(pcbnew.LSET.AllCuMask()); k.SetDoNotAllowCopperPour(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    o=k.Outline(); o.NewOutline()
    for p in ((-1,EDGE-.6),(1,EDGE-.6),(1,YT+.6),(-1,YT+.6)): o.Append(MM(t+p[0]*(TW/2+.3)),MM(p[1]))
    a.Add(k)
pcbnew.ZONE_FILLER(a).Fill(a.Zones()); a.Save(OUT)
p=json.load(open(CAR.replace('.kicad_pcb','.kicad_pro'))); p['meta']['filename']=PRO.split('/')[-1]; p['board']['design_settings']['rules']['min_hole_to_hole']=0.3      # the break-off holes are 0.35 mm apart
p['net_settings']['netclass_patterns']+=[{'netclass':c,'pattern':'USB_MODULE '+n} for c,n in (('GND','GND'),('Power3V3','+3V3'),('Power5V','VBUS'))]
json.dump(p,open(PRO,'w'),indent=2)
print('panel %.1f x %.1f mm'%(max(xs)-min(xs),YB-min(ys)),len(list(a.GetFootprints())),'parts')
