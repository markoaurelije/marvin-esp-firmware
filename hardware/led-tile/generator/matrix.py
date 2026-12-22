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
    # columns c and 23-c together: SW5-SW12 as nested arcs in the top strip (back) ...
    for k in range(5,13):
        a,b=xsw(k-1),xsw(24-k); y=100.0-.65*(12-k)
        up=[(a,101.2),(a+.45,100.75),(a+.45,y)] if k==5 else [(a,y)]      # SW5 steps aside for the screw in H1
        path(SW(k),'B',.4,(a,led_xy(0,0)[1]+S),*up,(b,y),(b,led_xy(0,0)[1]+S))
    # ... SW1-SW4 on the front, under the LED bodies
    for k in range(1,5): channel(SW(k),k,k-1,24-k,xsw(k-1),xsw(24-k),True)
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
# ---- driver chip, rotated 180 degrees: pins 1-12 right (from the bottom), 13-24 top (from the right), 25-36 left (from the top), 37-48 bottom (from the left)
R0=7.07/2                                      # inner end of the lands
def pin(n):
    i=(n-1)%12; s=(n-1)//12; a=-2.75+.5*i; r=R0+1.17/2
    return [(XC+r,YC-a),(XC-a,YC-r),(XC-r,YC+a),(XC+a,YC+r)][s]
