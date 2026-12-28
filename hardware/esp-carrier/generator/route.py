# Small two-layer A* router for what tracks.json leaves open. Never moves existing copper. GND is left to the pours.
#   route.py geo.json tracks.json out.json [NET,NET,...]     geo.json comes from geo.py; out.json = tracks.json plus the new tracks
import json,sys,heapq,math,collections,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from placement import OUTLINE as OUT, NOTCH, X0 as XA, YT, YB, XE, YE, NO_TRACK
XB=max(p[0] for p in OUT)
MOD=(XE-6.2,YE-4.8,XE+6.2,YE+11.3)      # no front tracks and no vias under the ESP module
G=json.load(open(sys.argv[1])); W={'+3V3':0.4}; order=sys.argv[4].split(',') if len(sys.argv)>4 else None
g=0.1; X0,Y0=XA,YT; NX,NY=round((XB-XA)/g)+1,round((YB-YT)/g)+1; N=NX*NY; CL=0.2; LAY='FB'
def dseg(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L)); return math.hypot(px-x1-t*dx,py-y1-t*dy)
def inside(P,x,y):
    c=False
    for i in range(len(P)):
        (x1,y1),(x2,y2)=P[i],P[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def dpoly(P,x,y): return 0 if inside(P,x,y) else min(dseg(x,y,*P[i],*P[i-1]) for i in range(len(P)))
def mark(a,x1,y1,x2,y2,r,f):
    for j in range(max(0,math.ceil((y1-r-Y0)/g)),min(NY-1,math.floor((y2+r-Y0)/g))+1):
        for i in range(max(0,math.ceil((x1-r-X0)/g)),min(NX-1,math.floor((x2+r-X0)/g))+1):
            k=j*NX+i
            if not a[k] and f(X0+i*g,Y0+j*g)<r-1e-6: a[k]=1
def base(r):
    a=bytearray(N)
    for j in range(NY):
        for i in range(NX):
            x,y=X0+i*g,Y0+j*g
            if not inside(OUT,x,y): a[j*NX+i]=1
    for i in range(len(OUT)):
        (x1,y1),(x2,y2)=OUT[i],OUT[i-1]; mark(a,min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2),r+0.3,lambda x,y:dseg(x,y,x1,y1,x2,y2))
    for z in G['zones']+[[(NOTCH[0]+3.3,NOTCH[2]),(NOTCH[1]-3.3,NOTCH[2]),(NOTCH[1]-3.3,NOTCH[2]+3.1),(NOTCH[0]+3.3,NOTCH[2]+3.1)]]:
        xs=[p[0] for p in z]; ys=[p[1] for p in z]; mark(a,min(xs),min(ys),max(xs),max(ys),r+0.01,lambda x,y:dpoly(z,x,y))
    return a
_b={}
_c={}
def blocked(net,r):
    if _c.get('net')!=net: _c.clear(); _c['net']=net
    if r not in _c: _c[r]=_blocked(net,r)
    return _c[r]
def _blocked(net,r):
    if r not in _b: _b[r]=base(r)
    m={}
    for L in LAY:
        a=bytearray(_b[r])
        if L=='F':
            for z in NO_TRACK: mark(a,*z,r,lambda x,y,z=z: 0 if z[0]<x<z[2] and z[1]<y<z[3] else 9)
            mark(a,*MOD,r,lambda x,y: 0 if MOD[0]<x<MOD[2] and MOD[1]<y<MOD[3] else 9)
        for p in G['pads']:
            if p['drill'] and not p['net']: mark(a,p['x'],p['y'],p['x'],p['y'],r+p['drill']/2+0.25,lambda x,y:math.hypot(x-p['x'],y-p['y']))
            if p[L] and p['net']!=net and p['poly']:
                P=p['poly']; xs=[q[0] for q in P]; ys=[q[1] for q in P]; mark(a,min(xs),min(ys),max(xs),max(ys),r+CL,lambda x,y:dpoly(P,x,y))
        for t in G['tracks']:
            if t[0]==net: continue
            if t[1]=='via': mark(a,t[4],t[5],t[4],t[5],r+CL+t[2]/2,lambda x,y:math.hypot(x-t[4],y-t[5]))
            elif t[1]==L: x1,y1,x2,y2=t[3:7]; mark(a,min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2),r+CL+t[2]/2,lambda x,y:dseg(x,y,x1,y1,x2,y2))
        m[L]=a
    return m
