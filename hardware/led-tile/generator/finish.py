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
T('MarVin2 LED tile',125.6,134.2,1.5,.22,layer=BS); T('rev %s   %s'%(D.REV,D.DATE[:7]),125.6,136.4,1.0,.16,layer=BS)
poly(b,[(118.7,94.6),(117.6,96.4),(119.8,96.4)],layer=BS); line(b,118.7,96.2,118.7,97.4,.3,layer=BS); T('TOP',118.7,98.7,.9,.15,layer=BS)
# J3: above the pads, inside the carrier's cut-out (x up to 112.7, y 127.4 to 131.15) and beside the vias there. J4: below the pads
for ref,y,w,dx in (('J3',128.47,.55,{'GND':-.05,'+5V':.47,'/SDA':-.48}),('J4',133.3,.7,{})):
    f=b.FindFootprintByReference(ref)
    for pad in f.Pads():
        n=pad.GetNetname(); T({'GND':'GND','+5V':'5V','/SDA':'SDA','/SCL':'SCL'}[n],ToMM(pad.GetPosition().x)+dx.get(n,0),y,.8,.15,layer=BS,w=w)
T('CARRIER / PREV PANEL',109.0,125.9,.8,.15,layer=BS); T('NEXT PANEL',180.4,126.4,.8,.15,layer=BS)
for r in ('JP1','JP2','JP3'):
    f=b.FindFootprintByReference(r); T(f.GetValue(),ToMM(f.GetPosition().x),137.4,.8,.15,layer=BS,w=.62)
T('I2C 0x50, or close one:',158.3,138.75,.8,.15,layer=BS)
REFS={'C6':(131.7,138.4),'R1':(134.0,136.45),'C2':(138.2,130.1),'C1':(131.9,134.6),'C4':(132.3,130.05),'C3':(134.0,133.9),'U1':(147.6,130.9),'C10':(151.1,138.5)}      # the others find a free spot by themselves
place_refs(b,(102.5,128.9,185.5,139.3),obst,REFS)
fill(); b.Save(sys.argv[1]); print('finished')
