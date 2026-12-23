import pcbnew,sys,math
from pcbnew import ToMM, FromMM as MM, VECTOR2I_MM as V
b=pcbnew.LoadBoard(sys.argv[1])
ds=b.GetDesignSettings()
if sys.argv[2]=='export':
    # keep new tracks out of the strip below the antenna (only in the router's copy, never saved to the board)
    ka=pcbnew.ZONE(b); ka.SetIsRuleArea(True); ka.SetLayerSet(pcbnew.LSET.AllCuMask()); ka.SetDoNotAllowTracks(True); ka.SetDoNotAllowVias(True)
    ka.SetDoNotAllowFootprints(False); ka.SetDoNotAllowPads(False); ka.SetDoNotAllowCopperPour(False)
    o=ka.Outline(); o.NewOutline()
    for (x,y) in [(127.4,124),(146.6,124),(146.6,126.6),(127.4,126.6)]: o.Append(MM(x),MM(y))
    b.Add(ka)
    print('classes',[str(n) for n in ds.m_NetSettings.GetNetclasses()], 'edge',ToMM(ds.m_CopperEdgeClearance))
    print(pcbnew.ExportSpecctraDSN(b,sys.argv[3]))
    sys.exit()
if sys.argv[2]=='import':
    print(pcbnew.ImportSpecctraSES(b,sys.argv[3])); b.Save(sys.argv[4]); sys.exit()
if sys.argv[2]=='clean':
    # one pass: remove dangling track stubs left by the router (run repeatedly, fresh process each time)
    def key(p): return (round(p.x/1000),round(p.y/1000))
    pads=[p for fp in b.GetFootprints() for p in fp.Pads()]
    TR=[t for t in b.Tracks()]
    ends={}
    for t in TR:
        if t.GetClass()=='PCB_TRACK':
            for p in (t.GetStart(),t.GetEnd()): ends.setdefault((key(p),t.GetLayer()),[]).append(t)
    vias={key(t.GetPosition()) for t in TR if t.GetClass()=='PCB_VIA'}
    rm=[]
    segs={}
    for t in TR:
        if t.GetClass()!='PCB_TRACK': continue
        sk=(t.GetLayer(),t.GetNetCode(),frozenset([key(t.GetStart()),key(t.GetEnd())]))
        if sk in segs: rm.append(t)
        else: segs[sk]=t
    if rm:
        for t in rm: b.Remove(t)
        print('removed dangling',len(rm),'(duplicates)'); b.Save(sys.argv[3]); sys.exit(0)
    for t in TR:
        if t.GetClass()!='PCB_TRACK': continue
        for p in (t.GetStart(),t.GetEnd()):
            k=key(p)
            if len(ends[(k,t.GetLayer())])>1 or k in vias: continue
            if any(pd.IsOnLayer(t.GetLayer()) and pd.HitTest(p) for pd in pads): continue
            # T-junction: endpoint lying on another segment of the same net and layer
            if any(o is not t and o.GetClass()=='PCB_TRACK' and o.GetLayer()==t.GetLayer() and o.GetNetCode()==t.GetNetCode() and o.HitTest(p) for o in TR): continue
            rm.append(t); break
    # islands: tracks/vias of a net that never reach a pad (router loops)
    if not rm:
        node={}
        for t in TR:
            pts=[t.GetPosition()] if t.GetClass()=='PCB_VIA' else [t.GetStart(),t.GetEnd()]
            node[id(t)]=(t,[key(p) for p in pts])
        bykey={}
        for i,(t,ks) in node.items():
            for k in ks: bykey.setdefault((t.GetNetCode(),k),[]).append(i)
        seen=set(); 
        for i,(t,ks) in node.items():
            if i in seen or t.GetNetname()=='GND': continue
            comp=[]; st=[i]; seen.add(i)
            while st:
                j=st.pop(); comp.append(j); tj,kj=node[j]
                for k in kj:
                    for n in bykey.get((tj.GetNetCode(),k),[]):
                        if n not in seen: seen.add(n); st.append(n)
            def touches(j):
                tj,_=node[j]
                pts=[tj.GetPosition()] if tj.GetClass()=='PCB_VIA' else [tj.GetStart(),tj.GetEnd()]
                return any(pd.GetNetCode()==tj.GetNetCode() and pd.HitTest(p) for p in pts for pd in pads)
            if not any(touches(j) for j in comp): rm+= [node[j][0] for j in comp]
    for t in rm: b.Remove(t)
    print('removed dangling',len(rm))
    b.Save(sys.argv[3]); sys.exit(0 if rm else 3)
