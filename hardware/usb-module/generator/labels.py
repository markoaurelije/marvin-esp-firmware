# part names on free places, and the project settings (rules as on the carrier, wider tracks for the 5 V net)
import sys, json; sys.path.insert(0,'/g')
import pcbnew
from placement import *
if sys.argv[1]=='project':
    p=json.load(open(sys.argv[2])); p['meta']={'filename':'marvin2_usb_module.kicad_pro','version':3}
    p['net_settings']['netclass_patterns']=[{'netclass':c,'pattern':n} for c,n in (('GND','GND'),('Power3V3','+3V3'),('Power5V','VBUS'))]
    json.dump(p,open(sys.argv[2],'w'),indent=2); sys.exit()
from silk import place_refs
M=pcbnew.ToMM; b=pcbnew.LoadBoard(sys.argv[1]); obst=[]
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetLayer()==pcbnew.F_SilkS: q=d.GetBoundingBox(); obst.append((M(q.GetX()),M(q.GetY()),M(q.GetRight()),M(q.GetBottom())))
silk=[g for f in b.GetFootprints() for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_SilkS]
place_refs(b,(X0+.2,YT+.2,X1-.2,YB-.2),obst); 
for r in ['J12']+HOLES: b.FindFootprintByReference(r).Reference().SetVisible(False)
for g in silk: g.SetLayer(pcbnew.F_SilkS)      # place_refs hides an outline when the name goes inside the part
def put(r,x,y,a=0):
    t=b.FindFootprintByReference(r).Reference(); t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(pcbnew.VECTOR2I_MM(.75,.8)); t.SetTextThickness(pcbnew.FromMM(.13)); t.SetKeepUpright(False); t.SetTextAngleDegrees(a); t.SetPosition(pcbnew.VECTOR2I_MM(x,y))
put('Q31',115.7,147.6,90); put('C34',115.65,151.1,90); put('C33',136.35,153.2,90); put('R33',136.0,157.2,90); put('R35',136.35,160.75,90); put('C31',R,146.65); put('C32',136.35,150.9,90); put('J11',CX,YC+1.2); put('U12',CX-3.4,156.85); put('R31',L,158.95); put('R32',L,162.1); put('R36',L,155.55)
b.Save(sys.argv[1])
