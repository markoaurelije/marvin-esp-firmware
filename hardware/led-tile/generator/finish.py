# Copper pours, ground stitching vias, silkscreen
import sys; sys.path.insert(0,'/g')
import pcbnew, math
from pcbnew import VECTOR2I_MM as V, FromMM as MM, ToMM
from placement import PCB, HOLES, HOLE_KEEP
b=pcbnew.LoadBoard(sys.argv[1]); F,B=pcbnew.F_Cu,pcbnew.B_Cu
def zone(net,layer,pts,prio):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(net)); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(MM(x),MM(y))
    z.SetLocalClearance(MM(.2)); z.SetMinThickness(MM(.25)); z.SetAssignedPriority(prio)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(MM(.25)); z.SetThermalReliefSpokeWidth(MM(.5)); b.Add(z); return z
strip=[(101,128.7),(187,128.7),(187,140.5),(101,140.5)]
zb,zf=zone('GND',B,strip,0),zone('GND',F,strip,0)
zone('+5V',F,[(101,129.3),(140.3,129.3),(140.3,131.6),(138.15,131.6),(138.15,134.7),(136.95,134.7),(136.95,130.9),(133.0,130.9),(133.0,131.6),(124.6,131.6),(124.6,140),(122.6,140),(122.6,133.2),(117,133.2),(116.2,132.4),(111,132.4),(110.2,133.2),(109.2,134.2),(101,134.2)],1)
fill=lambda: pcbnew.ZONE_FILLER(b).Fill(b.Zones())
fill()
# stitching: a via wherever both ground pours cover the spot with room to spare
from matrix import tracks
gnd=b.FindNet('GND'); done=[(t.GetPosition().x,t.GetPosition().y) for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND']
crt=[(f.GetReference(),f.GetCourtyard(pcbnew.F_CrtYd).BBox()) for f in b.GetFootprints() if not f.IsFlipped() and not f.GetReference().startswith('H')]
zp=[z.GetFilledPolysList(z.GetLayer()) for z in (zb,zf)]
def ok(x,y):
    if any(math.hypot(x-PCB[h][0],y-PCB[h][1])<HOLE_KEEP+.35 for h in HOLES): return False
    if any(bb.Contains(V(x,y)) for r,bb in crt): return False
    if any(math.hypot(MM(x)-a,MM(y)-c)<MM(1.9) for a,c in done): return False
    return all(p.Contains(V(x+.38*math.cos(k*math.pi/6),y+.38*math.sin(k*math.pi/6))) for p in zp for k in range(12))
n=0; vias=[]
for j in range(56):
    for i in range(420):
        x,y=102+.2*i,128.8+.2*j
        if ok(x,y): vias.append((x,y)); done.append((MM(x),MM(y)))
for x,y in vias:
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(.6)); v.SetDrill(MM(.3)); v.SetNet(gnd); b.Add(v)
print('stitching vias',len(vias))
for t in b.GetTracks(): t.SetLocked(False)
# ---- silkscreen
import design as D
from silk import text, line, poly, place_refs
BS=pcbnew.B_SilkS; obst=[]
def T(*a,**k):
    t=text(b,*a,**k); bb=t.GetBoundingBox()
    if t.GetLayer()!=BS: obst.append((ToMM(bb.GetX()),ToMM(bb.GetY()),ToMM(bb.GetRight()),ToMM(bb.GetBottom())))
T('MarVin2 LED tile',157.4,130.6,1.3,.2); T('rev %s   %s'%(D.REV,D.DATE[:7]),157.4,132.5,.9,.15)
T('MarVin2 LED tile',142.875,96.6,2.0,.3,layer=BS); T('rev %s   %s   IS31FL3733'%(D.REV,D.DATE[:7]),142.875,99.2,1.1,.17,layer=BS)
poly(b,[(122.0,95.0),(120.7,97.2),(123.3,97.2)],layer=BS); line(b,122.0,97.0,122.0,99.4,.3,layer=BS); T('TOP',125.4,97.4,1.1,.17,layer=BS)
T('IN',110.3,138.5,.9,.15,layer=BS); T('OUT',173.6,136.9,.9,.15,layer=BS)
for ref,y in (('J3',126.5),('J4',133.3)):
    f=b.FindFootprintByReference(ref)
    for pad in f.Pads():
        T({'GND':'GND','+5V':'5V','/SDA':'SDA','/SCL':'SCL'}[pad.GetNetname()],ToMM(pad.GetPosition().x),y,.8,.15,layer=BS,w=.7)
T('PREV PANEL',107.4,125.4,.8,.15,layer=BS); T('NEXT PANEL',180.4,126.4,.8,.15,layer=BS)
for r in ('JP1','JP2','JP3'):
    f=b.FindFootprintByReference(r); T(f.GetValue(),ToMM(f.GetPosition().x),137.4,.8,.15,layer=BS,w=.62)
T('I2C 0x50, or close one:',158.3,138.75,.8,.15,layer=BS)
REFS={'C6':(131.7,138.4),'R1':(134.0,136.45),'C2':(138.2,130.1),'C4':(134.0,133.6),'C3':(134.0,134.75),'U1':(147.6,130.9),'C10':(151.1,138.5)}      # the others find a free spot by themselves
place_refs(b,(102.5,128.9,185.5,139.3),obst,REFS)
fill(); b.Save(sys.argv[1]); print('finished')
