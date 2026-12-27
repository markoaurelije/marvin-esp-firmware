# Tracks computed from the geometry: LED rows (front), LED columns (back), and the fan-out of the driver chip.
# matrix.tracks() -> [net, 'F'|'B', width, x1, y1, x2, y2] or [net, 'via', diameter, drill, x, y]
from placement import led_xy, XC, YC
from design import led_map, COLS, ROWS
S=1.5/2**.5                                    # pad centre offset of a 45 degree LED: anode (-S,-S), cathode (+S,+S)
out=[]
def path(net,layer,w,*pts):
    for a,b in zip(pts,pts[1:]):
        if abs(a[0]-b[0])>1e-6 or abs(a[1]-b[1])>1e-6: out.append([net,layer,w,*[round(v,4) for v in (*a,*b)]])
def via(net,x,y,d=.6,h=.3): out.append([net,'via',d,h,round(x,4),round(y,4)])
SW=lambda k:'/SW%d'%k
CS=lambda k:'/CS%d'%k
def xsw(c):
    """x of the column line on the back: left of the cathode, or right of it for columns 12-17 (makes room for CS1-CS8)."""
    x=led_xy(c,0)[0]
    return x-.25 if c==0 else x+2.4 if 12<=c<=17 else x-.35
YLAST=led_xy(0,7)[1]+S                         # y of the lowest cathodes
def field():
    for r in range(ROWS):
        y=led_xy(0,r)[1]-S
        for h in (0,12): path(CS(led_map(h,r)[1]),'F',.25,(led_xy(h,r)[0]-S,y),(led_xy(h+11,r)[0]-S,y))
    for c in range(COLS):
        n=SW(led_map(c,0)[0]); x=xsw(c)
        for r in range(ROWS):
            cx,cy=led_xy(c,r)
            if (c,r)==(0,7):                   # the board edge is too close on the left
                via(n,cx+2.3,cy+S); path(n,'F',.3,(cx+S,cy+S),(cx+2.3,cy+S)); continue
            via(n,x,cy+S); path(n,'F',.3,(cx+S,cy+S),(x,cy+S))
        y0,y1=led_xy(c,0)[1]+S,YLAST
        if c==0:
            y1=led_xy(0,6)[1]+S; xe=led_xy(0,7)[0]+2.3
            path(n,'B',.3,(x,y1),(x,YLAST-1.6),(x+1.6,YLAST),(xe,YLAST))
        path(n,'B',.3,(x,y0),(x,y1))
    # columns c and 23-c together: SW6-SW12 as nested arcs on the back, between the recess and the vias of LED row 0 ...
    for k in range(6,13):
        a,b=xsw(k-1),xsw(24-k); y=100.43+.44*(k-6)
        path(SW(k),'B',.25,(a,led_xy(0,0)[1]+S),(a,y),(b,y),(b,led_xy(0,0)[1]+S))
    # ... SW1-SW5 on the front, under the LED bodies
    for k in range(1,6): channel(SW(k),k,k-1,24-k,xsw(k-1),xsw(24-k),True)
def channel(net,r,c0,c1,x0,x1,vias):
    """Track along row r between the anode and cathode pads (0.2 mm clearance), from x0 near column c0 to x1 near column c1."""
    pts=[]
    for c in range(c0-1,c1+2):
        x,y=led_xy(c,r); pts+=[(x-S,y+.2),(x+S,y-.2)]
    def at(x):
        for (xa,ya),(xb,yb) in zip(pts,pts[1:]):
            if xa<=x<=xb: return (x,ya+(yb-ya)*(x-xa)/(xb-xa))
    P=[at(x0)]+[p for p in pts if x0<p[0]<x1]+[at(x1)]
    path(net,'F',.25 if vias else .2,*P)
    if vias:
        for p in (P[0],P[-1]): via(net,*p)
        for p in (P[0],P[-1]): path(net,'B',.3,p,(p[0],led_xy(0,r)[1]+S))
    return P[0],P[-1]
# ---- driver chip (QFN-48), rotated 180 degrees: pins 1-12 right (from the bottom), 13-24 top (from the right), 25-36 left (from the top), 37-48 bottom (from the left)
RI,RO=5.1/2,5.1/2+.75                          # inner and outer end of the lands
def pin(n):
    i=(n-1)%12; s=(n-1)//12; a=-2.2+.4*i; r=(RI+RO)/2
    return [(XC+r,YC-a),(XC-a,YC-r),(XC-r,YC+a),(XC+a,YC+r)][s]