def blocked_via(net):
    if _c.get('net')==net and 'via' in _c: return _c['via']
    m={L:bytearray(a) for L,a in blocked(net,0.3).items()}      # vias also stay off every SMD pad, the own net included: they would drain the solder
    for p in G['pads']:
        if not p['drill'] and p['poly']:
            P=p['poly']; xs=[q[0] for q in P]; ys=[q[1] for q in P]
            for L in LAY:
                if p[L]: mark(m[L],min(xs),min(ys),max(xs),max(ys),0.4,lambda x,y:dpoly(P,x,y))
    _c['via']=m; return m
def comps(net):
    I=[('pad',p) for p in G['pads'] if p['net']==net and p['num']]+[('t',t) for t in G['tracks'] if t[0]==net]
    par=list(range(len(I)))
    def fd(i):
        while par[i]!=i: i=par[i]
        return i
    def lay(o): return {L for L in LAY if o[1][L]} if o[0]=='pad' else (set('FB') if o[1][1]=='via' else {o[1][1]})
    def pts(o): return [(o[1]['x'],o[1]['y'])] if o[0]=='pad' else ([tuple(o[1][4:6])] if o[1][1]=='via' else [tuple(o[1][3:5]),tuple(o[1][5:7])])
    def d(o,x,y):
        if o[0]=='pad': return dpoly(o[1]['poly'],x,y)
        t=o[1]; return math.hypot(x-t[4],y-t[5])-t[2]/2 if t[1]=='via' else dseg(x,y,*t[3:7])-t[2]/2
    for i in range(len(I)):
        for j in range(len(I)):
            if i!=j and lay(I[i])&lay(I[j]) and any(d(I[j],*q)<=0 for q in pts(I[i])): par[fd(i)]=fd(j)
    c=collections.defaultdict(list)
    for i,o in enumerate(I): c[fd(i)].append(o)
    return list(c.values())
def cells(comp):
    s={}
    for o in comp:
        if o[0]=='pad':
            p=o[1]; k=round((p['y']-Y0)/g)*NX+round((p['x']-X0)/g)
            for l,L in enumerate(LAY):
                if p[L]: s[(l,k)]=(p['x'],p['y'])
        else:
            t=o[1]
            if t[1]=='via':
                for l in (0,1): s[(l,round((t[5]-Y0)/g)*NX+round((t[4]-X0)/g))]=(t[4],t[5])
            else:
                x1,y1,x2,y2=t[3:7]; n=max(1,int(math.hypot(x2-x1,y2-y1)/g))
                for i in range(n+1):
                    x,y=x1+(x2-x1)*i/n,y1+(y2-y1)*i/n; s.setdefault((LAY.index(t[1]),round((y-Y0)/g)*NX+round((x-X0)/g)),(x,y))
    return s
