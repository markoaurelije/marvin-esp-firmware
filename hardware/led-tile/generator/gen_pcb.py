# Board from design.py (parts), placement.py (positions, outline) and matrix.py (tracks)
import sys, json
sys.path.insert(0,'/g')
import pcbnew
from pcbnew import VECTOR2I_MM as V, FromMM as MM
import design as D, matrix
from placement import PCB, BOTTOM, SLOTS, SLOT_KEEP, slot_poly, LED_ROT, led_xy, outline
OUT=sys.argv[1]; FPDIR='/usr/share/kicad/footprints/'
ref_u=json.load(open('/t/refuuid.json')); PN=json.load(open('/t/padnets.json'))
b=pcbnew.BOARD(); b.SetCopperLayerCount(2); nets={}
tb=b.GetTitleBlock(); tb.SetTitle('MarVin2 LED tile, 24 x 8, IS31FL3733'); tb.SetRevision(D.REV); tb.SetDate(D.DATE); b.SetTitleBlock(tb)
def net(n):
    if n not in nets: nets[n]=pcbnew.NETINFO_ITEM(b,n); b.Add(nets[n])
    return nets[n]
parts=[dict(p,pos=PCB[p['ref']]) for p in D.parts]
parts+=[dict(D.LED,ref=D.led_ref(c,r),pos=led_xy(c,r)+(LED_ROT,)) for r in range(D.ROWS) for c in range(D.COLS)]
for p in parts:
    lib,name=p['fp'].split(':'); fp=pcbnew.FootprintLoad('/w/MarVin2.pretty' if lib=='MarVin2' else FPDIR+lib+'.pretty',name)
    fp.SetFPID(pcbnew.LIB_ID(lib,name)); fp.SetReference(p['ref']); fp.SetValue(p['val']); b.Add(fp)
    x,y,r=p['pos']; fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(r)
    if p['ref'] in BOTTOM: fp.Flip(fp.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetPath(pcbnew.KIID_PATH('/'+ref_u['refs'][p['ref']]))
    if not p.get('bom',True): fp.SetAttributes(fp.GetAttributes()|pcbnew.FP_EXCLUDE_FROM_BOM)
    f=pcbnew.PCB_FIELD(fp,len(fp.GetFields()),'LCSC'); f.SetText(p['lcsc']); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab); fp.AddField(f)
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    for pad in fp.Pads():
        n=PN.get(p['ref'],{}).get(pad.GetNumber())
        if n: pad.SetNet(net(n))
pts=outline()
for a,c in zip(pts,pts[1:]+pts[:1]):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC if len(c)==4 else pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05))
    if len(c)==4: s.SetArcGeometry(V(*a[:2]),V(*c[2:]),V(*c[:2]))
    else: s.SetStart(V(*a[:2])); s.SetEnd(V(*c[:2]))
    b.Add(s)
for h in SLOTS:     # slots for the posts of the case: no tracks or vias close by (GND pour is allowed)
    k=pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetLayerSet(pcbnew.LSET.AllCuMask()); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True)
    k.SetDoNotAllowFootprints(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowCopperPour(False)
    o=k.Outline(); o.NewOutline()
    for x,y in slot_poly(h,SLOT_KEEP): o.Append(MM(x),MM(y))
    b.Add(k)
json.dump(matrix.tracks(),open('/t/matrix.json','w'))
b.Save(OUT); print('saved',len(parts),'parts',len(nets),'nets')