YN,YF=YC-4.15,YC-4.69                          # two rows of 0.55 mm vias above the top lands
XN,XF=XC-4.19,XC-4.70                          # two columns of vias left of the chip
def fanout():
    # --- top pins, outwards: vias 0.525 mm apart in x, rows alternate. The outer tracks turn first, that keeps 0.145 mm between them
    top=[(24,CS(8)),(23,CS(7)),(22,CS(6)),(21,CS(5)),(20,'+5V'),(19,CS(4)),(18,CS(3)),(17,CS(2)),(16,CS(1)),(15,SW(12)),(14,SW(11)),(13,SW(10))]
    vx={}
    for i,(p,n) in enumerate(top):
        x=XC+.525*(i-5.5); y=YN if i%2==0 else YF; vx[n]=(x,y); px,py=pin(p); ys=YC-RO+.05-.1*min(i,11-i)
        path(n,'F',.2,(px,py),(px,ys),(x,ys-abs(x-px)),(x,y)); via(n,x,y,.55)
    # PVCC pin 20 -> back -> 5 V area at the upper left corner of the chip, with C2
    x,y=vx['+5V']; path('+5V','B',.4,(x,y),(x,130.8),(x-.35,131.15),(139.9,131.15)); via('+5V',139.9,131.15)
    # PVCC pin 29 -> C3
    path('+5V','F',.2,pin(29),(XC-RO-.1,pin(29)[1])); path('+5V','F',.3,(XC-RO,pin(29)[1]),(137.6,pin(29)[1]))
    # --- CS1-CS8: up on the back, each to its row of the right half
    lane={8:142.0,7:142.55,6:142.9,5:143.25,4:145.1,3:145.65,2:146.0,1:146.35}
    for k,xl in lane.items():
        x,y=vx[CS(k)]; r=[r for r in range(8) if led_map(12,r)[1]==k][0]
        yr=led_xy(12,r)[1]-S; xt=142.0 if k>4 else 145.1; yd=129.4 if k>4 else 129.0
        if r==0:                               # the arcs are in the way on the back: up to a via below them, then on the front past LED 12
            path(CS(k),'B',.2,(x,y),(x,yd),(xl,yd-(xl-x)),(xl,104.4),(143.95,103.7)); via(CS(k),143.95,103.7,.55); path(CS(k),'F',.25,(143.95,103.7),(143.95,102.7),(led_xy(12,0)[0]-S,yr)); continue
        path(CS(k),'B',.2,(x,y),(x,yd),(xl,yd-(xl-x)),(xl,yr+(xl-xt)),(xt,yr)); via(CS(k),xt,yr)
        if k>4: path(CS(k),'F',.25,(xt,yr),(led_xy(12,r)[0]-S,yr))
    # --- CS9-CS16: left pins, two columns of vias, then on the back to the gaps of columns 7-10
    xt=[138.025,138.725,135.225,134.525,131.725,131.025,128.225,127.525]
    for i in range(8):
        k=9+i; px,py=pin([25,26,27,28,30,31,32,33][i]); m=3-i if i<4 else i-4; yv=pin(29)[1]+(-1 if i<4 else 1)*(.58+.55*m); xv=XN if m%2==0 else XF
        xs=XC-RO-.36+.1*m
        path(CS(k),'F',.2,(px,py),(xs,py),(xs-abs(yv-py),yv),(xv,yv)); via(CS(k),xv,yv,.55)
        yr=led_xy(0,i)[1]-S
        if k==10: path(CS(k),'B',.2,(xv,yv),(139.05,yv-.08),(139.05,130.9),(xt[i],130.9-(139.05-xt[i])),(xt[i],yr))
        elif i==0:                             # row 0, below the arcs, too
            path(CS(k),'B',.2,(xv,yv),(xt[i]+.4,yv),(xt[i],yv-.4),(xt[i],104.7),(138.525,104.2),(139.11,104.2),(140.03,103.28)); via(CS(k),140.03,103.28,.55)
            path(CS(k),'F',.25,(140.03,103.28),(led_xy(11,0)[0]-S,yr)); continue
        else: path(CS(k),'B',.2,(xv,yv),(xt[i]+.4,yv),(xt[i],yv-.4),(xt[i],yr))
        via(CS(k),xt[i],yr)
    # --- SW12-SW1 on the back to columns 12-23; the lines move up one lane where an inner line ends
    x,y=vx[SW(12)]; xc=xsw(12); path(SW(12),'B',.25,(x,y),(x,129.0),(xc,129.0-(xc-x)),(xc,YLAST))
    L=lambda i:129.0+.5*i
    for k in range(11,0,-1):
        n=SW(k); idx=11-k; pts=[]
        if k==11: pts=[(vx[n][0],129.1)]; s=vx[n][0]+129.1; path(n,'B',.2,vx[n],pts[0])
        elif k==10: pts=[vx[n]]; s=sum(vx[n])
        else:
            i=9-k; yv_=131.87+.57*i; xv=148.2 if i%2==0 else 148.95; px,py=pin([11,10,9,8,7,6,4,3,2][i]); xs=XC+RO+[.06,.16,.26,.36,.36,.26,.26,.16,.06][i]
            path(n,'F',.2,(px,py),(xs,py),(xs+abs(yv_-py),yv_),(xv,yv_)); via(n,xv,yv_)
            h=149.19 if i>=2 else xv; pts=[(xv,yv_),(h,yv_)]; s=h+yv_
        if k<=8: idx-=1                        # these arrive after column 13 has left the bus
        pts.append((s-L(idx),L(idx)))
        for c in range(13,24-k):               # inner columns
            if k<=8 and c==13: continue
            j=idx-1; a=xsw(c)+.15+.1*j; pts+=[(a,L(idx)),(a+.5,L(j))]; idx=j
        assert idx==0,(k,idx)
        xc=xsw(24-k); pts+=[(xc-.3,L(0)),(xc,L(0)-.3),(xc,YLAST)]
        path(n,'B',.25,*pts)
    # --- ground pins: straight to the thermal land. Its nine vias sit under the solder mask between the four windows
    G='GND'
    for p in (34,5,12): x,y=pin(p); path(G,'F',.2,(x,y),(x+(.88 if p==34 else -.88),y))
    for p in (44,47,48): x,y=pin(p); path(G,'F',.2,(x,y),(x,y-.88))
    path(G,'F',.2,pin(12),(XC+RO-.1,pin(12)[1]),(XC+RO-.1,131.3))      # and to the ground pour right of the chip
    for a in (-1.7,-.85,0,.85,1.7):
        via(G,XC+a,YC)
        if a: via(G,XC,YC+a)
    # short ground return of C2 and C3: via between the pads of C3, on the back between the CS vias to the thermal land. C7: via at its pad
    via(G,136.6,133.7,.55); path(G,'F',.5,(136.6,133.7),(135.65,133.7),(135.65,132.3)); path(G,'B',.25,(136.6,133.7),(140.6,133.7),(141.2,YC),(XC-1.7,YC))
    via(G,139.35,137.12,.55); via(G,138.05,137.85,.55); path(G,'F',.4,(138.05,137.85),(137.4,138.1))
    for x,y in ((146.65,130.35),(147.4,130.3),(148.15,130.2)): via(G,x,y)      # ground right of the chip, front to back
    # --- AVCC, DVCC -> C7, C6
    path('+5V','F',.2,pin(38),(pin(38)[0],YC+RO+.1),(pin(38)[0]-.3,YC+RO+.4)); path('+5V','F',.2,pin(37),(pin(37)[0],138.1))
    path('+5V','F',.4,(140.9,138.0),(140.75,138.4),(140.75,138.85)); path('+5V','F',.6,(140.7,138.4),(139.1,138.4)); via('+5V',140.75,138.85)
    path('+5V','F',.5,(136.2,138.8),(135.35,138.5)); via('+5V',136.2,138.8)
    path('/ISET','F',.2,pin(35),(139.55,pin(35)[1]),(139.2,136.45),(137.6,136.45))
    # --- logic pins, outwards. VIO on the front to C10
    yv=138.15
    path('+3V3','F',.2,pin(39),(pin(39)[0],138.8),(pin(39)[0]+.22,139.02),(146.3,139.02),(147.0,138.5))
    x=pin(41)[0]; path('/SDA','F',.2,pin(41),(x,137.65),(142.285,137.65+x-142.285),(142.285,138.405),(142.55,138.67),(143.89,138.67),(144.31,138.25)); via('/SDA',144.31,138.25,.55)
    x=pin(42)[0]; path('/SCL','F',.2,pin(42),(x,137.8),(142.815,137.945),(142.815,yv)); via('/SCL',142.815,yv,.55)
    x=pin(43)[0]; path('/ADDR1','F',.2,pin(43),(x,137.75),(143.565,137.955),(143.565,yv)); via('/ADDR1',143.565,yv,.55)
    # SDB on the front to R2, the 3.3 V of C10 comes from there
    x=pin(46)[0]; path('/SDB','F',.2,pin(46),(x,137.7),(x+.15,137.85),(145.7,137.85),(146.57,136.98),(152.3,136.98),(153.1,136.2))
    path('+3V3','F',.2,(153.2,137.9125),(152.3,137.9125),(151.7225,137.335),(148.5,137.335),(147.9,137.935),(147.3,138.2))
    path('/SDA','B',.2,(144.31,138.25),(153.0,138.25),(153.85,137.4),(155.6,137.4),(156.25,138.05),(164.696,138.05),(167.706,135.04)); via('/SDA',167.706,135.04)
    path('/ADDR1','B',.2,(143.565,yv),(143.565,137.76),(143.71,137.615),(153.0,137.615),(153.615,137.0),(164.4,137.0)); via('/ADDR1',164.4,137.0); path('/ADDR1','F',.25,(164.4,137.0),(163.2,136.0875))
    path('/SCL','B',.2,(142.815,yv),(142.815,137.23),(143.065,136.98),(152.97,136.98),(154.0,135.95),(154.0,134.9),(154.35,134.55),(155.3,134.55))
    # --- address jumpers (back)
    for x in (155.3,158.3,161.3): path('/ADDR1','B',.25,(x,137.0),(x,135.85))
    path('/SCL','B',.25,(155.3,134.55),(155.3,133.9),(155.6,133.6),(172.7,133.6))
    path('/SDA','B',.25,(167.706,135.04),(167.216,134.55),(161.3,134.55))
    path('+3V3','F',.2,(156.22,137.95),(156.22,134.98),(156.8,134.4)); via('+3V3',156.8,134.4); path('+3V3','B',.25,(156.8,134.4),(157.2,134.55),(158.3,134.55))
    # --- 3.3 V regulator
    path('+3V3','F',.4,(153.2,137.95),(157.2625,137.95)); path('+5V','F',.5,(160.2,138.8),(161.2,137.95),(160.15,136.9),(159.1375,136.9)); via('+5V',160.2,138.8)
    # --- 5 V along the bottom edge (back): left supply area, C6, C7, chip, regulator, pads for the next panel
    path('+5V','B',.5,(123.2,138.93),(173.57,138.93),(174.2,138.3),(174.2,131.2),(174.85,130.55),(179.14,130.55),(179.14,132.0))
    for x in (123.2,124.0): via('+5V',x,138.85)
    # --- supply from the carrier's wires at J3: 5 V through six vias to the area on the front, GND through six more besides the pour
    path('+5V','B',1.4,(106.14,130.05),(106.14,133.3))
    for x in (105.29,106.14,106.99):
        for y in (132.6,133.45): via('+5V',x,y)
    path('GND','B',1.2,(103.6,130.05),(103.6,135.6))
    for x in (103.2,104.05,104.9):
        for y in (135.0,135.85): via('GND',x,y)
    for x,y in ((169.6,136.8),(172.4,136.0),(166.9,137.9)): via('GND',x,y)      # ground pour on the back between SDA and the 5 V track