# mode 'finish'
# ---- GND zones ----
# no copper pour within ~5 mm of the antenna notch (both layers)
from pcbnew import VECTOR2I_MM as V
kp=pcbnew.ZONE(b); kp.SetIsRuleArea(True); kp.SetLayerSet(pcbnew.LSET.AllCuMask()); kp.SetDoNotAllowCopperPour(True)
kp.SetDoNotAllowTracks(False); kp.SetDoNotAllowVias(False); kp.SetDoNotAllowFootprints(False); kp.SetDoNotAllowPads(False)
o=kp.Outline(); o.NewOutline()
for (x,y) in [(122.5,114),(151.5,114),(151.5,125.6),(122.5,125.6)]: o.Append(MM(x),MM(y))
b.Add(kp)
# no pour around the temperature sensor U3 (keeps board heat from reaching it through the GND plane)
fpu3=[f for f in b.GetFootprints() if f.GetReference()=='U3']
if fpu3:
    c=fpu3[0].GetPosition(); cx,cy=ToMM(c.x),ToMM(c.y)
    kt=pcbnew.ZONE(b); kt.SetIsRuleArea(True); kt.SetLayerSet(pcbnew.LSET.AllCuMask()); kt.SetDoNotAllowCopperPour(True)
    kt.SetDoNotAllowTracks(False); kt.SetDoNotAllowVias(False); kt.SetDoNotAllowFootprints(False); kt.SetDoNotAllowPads(False)
    o=kt.Outline(); o.NewOutline()
    for (x,y) in [(cx-4.6,114),(cx+4.6,114),(cx+4.6,cy+4.3),(cx-4.6,cy+4.3)]: o.Append(MM(x),MM(y))
    b.Add(kt)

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
    for crt in (pcbnew.F_CrtYd,pcbnew.B_CrtYd):   # back-side parts too: no stitching via under J5 etc.
        cy=fp.GetCourtyard(crt)
        if cy.OutlineCount()==0: continue
        bb=cy.BBox(); obs_crt.append((ToMM(bb.GetX()),ToMM(bb.GetY()),ToMM(bb.GetRight()),ToMM(bb.GetBottom())))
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
sys.path.insert(0,'/g')
from placement import PCB, HOLES, HOLE_KEEP
def free(x,y,skip_pad=None):
    if any(math.hypot(x-PCB[h][0],y-PCB[h][1])<HOLE_KEEP+R+0.05 for h in HOLES): return False   # screw heads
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
                if 121.5<x<152.5 and y<126.6: continue  # antenna pour keepout: a via there would reach no pour
                if 154.4<x<165.6 and y<124.8: continue  # U3 pour keepout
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
        if ok and 121.5<x<152.5 and y<126.6: ok=False  # antenna pour keepout
        if ok and 154.4<x<165.6 and y<124.8: ok=False  # U3 pour keepout
        if ok:
            v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(gnd); v.SetViaType(pcbnew.VIATYPE_THROUGH)
            b.Add(v); obs_seg.append((x,y,x,y,R)); added+=1
        x+=3.0
    y+=3.0
print('stitch vias',added)
for t in b.GetTracks(): t.SetLocked(False)   # tracks.py locks them for the router only
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(sys.argv[3])
