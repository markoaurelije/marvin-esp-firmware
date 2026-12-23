# tracks.py board.kicad_pcb dump|load tracks.json : routed tracks and vias as plain data, one item per line.
# The GND stitching and fan-out vias are not stored: dsn.py finish places them again.
import pcbnew,sys,json
from pcbnew import VECTOR2I as P, ToMM, FromMM as MM
b=pcbnew.LoadBoard(sys.argv[1]); mode,path=sys.argv[2:4]
L={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu}; r=lambda v:round(ToMM(v),4)
if mode=='dump':
    out=[]
    for t in b.GetTracks():
        n=t.GetNetname()
        if t.GetClass()=='PCB_VIA': p=t.GetPosition(); out.append([n,'via',r(t.GetWidth(pcbnew.F_Cu)),r(t.GetDrillValue()),r(p.x),r(p.y)])
        else: s,e=t.GetStart(),t.GetEnd(); out.append([n,'F' if t.GetLayer()==pcbnew.F_Cu else 'B',r(t.GetWidth()),r(s.x),r(s.y),r(e.x),r(e.y)])
    out.sort(key=str); open(path,'w').write('[\n'+',\n'.join(json.dumps(o) for o in out)+'\n]\n'); print('dumped',len(out))
else:
    for o in json.load(open(path)):
        net=b.FindNet(o[0])
        if net is None: raise SystemExit('unknown net '+o[0])
        if o[1]=='via':
            t=pcbnew.PCB_VIA(b); t.SetPosition(P(MM(o[4]),MM(o[5]))); t.SetWidth(MM(o[2])); t.SetDrill(MM(o[3]))
        else:
            t=pcbnew.PCB_TRACK(b); t.SetLayer(L[o[1]]); t.SetWidth(MM(o[2])); t.SetStart(P(MM(o[3]),MM(o[4]))); t.SetEnd(P(MM(o[5]),MM(o[6])))
        t.SetNet(net); t.SetLocked(True); b.Add(t)   # locked = Freerouting must not move it
    b.Save(sys.argv[1]); print('loaded',len(b.GetTracks()))
