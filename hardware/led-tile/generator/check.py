# Independent checks of the finished board against the old Eagle tile and the interface to the ESP carrier rev 2.0 or 2.1. Nothing here uses placement.py or matrix.py.
# ./build.sh check /path/to/LED_module      (needs MarVin2_LED.brd in that folder)
import pcbnew, re, math, sys, collections, xml.etree.ElementTree as ET, os
import numpy as np
M=pcbnew.ToMM; bad=0
def res(name,ok,info=''):
    global bad; bad+=not ok; print('%-4s %s%s'%('ok' if ok else 'FAIL',name,': '+info if info else ''))
t=pcbnew.LoadBoard('/w/marvin2_led_tile.kicad_pcb'); T={f.GetReference():f for f in t.GetFootprints()}
pads=lambda f:{p.GetNumber():(round(M(p.GetPosition().x),3),round(M(p.GetPosition().y),3),p.GetNetname()) for p in f.Pads() if p.GetNumber()}
# ---- old tile
r=ET.parse('/old/MarVin2_LED.brd').getroot().find('drawing/board'); pk={(l.get('name'),p.get('name')):p for l in r.find('libraries') for p in l.find('packages')}
def oldpads(e):
    rot=e.get('rot','R0'); a=math.radians(float(re.sub('[^0-9.]','',rot))); s=-1 if 'M' in rot else 1; o={}
    for q in pk[(e.get('library'),e.get('package'))]:
        if q.tag in('smd','pad'):
            x,y=float(q.get('x')),float(q.get('y')); o[q.get('name')]=(round(100+float(e.get('x'))+s*(x*math.cos(a)-y*math.sin(a)),3),round(200-float(e.get('y'))-(x*math.sin(a)+y*math.cos(a)),3))
    return o
els={e.get('name'):e for e in r.find('elements')}; onet={(q.get('element'),q.get('pad')):s.get('name') for s in r.find('signals') for q in s.findall('contactref')}
leds=[e for e in els.values() if e.get('package')=='LED-1206']
print('old LED pad names',sorted({p for e in leds for p in oldpads(e)}),'rotations',collections.Counter(e.get('rot') for e in leds))
# 1. LED pads: position of every anode and cathode
D={k:pads(f) for k,f in T.items() if re.match(r'D\d+$',k)}
new=sorted([(v['1'][:2],v['2'][:2]) for v in D.values()])                       # (cathode, anode)
old=sorted([(oldpads(e)['C'],oldpads(e)['A']) for e in leds])
dev=max(math.dist(a,b) for n,o in zip(new,old) for a,b in zip(n,o)) if len(new)==len(old) else 99
res('192 LEDs: cathode and anode at the old places (position, angle, polarity)',len(new)==192 and dev<.01,'%d LEDs, largest difference %.4f mm'%(len(new),dev))
# 2. LED -> driver pins, with the pin table of the datasheet
SWP=dict(zip([2,3,4,6,7,8,9,10,11,13,14,15],range(1,13))); CSP=dict(zip([16,17,18,19,21,22,23,24,25,26,27,28,30,31,32,33],range(1,17)))
u=pads(T['U1']); sw={u[str(p)][2]:k for p,k in SWP.items()}; cs={u[str(p)][2]:k for p,k in CSP.items()}
M_={}
for v in D.values():
    x,y=(v['1'][0]+v['2'][0])/2,(v['1'][1]+v['2'][1])/2; col,row=(x-102.625)/3.5,(y-102.562)/3.5
    assert abs(col-round(col))<.01 and abs(row-round(row))<.01; M_[(round(col),round(row))]=(sw[v['1'][2]],cs[v['2'][2]])
res('every LED has its own SW/CS pair',len(set(M_.values()))==192 and len(M_)==192)
res('mapping formula of the README',all(M_[(a,b)]==((a+1,b+9) if a<12 else (24-a,(b+4)%8+1)) for a,b in M_))
# supply and setting pins, from the pin table of the IS31FL3733 datasheet Rev. G (page 4)
want={**{k:'+5V' for k in(20,29,37,38)},39:'+3V3',**{k:'GND' for k in(5,12,34,44,47,48,49)},35:'/ISET',41:'/SDA',42:'/SCL',43:'/ADDR1',46:'/SDB'}; wrong={k:u[str(k)][2] for k,n in want.items() if u[str(k)][2]!=n}
res('supply, ground, bus and setting pins of U1',not wrong and all(u[str(k)][2].startswith('unconnected') or not u[str(k)][2] for k in(1,36,40,45)),str(wrong or ''))
# vias in the thermal land of U1: under solder mask, not in one of its openings
op=[p for p in T['U1'].Pads() if p.IsOnLayer(pcbnew.F_Mask) and not p.IsOnLayer(pcbnew.F_Cu)]; ep=[p for p in T['U1'].Pads() if p.GetNumber()=='49'][0].GetBoundingBox(); dv=[]
for v in t.GetTracks():
    if v.GetClass()=='PCB_VIA' and ep.Contains(v.GetPosition()):
        for p in op:
            b_=p.GetBoundingBox(); q=v.GetPosition(); dv.append(math.hypot(max(b_.GetLeft()-q.x,q.x-b_.GetRight(),0),max(b_.GetTop()-q.y,q.y-b_.GetBottom(),0))/1e6-v.GetDrillValue()/2e6)