Y1,Y2=YC-3.09,YC-2.505                         # two rows of 0.55 mm vias between the top lands and the thermal land
def fanout():
    # --- top pins, inwards: vias 0.525 mm apart in x, rows alternate
    top=[(24,CS(8)),(23,CS(7)),(22,CS(6)),(21,CS(5)),(20,'+5V'),(19,CS(4)),(18,CS(3)),(17,CS(2)),(16,CS(1)),(15,SW(12)),(14,SW(11))]
    vx={}
    for i,(p,n) in enumerate(top):
        x=139.995+.525*i; y=Y2 if i%2==0 else Y1; vx[n]=(x,y); px,py=pin(p); ye=YC-R0+.1
        path(n,'F',.2,(px,py),(px,ye),(x,ye+abs(x-px)),(x,y)); via(n,x,y,.55)
    px,py=pin(13); v10=(145.75,132.55)
    path(SW(10),'F',.2,(px,py),(px,YC-R0+.1),(145.8,YC-R0+.275),(145.8,132.45),v10); via(SW(10),*v10,.55)
    # PVCC pin 20 -> back -> front strip between the left lands and the thermal land -> PVCC pin 29
    x,y=vx['+5V']
    path('+5V','B',.4,(x,y),(x,132.35),(140.35,132.35),(140.1,132.6)); via('+5V',140.1,132.6)
    path('+5V','F',.6,(140.1,132.6),(140.1,133.0)); path('+5V','F',.3,(140.1,133.0),(139.65,133.45),pin(29)); path('+5V','F',.25,pin(29),(136.8,133.45)); path('+5V','F',.5,(136.8,133.45),(135.6,133.45))
    # --- CS1-CS8: up on the back, each to its row of the right half
    lane={8:142.0,7:142.55,6:142.9,5:143.25,4:145.1,3:145.65,2:146.0,1:146.35}
    for k,xl in lane.items():
        x,y=vx[CS(k)]; r=[r for r in range(8) if led_map(12,r)[1]==k][0]
        yr=led_xy(12,r)[1]-S; xt=142.0 if k>4 else 145.1; yd=130.5
        path(CS(k),'B',.2,(x,y),(x,yd),(xl,yd-(xl-x)),(xl,yr+(xl-xt)),(xt,yr)); via(CS(k),xt,yr)
        if k>4: path(CS(k),'F',.25,(xt,yr),(led_xy(12,r)[0]-S,yr))
    # --- CS9-CS16: left pins, two columns of vias, then on the back to the gaps of columns 7-10
    yv=[131.22,131.77,132.32,132.87,134.03,134.58,135.13,135.68]
    xt=[138.025,138.725,135.225,134.525,131.725,131.025,128.225,127.525]
    for i in range(8):
        k=9+i; p=[25,26,27,28,30,31,32,33][i]; px,py=pin(p); xv=136.8 if i%2==0 else 137.55
        if i>=4: xv=137.55 if i%2==0 else 136.8
        path(CS(k),'F',.2,(px,py),(138.1,py),(138.1-abs(yv[i]-py),yv[i]),(xv,yv[i])); via(CS(k),xv,yv[i])
        yr=led_xy(0,i)[1]-S; d=xt[i]-xv
        if d>0: path(CS(k),'B',.2,(xv,yv[i]),(xt[i],yv[i]-d),(xt[i],yr))
        else: path(CS(k),'B',.2,(xv,yv[i]),(xt[i]+.4,yv[i]),(xt[i],yv[i]-.4),(xt[i],yr))
        via(CS(k),xt[i],yr)
    # --- SW12-SW1 on the back to columns 12-23; the lines move up one lane where an inner line ends
    x,y=vx[SW(12)]; xc=xsw(12); path(SW(12),'B',.25,(x,y),(xc,y-(xc-x)),(xc,YLAST))
    L=lambda i:129.0+.5*i
    for k in range(11,0,-1):
        n=SW(k); idx=11-k; pts=[]
        if k==11: pts=[vx[n]]; s=sum(vx[n])
        elif k==10: pts=[v10]; s=sum(v10)
        else:
            i=9-k; yv_=131.87+.57*i; xv=148.2 if i%2==0 else 148.95; px,py=pin([11,10,9,8,7,6,4,3,2][i])
            path(n,'F',.2,(px,py),(147.6,py),(147.6+abs(yv_-py),yv_),(xv,yv_)); via(n,xv,yv_)
            h=149.19 if i>=2 else xv; pts=[(xv,yv_),(h,yv_)]; s=h+yv_
        if k<=8: idx-=1                        # these arrive after column 13 has left the bus
        pts.append((s-L(idx),L(idx)))
        for c in range(13,24-k):               # inner columns
            if k<=8 and c==13: continue
            j=idx-1; a=xsw(c)+.15+.1*j; pts+=[(a,L(idx)),(a+.5,L(j))]; idx=j
        assert idx==0,(k,idx)
        xc=xsw(24-k); pts+=[(xc-.3,L(0)),(xc,L(0)-.3),(xc,YLAST)]
        path(n,'B',.25,*pts)
    # --- supply and ground pins
    G='GND'
    path(G,'F',.3,pin(34),(XC-2,pin(34)[1])); path(G,'F',.3,pin(5),(XC+2,pin(5)[1]))
    path(G,'F',.2,pin(44),(pin(44)[0],YC+1.9))
    path(G,'F',.2,pin(47),(145.2,137.6),(145.2,136.0),(144.7,135.9)); path(G,'F',.2,pin(48),(145.625,137.6),(145.625,136.0),(144.7,135.9))
    path(G,'F',.6,(145.45,137.0),(146.7,138.25)); path(G,'F',.25,pin(12),(147.7,131.45),(148.2,130.95),(148.7,130.95))
    for i in range(4):
        for j in range(4): via(G,XC-1.5+i,133.0+.85*j)
    path('+5V','F',.3,pin(37),(pin(37)[0],137.6)); path('+5V','F',.3,pin(38),(pin(38)[0],137.6),(pin(37)[0],137.6))
    path('+5V','F',.6,(140.03,137.05),(138.58,138.5),(137.55,138.4)); path('+5V','F',.3,(140.125,137.6),(139.8,137.28)); via('+5V',138.65,138.55)
    path('/ISET','F',.25,pin(35),(135.7625,pin(35)[1]))
    # --- logic pins, inwards, then on the back to the right
    ya,yb=YC+3.09,YC+2.505
    for p,n,x,y in [(39,'+3V3',141.2,ya),(41,'/SDA',142.05,ya),(42,'/SCL',142.575,yb),(43,'/ADDR1',143.1,ya),(46,'/SDB',144.625,yb)]:
        px,py=pin(p); ye=YC+R0-.1; path(n,'F',.2,(px,py),(px,ye),(x,ye-abs(x-px)),(x,y)); via(n,x,y,.55)
    path('+3V3','B',.2,(141.2,ya),(141.2,138.3),(141.3,138.4),(153.75,138.4),(154.2,137.95)); via('+3V3',154.2,137.95)
    path('/SDA','B',.2,(142.05,ya),(142.05,137.78),(142.32,138.05),(153.2,138.05),(153.85,137.4),(155.6,137.4),(156.25,138.05),(165.7,138.05),(166.3,137.45),(166.3,136.446),(167.706,135.04))
    path('/ADDR1','B',.2,(143.1,ya),(143.51,137.7),(153.0,137.7),(153.7,137.0),(164.4,137.0)); via('/ADDR1',164.4,137.0); path('/ADDR1','F',.25,(164.4,137.0),(163.2,136.0875))
    path('/SCL','B',.2,(142.575,yb),(143.6,yb),(144.245,137.35),(152.6,137.35),(154.0,135.95),(154.0,134.9),(154.35,134.55),(155.3,134.55))
    path('/SDB','B',.2,(144.625,yb),(144.92,137.0),(150.0,137.0),(152.2,134.8),(153.2,134.8)); via('/SDB',153.2,134.8); path('/SDB','F',.25,(153.2,134.8),(153.2,136.0875))
    # --- address jumpers (back)
    for x in (155.3,158.3,161.3): path('/ADDR1','B',.25,(x,137.0),(x,135.85))
    path('/SCL','B',.25,(155.3,134.55),(155.3,133.9),(155.6,133.6),(165.6,133.6),(165.77,133.77),(168.976,133.77),(170.246,135.04))
    path('/SDA','F',.25,(167.706,135.04),(166.866,134.2),(163.2,134.2),(162.85,134.55)); via('/SDA',162.85,134.55); path('/SDA','B',.25,(162.85,134.55),(161.3,134.55))
    path('+3V3','F',.2,(156.22,137.95),(156.22,134.98),(156.8,134.4)); via('+3V3',156.8,134.4); path('+3V3','B',.25,(156.8,134.4),(157.2,134.55),(158.3,134.55))
    # --- 3.3 V regulator
    path('+3V3','F',.4,(151.2,137.95),(157.2625,137.95)); path('+5V','F',.5,(160.2,138.8),(161.2,137.95),(160.15,136.9),(159.1375,136.9)); via('+5V',160.2,138.8)
    # --- 5 V along the bottom edge (back): left supply area, C6, C7, chip, regulator, OUT pin 1, wire pads
    path('+5V','B',.5,(123.2,138.93),(173.57,138.93),(174.2,138.3),(174.2,131.2),(174.85,130.55),(179.14,130.55),(179.14,132.0)); path('+5V','B',.5,(174.2,132.5),(170.246,132.5))
    for x in (123.2,124.0): via('+5V',x,138.85)
    via('+5V',134.1,138.8); path('+5V','F',.5,(134.1,138.8),(132.6,138.8),(131.95,138.4))
    path('+5V','B',.8,(106.14,130.2),(106.14,131.394),(107.246,132.5))
