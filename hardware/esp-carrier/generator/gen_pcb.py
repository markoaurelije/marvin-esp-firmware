import sys, json
sys.path.insert(0,'/g')
import pcbnew
from pcbnew import VECTOR2I_MM as V, FromMM as MM
import design as D
from placement import PCB, BOTTOM, HOLES, HOLE_KEEP
OUT=sys.argv[1]
ref_u=json.load(open('/t/refuuid.json'))
PN=json.load(open('/t/padnets.json'))
b=pcbnew.BOARD()
b.SetCopperLayerCount(2)
FPDIR='/usr/share/kicad/footprints/'
nets={}
def net(n):
    if n not in nets:
        ni=pcbnew.NETINFO_ITEM(b,n); b.Add(ni); nets[n]=ni
    return nets[n]
for p in D.parts:
    lib,name=p['fp'].split(':')
    path='/w/MarVin2.pretty' if lib=='MarVin2' else FPDIR+lib+'.pretty'
    fp=pcbnew.FootprintLoad(path,name)
    fp.SetFPID(pcbnew.LIB_ID(lib,name))
    fp.SetReference(p['ref']); fp.SetValue(p['val'])
    x,y,r=PCB[p['ref']]
    b.Add(fp)
    fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(r)
    if p['ref'] in BOTTOM: fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetPath(pcbnew.KIID_PATH('/'+ref_u['refs'][p['ref']]))
    try:
        f=pcbnew.PCB_FIELD(fp,len(fp.GetFields()),'LCSC'); f.SetText(p['lcsc']); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab); fp.AddField(f)
    except Exception as e: print('field',e)
    # silk ref size
    rt=fp.Reference(); rt.SetTextSize(V(0.8,0.8)); rt.SetTextThickness(MM(0.15))
    fp.Value().SetLayer(pcbnew.F_Fab)
    for pad in fp.Pads():
        n=pad.GetNumber()
        if n in PN.get(p['ref'],{}): pad.SetNet(net(PN[p['ref']][n]))
    if p['ref']=='U5':   # KiCad 9 ships no VSSOP-10 body; MSOP-10 is the same 3x3 mm, 0.5 mm pitch outline
        o=fp.Models()[0]; m=pcbnew.FP_3DMODEL(); m.m_Filename=o.m_Filename.replace('VSSOP-10','MSOP-10')
        fp.Models().clear(); fp.Add3DModel(m)
# outline
# outline kept >=0.5 mm inside the tile outline (tile: x=102.746/105.746 left, sawtooth inner corners at x=184 right, y=150 bottom)
pts=[(106.5,116),(127.5,116),(127.5,123.5),(146.5,123.5),(146.5,116),(183.5,116),(183.5,149.5),(103.5,149.5),(103.5,141.5),(106.5,138.5)]
for i in range(len(pts)):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05))
    s.SetStart(V(*pts[i])); s.SetEnd(V(*pts[(i+1)%len(pts)])); b.Add(s)
# thin no-track strips along every edge: Freerouting ignores the 0.3 mm copper-to-edge rule
# (strip 0.15 mm + router clearance 0.2 mm >= 0.3 mm)
import math as _m
for i in range(len(pts)):
    (x1,y1),(x2,y2)=pts[i],pts[(i+1)%len(pts)]
    L=_m.hypot(x2-x1,y2-y1); nx,ny=-(y2-y1)/L,(x2-x1)/L; w=0.15
    ks=pcbnew.ZONE(b); ks.SetIsRuleArea(True); ks.SetLayerSet(pcbnew.LSET.AllCuMask()); ks.SetDoNotAllowTracks(True); ks.SetDoNotAllowVias(True)
    ks.SetDoNotAllowFootprints(False); ks.SetDoNotAllowPads(False); ks.SetDoNotAllowCopperPour(False)
    o=ks.Outline(); o.NewOutline()
    for (x,y) in [(x1,y1),(x2,y2),(x2+nx*w,y2+ny*w),(x1+nx*w,y1+ny*w)]: o.Append(MM(x),MM(y))
    b.Add(ks)
# keepout around antenna notch (keeps tracks/vias off the notch edges)
ko=pcbnew.ZONE(b); ko.SetIsRuleArea(True); ko.SetLayerSet(pcbnew.LSET.AllCuMask()); ko.SetDoNotAllowTracks(True); ko.SetDoNotAllowVias(True); ko.SetDoNotAllowFootprints(False); ko.SetDoNotAllowPads(False)
o=ko.Outline(); o.NewOutline()
for (x,y) in [(126.9,114),(147.1,114),(147.1,124.0),(126.9,124.0)]: o.Append(MM(x),MM(y))
b.Add(ko)
for h in HOLES:
    kh=pcbnew.ZONE(b); kh.SetIsRuleArea(True); kh.SetLayerSet(pcbnew.LSET.AllCuMask()); kh.SetDoNotAllowTracks(True); kh.SetDoNotAllowVias(True)
    kh.SetDoNotAllowFootprints(False); kh.SetDoNotAllowPads(False); kh.SetDoNotAllowCopperPour(False)
    o=kh.Outline(); o.NewOutline()
    for k in range(24): o.Append(MM(PCB[h][0]+HOLE_KEEP*_m.cos(k*_m.pi/12)),MM(PCB[h][1]+HOLE_KEEP*_m.sin(k*_m.pi/12)))
    b.Add(kh)
