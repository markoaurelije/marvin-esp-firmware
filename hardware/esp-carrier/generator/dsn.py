import pcbnew,sys,math
from pcbnew import ToMM, FromMM as MM, VECTOR2I_MM as V
b=pcbnew.LoadBoard(sys.argv[1])
ds=b.GetDesignSettings()
if sys.argv[2]=='export':
    print('classes',[str(n) for n in ds.m_NetSettings.GetNetclasses()], 'edge',ToMM(ds.m_CopperEdgeClearance))
    print(pcbnew.ExportSpecctraDSN(b,sys.argv[3]))
    sys.exit()
print(pcbnew.ImportSpecctraSES(b,sys.argv[3]))
# remove dangling track stubs left by the router
def key(p): return (round(p.x/1000),round(p.y/1000))
for it in range(6):
    ends={}
    for t in b.GetTracks():
        if t.GetClass()=='PCB_TRACK':
            for p in (t.GetStart(),t.GetEnd()): ends.setdefault((key(p),t.GetLayer()),[]).append(t)
    vias={key(t.GetPosition()) for t in b.GetTracks() if t.GetClass()=='PCB_VIA'}
    pads=[p for fp in b.GetFootprints() for p in fp.Pads()]
    rm=[]
    for t in b.GetTracks():
        if t.GetClass()!='PCB_TRACK': continue
        for p in (t.GetStart(),t.GetEnd()):
            k=key(p)
            if len(ends[(k,t.GetLayer())])>1 or k in vias: continue
            if any(pd.IsOnLayer(t.GetLayer()) and pd.HitTest(p) for pd in pads): continue
            rm.append(t); break
    for t in rm: b.Remove(t)
    print('removed dangling',len(rm))
    if not rm: break
# ---- GND zones ----
from pcbnew import VECTOR2I_MM as V
# GND zones both layers
for layer in (pcbnew.F_Cu,pcbnew.B_Cu):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet('GND'))
    ol=z.Outline(); ol.NewOutline()
    for (x,y) in [(100,112),(190,112),(190,154),(100,154)]: ol.Append(MM(x),MM(y))
    z.SetLocalClearance(MM(0.25)); z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.4))
    z.SetAssignedPriority(0)
    b.Add(z)

# ---- GND stitching vias ----
gnd=b.FindNet('GND')
edge=b.GetBoardEdgesBoundingBox()
outline=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(outline)
obs_pads=[]; obs_seg=[]; obs_crt=[]
for d_ in b.GetDrawings():
    if d_.GetLayer() in (pcbnew.B_SilkS,pcbnew.F_SilkS) and d_.GetClass()=='PCB_TEXT':
        bb=d_.GetBoundingBox(); obs_pads.append((ToMM(bb.GetX()),ToMM(bb.GetY()),ToMM(bb.GetRight()),ToMM(bb.GetBottom())))
for fp in b.GetFootprints():
    bb=fp.GetCourtyard(pcbnew.F_CrtYd).BBox(); obs_crt.append((ToMM(bb.GetX()),ToMM(bb.GetY()),ToMM(bb.GetRight()),ToMM(bb.GetBottom())))
    for p in fp.Pads():
        bb=p.GetBoundingBox(); obs_pads.append((ToMM(bb.GetX()),ToMM(bb.GetY()),ToMM(bb.GetRight()),ToMM(bb.GetBottom())))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); r=ToMM(t.GetWidth(pcbnew.F_Cu))/2; obs_seg.append((ToMM(p.x),ToMM(p.y),ToMM(p.x),ToMM(p.y),r))
    else:
        s,e=t.GetStart(),t.GetEnd(); obs_seg.append((ToMM(s.x),ToMM(s.y),ToMM(e.x),ToMM(e.y),ToMM(t.GetWidth())/2))