def i2c():
    """SDA and SCL to the wire pads on the left edge: along rows 7 and 6 under the LED bodies."""
    g=lambda c,r,dx: led_xy(c,r)[0]+dx
    a,b=channel('/SDA',7,1,19,g(1,7,2.4),g(19,7,2.4),False)
    v=(a[0],127.6); path('/SDA','F',.2,a,v); via('/SDA',*v); path('/SDA','B',.25,v,(a[0],128.6),(108.68,128.755),(108.68,130.0))
    path('/SDA','F',.2,b,(b[0],134.3),(b[0]-.74,135.04),(167.706,135.04))
    path('/SDA','F',.25,(b[0],130.2),(181.6,130.2),(181.68,130.28)); via('/SDA',181.68,130.28); path('/SDA','B',.25,(181.68,130.28),(181.68,132.0))
    a,b=channel('/SCL',6,2,18,g(2,6,1.75),g(18,6,1.75),False)
    via('/SCL',*a); path('/SCL','B',.25,a,(a[0],130.0)); via('/SCL',*b)
    v=(g(18,7,2.4),128.42); path('/SCL','B',.2,b,(b[0],v[1]-(v[0]-b[0])),v); via('/SCL',*v)
    path('/SCL','F',.2,v,(v[0],133.6)); via('/SCL',v[0],133.6); via('/SCL',172.7,133.6)
    path('/SCL','F',.25,(172.7,133.6),(172.7,131.25),(173.0,130.95),(183.67,130.95),(184.22,130.4)); via('/SCL',184.22,130.4); path('/SCL','B',.25,(184.22,130.4),(184.22,132.0))
def tracks():
    out.clear(); field(); fanout(); i2c(); return out