res('vias under U1 are covered by solder mask',len(op)==4 and len(dv)==36 and min(dv)>=.1499,'%d vias, at least %.2f mm of mask from a hole to the next opening'%(len(dv)/4,min(dv)))
# 3. interface to the carrier rev 2.0 and 2.1 and to the case: wire pads, slots, recess, nothing on the back
WIRES={'1':(103.60,130.05,'GND'),'2':(106.14,130.05,'+5V'),'3':(108.68,130.05,'/SDA'),'4':(111.22,130.05,'/SCL')}
SLOTS=[(112.8,96.9,-1),(180.3,96.9,-1),(112.8,136.2,1),(180.3,136.2,1)]; RECESS=(120.9,164.9,100.0); EDGE=.3; BACK=.5
j=pads(T['J3']); res('wire pads for the carrier: place, order, bare copper on the back',j==WIRES and all(p.IsOnLayer(pcbnew.B_Cu) and p.IsOnLayer(pcbnew.B_Mask) and not p.IsOnLayer(pcbnew.F_Cu) for p in T['J3'].Pads()),' '.join('%s %.2f'%(v[2].strip('/+'),v[0]) for v in j.values()))
hp=lambda f:(round(M(f.GetPosition().x),3),round(M(f.GetPosition().y),3))
res('no part and no plated hole for a part on the back',all(not f.IsFlipped() or f.GetReference() in('J3','J4','JP1','JP2','JP3') for f in T.values()) and not any(p.GetDrillSize().x for f in T.values() for p in f.Pads()))
res('I2C address 0x50 with open jumpers: ADDR1 goes to ground through R3 only',{pads(T['R3'])[k][2] for k in '12'}=={'/ADDR1','GND'} and [{v[2] for v in pads(T['JP%d'%i]).values()} for i in(1,2,3)]==[{'/SCL','/ADDR1'},{'/SDA','/ADDR1'},{'+3V3','/ADDR1'}])
bp=pcbnew.SHAPE_POLY_SET(); t.GetBoardPolygonOutlines(bp); inside=lambda x,y: bp.Contains(pcbnew.VECTOR2I_MM(x,y))
xa,xb,yb=RECESS; g=[(xa+.01+i*(xb-xa-.02)/200,93.95+k*(yb-93.96)/40) for i in range(201) for k in range(41)]
res('recess for the antenna is open from the top edge down',not any(inside(*q) for q in g) and all(inside(x,y) for x,y in((xa-.02,94),(xb+.02,94),(xa+.02,yb+.02),(xb-.02,yb+.02),(142.9,yb+.02))),'x %.1f to %.1f, down to y = %.1f'%RECESS)
o=[]
for l in(pcbnew.F_Cu,pcbnew.B_Cu):
    s_=pcbnew.SHAPE_POLY_SET()
    for q in list(t.GetTracks())+[p for f in t.GetFootprints() for p in f.Pads() if p.GetNumber()]:
        if q.IsOnLayer(l): q.TransformShapeToPolygon(s_,l,0,2000,pcbnew.ERROR_INSIDE)
    for z in t.Zones():
        if not z.GetIsRuleArea() and z.GetLayer()==l: s_.Append(z.GetFilledPolysList(l))
    s_.Simplify(); e=bp.Outline(0)
    for i in range(e.PointCount()):            # the board edge in steps of 0.05 mm
        u,v=[(M(e.CPoint(k%e.PointCount()).x),M(e.CPoint(k%e.PointCount()).y)) for k in(i,i+1)]; r_=all(xa-.01<=q[0]<=xb+.01 and q[1]<=yb+.01 for q in(u,v))
        for q in np.linspace(u,v,int(math.dist(u,v)/.05)+2): o.append((math.sqrt(s_.SquaredDistance(pcbnew.VECTOR2I_MM(*map(float,q))))/1e6,r_,t.GetLayerName(l)))