def dseg(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
R=0.3; CL=0.3
added=0
def free(x,y,skip_pad=None):
    if not all(outline.Contains(V(x+dx,y+dy)) for dx,dy in ((0.9,0),(-0.9,0),(0,0.9),(0,-0.9))): return False
    for (a,c,d,e) in obs_pads:
        if (a,c,d,e)==skip_pad: continue
        if a-R-CL<x<d+R+CL and c-R-CL<y<e+R+CL: return False
    for (x1,y1,x2,y2,w) in obs_seg:
        if dseg(x,y,x1,y1,x2,y2)<w+R+CL: return False
    return True
if False:
  pass
# 1) fan-out via next to each SMD GND pad
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname()!='GND' or p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD: continue
        px,py=ToMM(p.GetPosition().x),ToMM(p.GetPosition().y)
        done=False
        for r in (1.0,1.3,1.6,2.0,2.5):
            for k in range(16):
                a=2*math.pi*k/16; x=px+r*math.cos(a); y=py+r*math.sin(a)
                # track from pad to via must also be clear: check midpoint coarse
                if free(x,y) and all(dseg(x0,y0,px,py,x,y)>w+0.125+CL for (x0,y0,_x,_y,w) in [s for s in obs_seg if s[0]==s[2]] ):
                    ok=True
                    for (x1,y1,x2,y2,w) in obs_seg:
                        if x1==x2 and y1==y2: continue
                        # sample along new track
                        for t in (0.35,0.6,0.85):
                            if dseg(px+(x-px)*t,py+(y-py)*t,x1,y1,x2,y2)<w+0.125+CL: ok=False;break
                        if not ok: break
                    if not ok: continue
                    for (a1,c1,d1,e1) in obs_pads:
                        bbp=p.GetBoundingBox()
                        if abs(a1-ToMM(bbp.GetX()))<1e-6 and abs(c1-ToMM(bbp.GetY()))<1e-6: continue
                        for t in (0.5,0.75,1.0):
                            qx,qy=px+(x-px)*t,py+(y-py)*t
                            if a1-0.125-CL<qx<d1+0.125+CL and c1-0.125-CL<qy<e1+0.125+CL: ok=False;break
                        if not ok: break
                    if not ok: continue
                    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(gnd); b.Add(v)
                    t=pcbnew.PCB_TRACK(b); t.SetStart(p.GetPosition()); t.SetEnd(V(x,y)); t.SetWidth(MM(0.25)); t.SetLayer(pcbnew.F_Cu); t.SetNet(gnd); b.Add(t)
                    obs_seg.append((x,y,x,y,R)); obs_seg.append((px,py,x,y,0.125)); added+=1; done=True; break
            if done: break
print('fanout vias',added)
y=117.5
while y<149:
    x=104.5
    while x<183:
        ok=outline.Contains(V(x,y)) and all(math.hypot(x-cx,y-cy)>0 for cx,cy in [])
        if ok:
            # distance to edge
            for i in range(outline.OutlineCount()):
                pass
            if outline.Collide(pcbnew.VECTOR2I(V(x,y)),0) is False: ok=False
        if ok:
            # inside by margin: test 4 points
            for ddx,ddy in ((1.0,0),(-1.0,0),(0,1.0),(0,-1.0),(0.8,0.8),(-0.8,0.8),(0.8,-0.8),(-0.8,-0.8)):
                if not outline.Contains(V(x+ddx,y+ddy)): ok=False;break
        if ok:
            for (a,c,d,e) in obs_pads+obs_crt:
                if a-R-CL<x<d+R+CL and c-R-CL<y<e+R+CL: ok=False;break
        if ok:
            for (x1,y1,x2,y2,w) in obs_seg:
                if dseg(x,y,x1,y1,x2,y2)<w+R+CL: ok=False;break
        if ok:
            v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(gnd); v.SetViaType(pcbnew.VIATYPE_THROUGH)
            b.Add(v); obs_seg.append((x,y,x,y,R)); added+=1
        x+=3.0
    y+=3.0
print('stitch vias',added)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(sys.argv[4])
