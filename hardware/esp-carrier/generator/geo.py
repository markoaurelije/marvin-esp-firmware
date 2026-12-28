# geo.py board.kicad_pcb out.json : pads, tracks and keep-out areas as plain data for route.py
import pcbnew,sys,json
from pcbnew import ToMM as M
b=pcbnew.LoadBoard(sys.argv[1]); r=lambda v:round(M(v),4); L={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu}; pads=[]
for f in b.GetFootprints():
    for p in f.Pads():
        lay=[k for k in L if p.IsOnLayer(L[k])]; poly=[]
        if lay:
            s=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s,L[lay[0]],0,pcbnew.FromMM(.005),pcbnew.ERROR_OUTSIDE); o=s.Outline(0); poly=[(r(o.CPoint(i).x),r(o.CPoint(i).y)) for i in range(o.PointCount())]
        n=p.GetNetname()
        pads.append(dict(ref=f.GetReference(),num=p.GetNumber(),net=n,x=r(p.GetPosition().x),y=r(p.GetPosition().y),drill=r(p.GetDrillSize().x),F='F' in lay,B='B' in lay,poly=poly))
tr=[]
for t in b.GetTracks():
    n=t.GetNetname()
    if t.GetClass()=='PCB_VIA': q=t.GetPosition(); tr.append([n,'via',r(t.GetWidth(pcbnew.F_Cu)),r(t.GetDrillValue()),r(q.x),r(q.y)])
    else: s,e=t.GetStart(),t.GetEnd(); tr.append([n,'F' if t.GetLayer()==L['F'] else 'B',r(t.GetWidth()),r(s.x),r(s.y),r(e.x),r(e.y)])
z=[]
for a in b.Zones():
    if a.GetIsRuleArea() and a.GetDoNotAllowTracks(): o=a.Outline().Outline(0); z.append([(r(o.CPoint(i).x),r(o.CPoint(i).y)) for i in range(o.PointCount())])
json.dump(dict(pads=pads,tracks=tr,zones=z),open(sys.argv[2],'w')); print('pads',len(pads),'tracks',len(tr),'keep-outs',len(z))
