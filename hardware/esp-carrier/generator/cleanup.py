import pcbnew,sys,re
from pcbnew import ToMM
path=sys.argv[1]
b=pcbnew.LoadBoard(path)
for it in range(5):
    pcbnew.WriteDRCReport(b,'/tmp/d.rpt',pcbnew.EDA_UNITS_MM,False)
    txt=open('/tmp/d.rpt').read()
    items=re.findall(r'\[(track_dangling|via_dangling)\][^\n]*\n[^\n]*\n\s*@\(([\d.]+) mm, ([\d.]+) mm\): (Track|Via) \[([^\]]*)\][^\n]*?(?:length ([\d.]+) mm)?\n',txt)
    rm=[]
    for kind,x,y,typ,net,L in items:
        x,y=float(x),float(y)
        for t in b.GetTracks():
            if t.GetNetname()!=net: continue
            if typ=='Via' and t.GetClass()=='PCB_VIA':
                p=t.GetPosition()
                if abs(ToMM(p.x)-x)<0.001 and abs(ToMM(p.y)-y)<0.001: rm.append(t)
            elif typ=='Track' and t.GetClass()=='PCB_TRACK':
                if L and abs(ToMM(t.GetLength())-float(L))>0.001: continue
                for p in (t.GetStart(),t.GetEnd(),t.GetCenter() if hasattr(t,'GetCenter') else t.GetStart()):
                    if abs(ToMM(p.x)-x)<0.002 and abs(ToMM(p.y)-y)<0.002: rm.append(t); break
    rm=list({id(t):t for t in rm}.values())
    print('cleanup removed',len(rm),'of',len(items))
    if not rm: break
    for t in rm: b.Remove(t)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(path)
