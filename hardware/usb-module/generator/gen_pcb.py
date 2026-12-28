# Unrouted board of the module from design.py and placement.py
import sys, json, math
sys.path.insert(0,'/g')
import pcbnew
from pcbnew import VECTOR2I_MM as V, FromMM as MM
import design as D
from placement import *
from silk import text
OUT=sys.argv[1]; U=json.load(open('/t/refuuid.json')); PN=json.load(open('/t/padnets.json')); FP='/usr/share/kicad/footprints/'
b=pcbnew.BOARD(); b.SetCopperLayerCount(2); nets={}
def net(n):
    if n not in nets: nets[n]=pcbnew.NETINFO_ITEM(b,n); b.Add(nets[n])
    return nets[n]
for p in D.parts:
    lib,name=p['fp'].split(':'); fp=pcbnew.FootprintLoad(FP+lib+'.pretty',name); fp.SetFPID(pcbnew.LIB_ID(lib,name))
    fp.SetReference(p['ref']); fp.SetValue(p['val']); x,y,r=PCB[p['ref']]; b.Add(fp); fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(r)
    if p['ref'] in BOTTOM: fp.Flip(fp.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT); fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    fp.SetPath(pcbnew.KIID_PATH('/'+U['refs'][p['ref']]))
    f=pcbnew.PCB_FIELD(fp,len(fp.GetFields()),'LCSC'); f.SetText(p['lcsc']); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab); fp.AddField(f)
    t=fp.Reference(); t.SetTextSize(V(.8,.8)); t.SetTextThickness(MM(.15)); fp.Value().SetLayer(pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab)
    for pad in fp.Pads():
        n=pad.GetNumber()
        if n in PN.get(p['ref'],{}): pad.SetNet(net(PN[p['ref']][n]))
        if p['ref']=='J11' and n in ('A1','A12','B1','B12'): pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)      # carries the whole supply current
    if p['ref']=='J11':   # KiCad ships no 3D body for this socket. The GCT USB4105 has the same outline and front
        m=pcbnew.FP_3DMODEL(); m.m_Filename='${KICAD9_3DMODEL_DIR}/Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step'; fp.Models().clear(); fp.Add3DModel(m)
    if p['ref']=='J12': fp.Models().clear()      # wires, no pin header
    if p['ref'] in ('J11','J12'):                # their outline would run over the board edge and the pad names
        for g in fp.GraphicalItems():
            if g.GetLayer()==pcbnew.F_SilkS and g.GetClass()=='PCB_SHAPE': g.SetLayer(pcbnew.F_Fab)
    if p['ref']=='U11':                          # its upper line would touch the pad names; the triangle at pin 1 stays
        for g in fp.GraphicalItems():
            if g.GetLayer()==pcbnew.F_SilkS and g.GetShape()==pcbnew.SHAPE_T_SEGMENT and pcbnew.ToMM(g.GetStart().y)<y-4: g.SetLayer(pcbnew.F_Fab)
    if p['ref'] in HOLES:
        fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
        for g in fp.GraphicalItems():            # KiCad reserves room for a 6.4 mm washer. The bolt head is 5.5 mm
            if g.GetLayer()==pcbnew.F_CrtYd: g.SetEnd(V(x+2.75,y))
for h in HOLES:                                  # room for the screw heads
    k=pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetLayerSet(pcbnew.LSET.AllCuMask()); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowFootprints(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowCopperPour(False)
    o=k.Outline(); o.NewOutline()
    for i in range(24): o.Append(MM(PCB[h][0]+HOLE_KEEP*math.cos(i*math.pi/12)),MM(PCB[h][1]+HOLE_KEEP*math.sin(i*math.pi/12)))
    b.Add(k)
for i in range(4):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(.05)); s.SetStart(V(*OUTLINE[i])); s.SetEnd(V(*OUTLINE[(i+1)%4])); b.Add(s)
B=pcbnew.B_SilkS; T=lambda *a,**k: text(b,*a,**k)
NAMES=['GND','GO','EN','TXD','RXD','3V3','5V']
for i,n in enumerate(NAMES):
    x=PCB['J12'][0]+2.54*i; T(n,x,YT+3.45,.8,.15,w=.62); T(n,x,YT+3.75,1.0,.15,layer=B,w=.68)
T('wires to J3',CX,YT+5.3,.8,.15,layer=B); T('MarVin2',129.2,149.0,1.3,.2,layer=B); T('USB-C module',129.2,151.8,1.0,.15,layer=B); T('PL2303HXD   3.3 V',129.2,154.4,.8,.15,layer=B); T('rev %s   %s'%(D.REV,D.DATE[:7]),129.2,156.8,.8,.15,layer=B)
for r in ('TP31','TP32'): T('DTR' if r=='TP31' else 'RTS',PCB[r][0],PCB[r][1]+1.7,.9,.15,layer=B,w=.7)
b.Save(OUT); print('saved',len(D.parts),'parts',len(nets),'nets')
