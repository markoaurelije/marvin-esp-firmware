# Independent checks of the finished board against the old Eagle tile and the carrier board. Nothing here uses placement.py or matrix.py.
# ./build.sh check /path/to/LED_module      (needs MarVin2_LED.brd in that folder)
import pcbnew, re, math, sys, collections, xml.etree.ElementTree as ET, os
import numpy as np
M=pcbnew.ToMM; bad=0
def res(name,ok,info=''):
    global bad; bad+=not ok; print('%-4s %s%s'%('ok' if ok else 'FAIL',name,': '+info if info else ''))
t=pcbnew.LoadBoard('/w/marvin2_led_tile.kicad_pcb'); c=pcbnew.LoadBoard('/c/marvin2_esp_carrier.kicad_pcb')
TP=lambda b:{f.GetReference():f for f in b.GetFootprints()}
T,C=TP(t),TP(c)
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
# 3. sockets against the carrier, holes
dy=-10.0; fn={}
for ref in('J1','J2'):
    a,b=pads(T[ref]),pads(C[ref]); d=max(math.dist(a[k][:2],(b[k][0],b[k][1]+dy)) for k in a); o=oldpads(els[{'J1':'IN','J2':'OUT'}[ref]])
    res('%s: all 6 pins meet the carrier header (carrier 10 mm higher)'%T[ref].GetValue(),d<.01,'largest difference %.4f mm'%d)
    for k in sorted(a):
        nm=lambda n:'open' if n.startswith('unconnected') else n
        print('       pin %s  carrier %-22s old tile %-10s new tile %s'%(k,nm(b[k][2]),onet.get(({'J1':'IN','J2':'OUT'}[ref],k),'open'),nm(a[k][2])))
hp=lambda f:(M(f.GetPosition().x),M(f.GetPosition().y))
for h in('H3','H4'):
    d=min(math.dist(hp(T[h]),(hp(C[k])[0],hp(C[k])[1]+dy)) for k in C if re.match(r'H\d',k)); res('%s on a carrier hole'%h,d<.01,'%.4f mm'%d)
# screws and spacers: nothing but GND near the holes
for h in('H1','H2','H3','H4'):
    c=T[h].GetPosition(); o=[]
    for l in(pcbnew.F_Cu,pcbnew.B_Cu):
        for q in list(t.GetTracks())+[p for f in t.GetFootprints() for p in f.Pads() if p.GetNumber()]:
            if q.IsOnLayer(l) and q.GetNetname()!='GND':
                s=pcbnew.SHAPE_POLY_SET(); q.TransformShapeToPolygon(s,l,0,5000,pcbnew.ERROR_INSIDE); o.append((math.sqrt(s.SquaredDistance(c))/1e6,q.GetNetname(),t.GetLayerName(l)))
        for z in t.Zones():
            if not z.GetIsRuleArea() and z.GetLayer()==l and z.GetNetname()!='GND': o.append((math.sqrt(z.GetFilledPolysList(l).SquaredDistance(c))/1e6,z.GetNetname()+' pour',t.GetLayerName(l)))
    d=min(o); res('%s: other copper than GND at least 3.7 mm from the centre'%h,d[0]>=3.7,'nearest %.2f mm, %s %s'%d)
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
# 5. sandwich: height maps from the 3D models
def stl(path):
    s=open(path,'rb').read()
    if s[:5]==b'solid' and b'facet' in s[:300]: return np.array([[float(v) for v in l.split()[1:]] for l in s.decode().splitlines() if 'vertex' in l],dtype=np.float32).reshape(-1,3,3)
    n=int.from_bytes(s[80:84],'little'); return np.frombuffer(s[84:],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),count=n)['v'].reshape(-1,3,3)
G=.25; X0,Y0=95,-160; NX,NY=int(100/G),int(75/G)
def height(tri,top):
    """Highest (top) or lowest surface per grid cell. Triangles are sampled densely enough to hit every cell they cross."""
    H=np.full((NX,NY),-1e3 if top else 1e3); f=np.maximum if top else np.minimum
    L=np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=2).max(1); n=np.clip(np.ceil(L/(G*.7)).astype(int),1,600)
    for k in np.unique(n):
        q=tri[n==k]; i,j=np.meshgrid(np.arange(k+1),np.arange(k+1)); m=(i+j)<=k; i,j=i[m]/k,j[m]/k
        for ch in np.array_split(q,max(1,len(q)*len(i)//2000000)):
            p=ch[:,0,None]*(1-i-j)[None,:,None]+ch[:,1,None]*i[None,:,None]+ch[:,2,None]*j[None,:,None]; p=p.reshape(-1,3)
            a,b=((p[:,0]-X0)/G).astype(int),((p[:,1]-Y0)/G).astype(int); ok=(a>=0)&(a<NX)&(b>=0)&(b<NY); f.at(H,(a[ok],b[ok]),p[ok,2])
    return H
Ta,Ca=stl('/t/k/s1/tile.stl'),stl('/t/k/s2/carrier.stl')
print('     3D models: tile z %.2f to %.2f, carrier z %.2f to %.2f mm'%(Ta[...,2].min(),Ta[...,2].max(),Ca[...,2].min(),Ca[...,2].max()))
Ca=Ca+np.array([0,10,0],dtype=np.float32)      # STL has Y up
gap=2.54+8.5; low=height(Ta,False); high=height(Ca,True); zc=TOP=float(os.environ.get('BOARD_TOP','1.6'))
# carrier top surface at 0, tile back surface at `gap`
low=low+gap; high=high-TOP; cl=low-high; both=(low<500)&(high>-500)
gx=X0+G*(np.arange(NX)+.5); gy=-(Y0+G*(np.arange(NY)+.5)); XX,YY=np.meshgrid(gx,gy,indexing='ij')
sock=np.zeros_like(both)
for ref in('J1','J2'):
    q=list(pads(T[ref]).values()); sock|=(XX>min(p[0] for p in q)-1.6)&(XX<max(p[0] for p in q)+1.6)&(YY>min(p[1] for p in q)-1.6)&(YY<max(p[1] for p in q)+1.6)
f=both&~sock; k=np.unravel_index(np.where(f,cl,1e3).argmin(),cl.shape)
near=min(C,key=lambda n:math.dist(hp(C[n]),(XX[k],YY[k]+10)))
res('sandwich: free space between the boards outside the sockets',cl[k]>1,'smallest %.2f mm at (%.1f, %.1f), next to carrier part %s'%(cl[k],XX[k],YY[k],near))
print('     highest carrier part there: %.2f mm above the carrier, boards %.2f mm apart'%(np.where(f,high,-1e3).max(),gap))
print('RESULT','all checks passed' if not bad else '%d FAILED'%bad)