res('copper stays %.1f mm away from the recess'%EDGE,min(d for d,r_,l in o if r_)>=EDGE,'nearest %.3f mm; from the whole board edge %.3f mm'%(min(d for d,r_,l in o if r_),min(d for d,r_,l in o)))
# slots for the posts of the case, in place of the old holes (agreed on 2026-12-24): 6.5 mm wide, round end at the carrier's holes, open to the nearest edge
arcs=sorted((round(M(d.GetCenter().x),2),round(M(d.GetCenter().y),2),round(M(d.GetRadius()),3)) for d in t.GetDrawings() if d.IsOnLayer(pcbnew.Edge_Cuts) and d.GetShape()==pcbnew.SHAPE_T_ARC)
res('four round ends, radius 3.25 mm, at the holes of the carrier',arcs==sorted((x,y,3.25) for x,y,_ in SLOTS),str(arcs))
def slot(p,s):
    """Distance from p to the edge of slot s, negative inside."""
    x,y,d=s; return (abs(p[0]-x) if (p[1]-y)*d>0 else math.hypot(p[0]-x,p[1]-y))-3.25
g=[(100+.1*i,93.95+.1*k) for i in range(860) for k in range(456)]
for s in SLOTS:
    n='slot at (%.1f, %.1f)'%s[:2]; w=[]
    free=not any(inside(*p) for p in g if slot(p,s)<-.02)
    y=s[1]+s[2]*2.9                                        # width near the open end, measured along x
    while len(w)<2 and s!=SLOTS[1]:
        k=1 if w else -1; x=s[0]
        while not inside(x,y): x+=.005*k
        w.append(x)
    res(n+' is open to the edge of the board',free,'width %.2f mm at the open end'%(w[1]-w[0]) if w else 'its right side ends at the cut')
    c=[]; e=[]
    for l in(pcbnew.F_Cu,pcbnew.B_Cu):
        P_=[(q.GetNetname(),q) for q in list(t.GetTracks())+[p for f in t.GetFootprints() for p in f.Pads() if p.GetNumber()] if q.IsOnLayer(l)]
        for nn,q in P_:
            sh=pcbnew.SHAPE_POLY_SET(); q.TransformShapeToPolygon(sh,l,0,5000,pcbnew.ERROR_INSIDE); c.append((sh,nn,l))
        for z in t.Zones():
            if not z.GetIsRuleArea() and z.GetLayer()==l: c.append((z.GetFilledPolysList(l),z.GetNetname()+' pour',l))
    for sh,nn,l in c:
        if sh.OutlineCount(): e.append((min(slot((M(o_.CPoint(i).x),M(o_.CPoint(i).y)),s) for o_ in(sh.Outline(k) for k in range(sh.OutlineCount())) for i in range(o_.PointCount())),nn,t.GetLayerName(l)))
    d,g_=min(q for q in e if not q[1].startswith('GND')),min(q for q in e if q[1].startswith('GND'))
    res(n+': copper stays away',d[0]>=.45 and g_[0]>=.299,'ground %.2f mm, nearest other %.2f mm (%s %s)'%(g_[0],*d))
res('only vias are drilled, no round holes left',not any(p.GetDrillSize().x for f in T.values() for p in f.Pads()) and {round(M(v.GetDrillValue()),2) for v in t.GetTracks() if v.GetClass()=='PCB_VIA'}=={.3})
# narrow webs: what a 1.5 mm wide probe can't reach, outside the teeth of the zig-zag
web=pcbnew.SHAPE_POLY_SET(bp); web.Deflate(750000,pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS,2000); web.Inflate(750000,pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS,2000); thin=pcbnew.SHAPE_POLY_SET(bp); thin.BooleanSubtract(web)
tl=[]
for i in range(thin.OutlineCount()):
    ar=pcbnew.SHAPE_POLY_SET(thin.Outline(i)).Area()/1e12; q=thin.Outline(i).BBox().Centre(); x,y=M(q.x),M(q.y)
    if ar>.15 and not(101<y<129 and (x<102.5 or x>183.5)): tl.append((round(x,1),round(y,1),round(ar,2)))