# (copper-pour keepout near the antenna is added after routing, in dsn.py finish)

from silk import *
B=pcbnew.B_SilkS
obst=[]
def T(*a,**k):
    t=text(b,*a,**k); bb=t.GetBoundingBox(); obst.append((pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetRight()),pcbnew.ToMM(bb.GetBottom()))); return t
fpd={f.GetReference():f for f in b.GetFootprints()}
# ---- top silk (component side, faces the tile) ----
T('v'+D.REV,174.6,147.6,0.8)
T('R10: ESP8266',157.4,136.9,0.8); T('R21: ESP32',157.4,139.6,0.8); T('fit only one',157.4,138.25,0.8)
# ---- bottom silk (visible side after assembly) ----
T('MarVin2 ESP Carrier',165.3,119.6,1.8,0.3,layer=B)
T('rev %s  %s'%(D.REV,D.DATE[:7]),165.3,122.4,1.0,0.15,layer=B)
T('ESP8266 or ESP32-C3',165.3,124.4,0.9,0.15,layer=B)
# display-top arrow
poly(b,[(124.5,124.6),(123.1,127.0),(125.9,127.0)],layer=B); line(b,124.5,126.8,124.5,130.0,0.3,layer=B)
T('DISPLAY',124.5,131.4,0.9,0.15,layer=B); T('TOP',124.5,132.8,0.9,0.15,layer=B)
# J1 / J2 pin names (read from the back), in the same two columns as the pins. J1's map sits above the header,
# because mounting hole H3 is beside it. Mirrored text: just='l' anchors the back-view left edge.
def pinmap(name,x_l,x_r,ys,y_title,rows,size=0.85,th=0.15,w=None):
    T(name,x_l,y_title,size,th,layer=B,just='l')
    for y,(o,e) in zip(ys,rows):
        T(o,x_l,y,size,th,layer=B,just='l',w=w); T(e,x_r,y,size,th,layer=B,just='r',w=w)
pinmap('TILE IN',111.6,106.8,[136.2,137.6,139.0],134.8,[('5V','LOAD'),('DIN','-'),('CLK','GND')],w=0.7)
pinmap('TILE OUT',176.9,171.9,[142.5,145.04,147.58],140.4,[('5V','-'),('SCL','SDA'),('-','GND')],w=0.7)
for ref in ('J1','J2'):
    f=fpd[ref]; p=f.GetPosition(); x0=pcbnew.ToMM(p.x); y0=pcbnew.ToMM(p.y)
    poly(b,[(x0-0.45,y0-2.05),(x0+0.45,y0-2.05),(x0,y0-1.5)],layer=B)

# GPIO map
T('GPIO MAP',136.6,129.4,1.1,0.2,layer=B)
T('8266',136.9,131.1,0.8,0.15,layer=B,just='l'); T('ESP32',133.1,131.1,0.8,0.15,layer=B,just='l')
for i,(nm,io,c3) in enumerate([('LOAD','IO16','IO2'),('DIN','IO13','IO5'),('CLK','IO14','IO3'),('SDA','IO4','IO18'),('SCL','IO5','IO19'),('1W','IO2','IO10')]):
    y=132.45+i*1.3
    T(nm,138.1,y,0.8,0.15,layer=B,just='r'); T(io,136.9,y,0.8,0.15,layer=B,just='l'); T(c3,133.1,y,0.8,0.15,layer=B,just='l')
T('Tile: bridge J_RTC to SDA',137.0,140.6+0.3,0.8,0.15,layer=B)
T('for RTC on OUT.3/OUT.4',137.0,141.9+0.3,0.8,0.15,layer=B)
T('USB-C MODULE (CH9102F)',156.6,142.6,0.85,0.15,layer=B)
for pad in fpd['J3'].Pads():
    p=pad.GetPosition(); T({'1':'GND','2':'GO','3':'EN','4':'TXD','5':'RXD','6':'3V3','7':'5V'}[pad.GetNumber()],pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)-2.0,0.8,0.15,layer=B,w=0.62)
T('5V IN >=2A',175.6,123.6,0.85,0.15,layer=B)
for pad in fpd['J4'].Pads():
    p=pad.GetPosition(); T({'1':'+','2':'-'}[pad.GetNumber()],pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)+2.2,1.0,0.16,layer=B)
for pad in fpd['J5'].Pads():
    p=pad.GetPosition(); T({'1':'3V3','2':'LDR','3':'IO','4':'GND'}[pad.GetNumber()],pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)-2.1,0.8,0.15,layer=B,w=0.62)
T('LIGHT SENSOR',135.7,143.45,0.9,0.16,layer=B)
# back-side buttons / LED
T('RST',124.5,140.1,1.0,0.16,layer=B); T('FLASH',164.0,140.7,1.0,0.16,layer=B); T('PWR',168.8,121.1,1.0,0.16,layer=B); T('K',171.2,118.3,0.8,0.15,layer=B)
T('ESP antenna',137.0,124.9,0.8,0.15,layer=B)
T('keep metal away',137.0,126.1,0.8,0.15,layer=B)
place_refs(b,(106.7,116.2,183.3,149.3),[o for o in obst])
b.Save(OUT)
print('saved', len(D.parts),'parts', len(nets),'nets')
