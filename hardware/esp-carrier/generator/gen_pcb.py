import sys, json
sys.path.insert(0,'/g')
import pcbnew
from pcbnew import VECTOR2I_MM as V, FromMM as MM
import design as D
from placement import PCB
OUT=sys.argv[1]
BOTTOM={'J3','J4','J5','SW1','SW2','D2','R3','U3'}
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
# (copper-pour keepout near the antenna is added after routing, in dsn.py finish)

from silk import *
B=pcbnew.B_SilkS
obst=[]
def T(*a,**k):
    t=text(b,*a,**k); bb=t.GetBoundingBox(); obst.append((pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetRight()),pcbnew.ToMM(bb.GetBottom()))); return t
fpd={f.GetReference():f for f in b.GetFootprints()}
# ---- top silk (component side, faces the tile) ----
T('v'+D.REV,180.8,148.0,0.8)
# ---- bottom silk (visible side after assembly) ----
T('MarVin2 ESP Carrier',165.3,119.6,1.8,0.3,layer=B)
T('rev %s  %s'%(D.REV,D.DATE[:7]),165.3,122.4,1.0,0.15,layer=B)
T('ESP-12F / LM339 / AMS1117',165.3,124.4,0.9,0.15,layer=B)
# display-top arrow
poly(b,[(124.5,124.6),(123.1,127.0),(125.9,127.0)],layer=B); line(b,124.5,126.8,124.5,130.0,0.3,layer=B)
T('DISPLAY',124.5,131.4,0.9,0.15,layer=B); T('TOP',124.5,132.8,0.9,0.15,layer=B)
# J1 / J2 pin tables (read from the back). One row per header row, on that pin row's y.
# Columns as seen from the back: odd name | odd no. | even no. | even name, then the pins.
# Numbers are the inner columns, names the outer ones. Widths are measured (proportional font).
# Mirrored back text: just='l' anchors the back-view left edge (text grows toward -X real),
# just='r' the back-view right edge (text grows toward +X real).
def table(name,hdr,x_r,rows,size=0.9,th=0.16,g_in=0.6,g_num=0.9,title_x=None):
    f=fpd[hdr]; y1=pcbnew.ToMM(f.GetPosition().y)
    W_on=max(text_w(b,o,size,th) for o,e in rows); W_en=max(text_w(b,e,size,th) for o,e in rows)
    W_n=max(text_w(b,str(n),size,th) for n in range(1,2*len(rows)+1))
    x_en=x_r+W_en                      # even name, view-left edge
    c_en=x_en+g_in+W_n/2               # even number, centre
    c_on=c_en+W_n+g_num                # odd number, centre
    x_on=c_on+W_n/2+g_in               # odd name, view-right edge
    for i,(o,e) in enumerate(rows):
        y=y1+i*2.54
        T(o,x_on,y,size,th,layer=B,just='r'); T(str(2*i+1),c_on,y,size,th,layer=B)
        T(str(2*i+2),c_en,y,size,th,layer=B); T(e,x_en,y,size,th,layer=B,just='l')
    T(name,title_x if title_x else x_on+W_on,y1-2.1,size,th,layer=B,just='l')
table('TILE IN','J1',108.6,[('+5V','LOAD'),('DIN','n.c.'),('CLK','GND')],title_x=119.0)
table('TILE OUT','J2',171.6,[('+5V','-'),('SCL','SDA'),('-','GND')])
for ref in ('J1','J2'):
    f=fpd[ref]; p=f.GetPosition(); x0=pcbnew.ToMM(p.x); y0=pcbnew.ToMM(p.y)
    poly(b,[(x0-0.45,y0-2.05),(x0+0.45,y0-2.05),(x0,y0-1.5)],layer=B)

# GPIO map
T('GPIO MAP',137.0,129.6,1.1,0.2,layer=B)
for i,(nm,io) in enumerate([('LOAD','IO16'),('DIN','IO13'),('CLK','IO14'),('SDA','IO4'),('SCL','IO5')]):
    T(nm,137.6,131.5+i*1.4,0.85,0.15,layer=B,just='r'); T(io,136.4,131.5+i*1.4,0.85,0.15,layer=B,just='l')
T('Tile: bridge J_RTC to SDA',137.0,140.6+0.3,0.8,0.15,layer=B)
T('for RTC on OUT.3/OUT.4',137.0,141.9+0.3,0.8,0.15,layer=B)
T('USB-C MODULE (CH9102F)',156.6,142.6,0.85,0.15,layer=B)
for pad in fpd['J3'].Pads():
    p=pad.GetPosition(); T({'1':'GND','2':'GO','3':'EN','4':'TXD','5':'RXD','6':'3V3','7':'5V'}[pad.GetNumber()],pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)-2.0,0.8,0.15,layer=B,w=0.62)
T('5V IN >=2A',178.5,122.4,0.85,0.15,layer=B)
for pad in fpd['J4'].Pads():
    p=pad.GetPosition(); T({'1':'+','2':'-'}[pad.GetNumber()],pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)+2.2,1.0,0.16,layer=B)
for pad in fpd['J5'].Pads():
    p=pad.GetPosition(); T({'1':'3V3','2':'LDR','3':'IO12','4':'GND'}[pad.GetNumber()],pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)+2.0,0.8,0.15,layer=B,w=0.62)
T('LIGHT SENSOR',112.8,122.9,0.9,0.16,layer=B)
# back-side buttons / LED
T('RST',124.5,140.1,1.0,0.16,layer=B); T('FLASH',164.0,140.7,1.0,0.16,layer=B); T('PWR',174.6,135.2,1.0,0.16,layer=B); T('R3 1k',176.6,138.2,0.9,0.15,layer=B); T('TEMP DS18B20',160.0,123.7,0.9,0.15,layer=B)
T('ESP antenna',137.0,124.9,0.8,0.15,layer=B)
T('keep metal away',137.0,126.1,0.8,0.15,layer=B)
place_refs(b,(106.7,116.2,183.3,149.3),[o for o in obst])
b.Save(OUT)
print('saved', len(D.parts),'parts', len(nets),'nets')
