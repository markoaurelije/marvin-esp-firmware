import sys, json
sys.path.insert(0,'/g')
import pcbnew
from pcbnew import VECTOR2I_MM as V, FromMM as MM
import design as D
from placement import *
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
BODY={'SW1':'SW_XKB_TS-1187A-B-A-B','SW2':'SW_XKB_TS-1187A-B-A-B','F1':'Fuse_Ruilon_SMD1812P200TF'}   # from models.py: KiCad ships no 3D body for these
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
    if p['ref'] in BODY:
        m=pcbnew.FP_3DMODEL(); m.m_Filename='${KIPRJMOD}/MarVin2.3dshapes/'+BODY[p['ref']]+'.step'; fp.Models().clear(); fp.Add3DModel(m)
# outline, 0.5 mm or more inside the tile's outline at the sides, flush with it at the top and the bottom
pts=OUTLINE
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
for (x,y) in [(NOTCH[0]-.6,YT-2),(NOTCH[1]+.6,YT-2),(NOTCH[1]+.6,NOTCH[2]+.5),(NOTCH[0]-.6,NOTCH[2]+.5)]: o.Append(MM(x),MM(y))
b.Add(ko)
for h in HOLES:
    kh=pcbnew.ZONE(b); kh.SetIsRuleArea(True); kh.SetLayerSet(pcbnew.LSET.AllCuMask()); kh.SetDoNotAllowTracks(True); kh.SetDoNotAllowVias(True)
    kh.SetDoNotAllowFootprints(False); kh.SetDoNotAllowPads(False); kh.SetDoNotAllowCopperPour(False)
    o=kh.Outline(); o.NewOutline()
    for k in range(24): o.Append(MM(PCB[h][0]+HOLE_KEEP*_m.cos(k*_m.pi/12)),MM(PCB[h][1]+HOLE_KEEP*_m.sin(k*_m.pi/12)))
    b.Add(kh)
# (copper-pour keepouts are added after routing, in dsn.py finish)

from silk import text, line, poly
B=pcbnew.B_SilkS
T=lambda *a,**k: text(b,*a,**k)
fpd={f.GetReference():f for f in b.GetFootprints()}
def padnames(ref,names,dy,size=0.8,w=0.62):
    for pad in fpd[ref].Pads():
        p=pad.GetPosition(); T(names[pad.GetNumber()],pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)+dy,size,0.15,w=w)
# ---- parts side (visible from the back of the clock)
T('MarVin2 ESP Carrier',149.0,127.4,1.5,0.25); T('rev %s   %s'%(D.REV,D.DATE[:7]),149.0,129.5,0.9,0.15)
T('ESP8266: fit R10    ESP32-C3: fit R21    never both',149.0,131.5,0.8)
padnames('J3',{'1':'GND','2':'GO','3':'EN','4':'TXD','5':'RXD','6':'3V3','7':'5V'},-2.0); T('USB-C MODULE',150.2,133.6,0.8)
padnames('J6',{'1':'3V3','2':'IO','3':'GND'},2.0); T('IO12 (C3: IO4)',138.2,121.22,0.8,w=0.72)
padnames('J8',{'1':'+'},-2.1,1.0,0.9); T('1F CAP',134.6,133.4,0.8); padnames('J9',{'1':'-'},-2.1,1.0,0.9); T('1F CAP',118.1,133.7,0.8)
padnames('J7',{'1':'SCL','2':'SDA','3':'5V','4':'GND'},-2.2); T('NEW TILE',175.9,122.0,0.8)
T('OLD TILE ONLY',116.0,101.7,0.8); T('^ OLD TILE ONLY',115.2,132.2,0.8); T('OUT',129.0,131.4,0.8); T('IN >',175.0,133.2,0.8)
T('LDR',123.5,103.1,0.8)
T('RST',125.4,105.6,1.0,0.16); T('FLASH',125.4,113.6,1.0,0.16); T('PWR',186.0,103.6,0.8); T('K',183.4,105.6,0.8)
# ---- bare side (faces the tile)
T('MarVin2 ESP Carrier',150.2,112.0,1.8,0.3,layer=B); T('rev %s   %s'%(D.REV,D.DATE[:7]),150.2,114.6,1.0,0.15,layer=B)
T('THIS SIDE TO THE LED TILE',150.2,108.6,1.4,0.22,layer=B)
T('OLD TILE: headers on this side. NEW TILE: leave both empty',150.2,117.2,0.9,0.15,layer=B)
T('OUT',124.1,129.6,1.0,0.15,layer=B); T('IN',187.1,126.2,1.0,0.15,layer=B)
b.Save(OUT)
print('saved', len(D.parts),'parts', len(nets),'nets')