D=[(1,1.0),(-1,1.0),(NX,1.0),(-NX,1.0),(NX+1,1.4142),(NX-1,1.4142),(-NX+1,1.4142),(-NX-1,1.4142)]
VC=18
def route(net,w):
    cs=comps(net)
    if len(cs)<2: return None
    if net!="GND": cs.sort(key=len)
    m=blocked(net,w/2); mv=blocked_via(net); A=cells(cs[0]); B={}
    for c in cs[1:]: B.update(cells(c))
    holes=[(p['x'],p['y'],p['drill']/2) for p in G['pads'] if p['drill']]+[(t[4],t[5],t[3]/2) for t in G['tracks'] if t[1]=='via']
    dist={}; prev={}; q=[]
    for s in A: dist[s]=0; heapq.heappush(q,(0,s,None))
    end=None
    while q:
        c,u,dd=heapq.heappop(q)
        if c>dist.get(u,1e9): continue
        if u in B: end=u; break
        l,k=u; a=m[LAY[l]]
        for st,co in D:
            v=(l,k+st)
            if a[k+st] and v not in B and v not in A: continue
            nc=c+co+(0 if dd in (None,st) else 0.6)
            if nc<dist.get(v,1e9): dist[v]=nc; prev[v]=u; heapq.heappush(q,(nc,v,st))
        v=(1-l,k)
        if c+VC<dist.get(v,1e9) and not mv['F'][k] and not mv['B'][k]:
            x,y=X0+k%NX*g,Y0+k//NX*g
            if all(math.hypot(x-hx,y-hy)>=hr+0.15+0.5 for hx,hy,hr in holes): dist[v]=c+VC; prev[v]=u; heapq.heappush(q,(c+VC,v,None))
    if end is None: return 'FAIL %s: %d comps, smallest %s, reached %d cells'%(net,len(cs),[(o[1]['ref'],o[1]['num']) if o[0]=='pad' else o[1][1:] for o in cs[0]][:4],len(dist))
    P=[end]
    while P[-1] in prev: P.append(prev[P[-1]])
    xy=lambda u:(round(X0+u[1]%NX*g,4),round(Y0+u[1]//NX*g,4))
    new=[]; pts=[(P[0][0],B[end])]+[(u[0],xy(u)) for u in P]+[(P[-1][0],A[P[-1]])]
    pts=[q for i,q in enumerate(pts) if not i or q[0]!=pts[i-1][0] or math.dist(q[1],pts[i-1][1])>1e-6]     # no double points
    i=0
    while i<len(pts)-1:
        l,a=pts[i]; l2,b2=pts[i+1]
        if l!=l2: new.append([net,'via',0.6,0.3,*a]); i+=1; continue
        j=i+1; dx,dy=b2[0]-a[0],b2[1]-a[1]
        while j+1<len(pts) and pts[j+1][0]==l and abs((pts[j+1][1][0]-pts[j][1][0])*dy-(pts[j+1][1][1]-pts[j][1][1])*dx)<1e-9 and (dx or dy): j+=1
        if math.hypot(pts[j][1][0]-a[0],pts[j][1][1]-a[1])>1e-6: new.append([net,LAY[l],w,*map(lambda v:round(v,4),a),*map(lambda v:round(v,4),pts[j][1])])
        i=j
    G['tracks']+=new; return new
if __name__=='__main__':
    P=collections.defaultdict(list)
    for p in G['pads']:
        if p['net'] and not p['net'].startswith('unconnected') and p['net']!='GND': P[p['net']].append((p['x'],p['y']))
    span=lambda n: max(q[0] for q in P[n])-min(q[0] for q in P[n])+max(q[1] for q in P[n])-min(q[1] for q in P[n])
    nets=order or sorted(P,key=lambda n:(n=='+3V3',span(n))); added=[]; bad=0       # short nets first, 3.3 V last
    for n in nets:
        for _ in range(30):
            r=route(n,W.get(n,0.25))
            if isinstance(r,str) and W.get(n): r=route(n,0.25)
            if r is None: break
            if isinstance(r,str): print(r); bad+=1; break
            added+=r; print(n,'%.1f mm'%sum(math.hypot(t[5]-t[3],t[6]-t[4]) for t in r if t[1]!='via'),sum(t[1]=='via' for t in r),'vias')
    o=sorted(json.load(open(sys.argv[2]))+added,key=str); open(sys.argv[3],'w').write('[\n'+',\n'.join(json.dumps(x) for x in o)+'\n]\n'); print(len(added),'new items,',bad,'nets open')