def i2c():
    """SDA and SCL to the wire pads on the left edge: along rows 7 and 6 under the LED bodies."""
    g=lambda c,r,dx: led_xy(c,r)[0]+dx
    a,b=channel('/SDA',7,1,19,g(1,7,2.4),g(19,7,2.4),False)
    path('/SDA','F',.2,a,(a[0],131.6),(108.68,131.75)); via('/SDA',108.68,131.75); path('/SDA','B',.25,(108.68,131.75),(108.68,130.2))
    path('/SDA','F',.2,b,(b[0],135.585),(170.8,136.31),(168.976,136.31),(167.706,135.04))
    path('/SDA','F',.25,(b[0],130.2),(181.6,130.2),(181.68,130.28)); via('/SDA',181.68,130.28); path('/SDA','B',.25,(181.68,130.28),(181.68,132.0))
    a,b=channel('/SCL',6,2,18,g(2,6,1.75),g(18,6,1.75),False)
    via('/SCL',*a); path('/SCL','B',.25,a,(a[0],130.0)); via('/SCL',*b)
    v=(g(18,7,2.4),128.42); path('/SCL','B',.2,b,(b[0],v[1]-(v[0]-b[0])),v); via('/SCL',*v)
    path('/SCL','F',.2,v,(v[0],130.995),(168.976,131.946),(168.976,133.77),(170.246,135.04))
    path('/SCL','B',.25,(170.246,135.04),(172.7,135.04)); via('/SCL',172.7,135.04)
    path('/SCL','F',.25,(172.7,135.04),(172.7,131.25),(173.0,130.95),(183.67,130.95),(184.22,130.4)); via('/SCL',184.22,130.4); path('/SCL','B',.25,(184.22,130.4),(184.22,132.0))
def tracks():
    out.clear(); field(); fanout(); i2c(); return out