res('no strip of board narrower than 1.5 mm',not tl,str(tl or ''))
# CPL against LCSC's own footprints (EasyEDA data of 2026-12-22, pin: x, y with y down at 0 degrees). LED: 1 = cathode here, pin 2 at LCSC
import csv
LCSC={'U1':{'1':(-2.91,-2.2),'13':(-2.2,2.91),'25':(2.91,2.2),'37':(2.2,-2.91)},'U2':{'1':(1.24,.95),'2':(1.24,-.95),'3':(-1.24,0)}}; LEDP={'1':(-1.49,0),'2':(1.49,0)}
cpl={r_['Designator']:r_ for r_ in csv.DictReader(open('/f/JLCPCB_CPL.csv'))}; w_=0; n_=0
for ref,r_ in cpl.items():
    L=LCSC.get(ref) or (LEDP if ref[0]=='D' else None)
    if not L: continue
    x,y,a=float(r_['Mid X'][:-2]),-float(r_['Mid Y'][:-2]),math.radians(float(r_['Rotation'])); q=pads(T[ref]); n_+=1
    for k_,(px,py) in L.items(): w_=max(w_,math.dist((x+px*math.cos(a)+py*math.sin(a),y-px*math.sin(a)+py*math.cos(a)),q[k_][:2]))
res('CPL: U1, U2 and LEDs land on their pads with LCSC\'s pin positions',n_==194 and w_<.4,'%d parts, largest offset %.2f mm'%(n_,w_))
# 4. outline: zig-zag vertices of the old tile, two joined panels
def outl(b):
    p=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(p); o=p.Outline(0); return [(round(M(o.CPoint(i).x),3),round(M(o.CPoint(i).y),3)) for i in range(o.PointCount())]
P=outl(t); xs,ys=[p[0] for p in P],[p[1] for p in P]; res('size %.2f x %.2f mm'%(max(xs)-min(xs),max(ys)-min(ys)),True)
ov={(round(100+float(w.get(a)),3),round(200-float(w.get(b)),3)) for w in r.find('plain') if w.tag=='wire' and w.get('layer')=='20' for a,b in(('x1','y1'),('x2','y2'))}
zz=[p for p in ov if 101.6<p[1]<126.2 and (p[0]<102 or p[0]>183.9)]; miss=[p for p in zz if min(math.dist(p,q) for q in P)>.011]
res('zig-zag corners of the old tile kept',not miss,'%d corners, missing %s'%(len(zz),miss))
def seg(p,q): return np.linspace(p,q,max(2,int(math.dist(p,q)/.05)))
A=np.concatenate([seg(a,b) for a,b in zip(P,P[1:]+P[:1])]); 
for pitch in(84.0,):
    right=A[A[:,0]>180]; left=A[A[:,0]<106]+[pitch,0]; d=np.sqrt(((right[:,None]-left[None])**2).sum(-1)); i=d.min(1)
    poly=pcbnew.SHAPE_POLY_SET(); t.GetBoardPolygonOutlines(poly); other=pcbnew.SHAPE_POLY_SET(poly); other.Move(pcbnew.VECTOR2I_MM(pitch,0)); other.BooleanIntersection(poly)
    res('two panels at %g mm pitch do not overlap'%pitch,other.Area()/1e12<.02,'overlap %.4f mm2, gap %.2f to %.2f mm along the joint'%(other.Area()/1e12,i.min(),i.max()))
    res('LED pitch runs on across the joint',abs((102.625+pitch)-(102.625+23*3.5)-3.5)<1e-6)
# 5. heights from the 3D models
def stl(path):
    s=open(path,'rb').read()
    if s[:5]==b'solid' and b'facet' in s[:300]: return np.array([[float(v) for v in l.split()[1:]] for l in s.decode().splitlines() if 'vertex' in l],dtype=np.float32).reshape(-1,3,3)
    n=int.from_bytes(s[80:84],'little'); return np.frombuffer(s[84:],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),count=n)['v'].reshape(-1,3,3)
A_,B_=stl('/t/k/s1/tile.stl').reshape(-1,3),stl('/t/k/s2/bare.stl').reshape(-1,3); front=A_[:,2].max()-B_[:,2].max(); back=B_[:,2].min()-A_[:,2].min(); q=A_[A_[:,2].argmax()]
near=min((f for f in T.values() if not f.IsFlipped()),key=lambda f:math.dist(hp(f),(q[0],-q[1]))).GetReference()
res('3D models: nothing on the back higher than %.1f mm'%BACK,back<=BACK,'back %.2f mm, front %.2f mm at %s, board %.2f mm'%(back,front,near,B_[:,2].max()-B_[:,2].min()))
print('RESULT','all checks passed' if not bad else '%d FAILED'%bad)
