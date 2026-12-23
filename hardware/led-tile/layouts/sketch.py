#!/usr/bin/env python3
"""To-scale layout study for the LED tile with one IS31FL3733: checks part overlaps and draws layouts.svg.
KiCad coordinates: X = 100 + eagle_x, Y = 200 - eagle_y (Y down). Front view, LEDs towards you.
SMD boxes are KiCad courtyards, through-hole pins are pad outlines. Chip lands follow the Lumissil datasheet (October 2024).
Placement only: nothing is routed."""
import math, os
S2=math.sqrt(.5)
COLS=[102.625+3.5*i for i in range(24)]; ROWS=[102.562+3.5*i for i in range(8)]
CY={'0805':(3.4,1.96),'1206':(4.56,2.3),'sot23':(3.84,3.4)}
# span over the lands, land length, land width, pitch, body, thermal land
CHIP={'eTQFP-48':dict(span=9.41,l=1.17,w=.30,p=.50,body=7.0,ep=4.11),'QFN-48':dict(span=6.60,l=.75,w=.20,p=.40,body=6.0,ep=4.6)}
HEAD=3.2          # keep-out radius of an M3 screw head, same as on the carrier
XC=142.875        # chip on the centre line of the LED field: the left and right halves meet there
def led(cx,cy,l,w): return [(cx+(a-p)*S2,cy+(a+p)*S2) for a,p in((-l,-w),(l,-w),(l,w),(-l,w))]
def zig_left(yb,x=102.246,tab=False):
    p=[(101.687,100),(100,101.687)]
    for i in range(8):
        y=103.437+3.5*i
        if i<7: p+=[(101.75,y),(100,y+1.75)]
    if tab: return p+[(105.746,131.936),(105.746,138.5),(102.746,141.5),(102.746,yb)]
    return p+[(x,p[-1][1]+x-100),(x,yb)]
def zig_right(yb,tab=False):
    p=[(182.313,100),(185.75,103.437)]
    for i in range(7): p+=[(184,105.187+3.5*i),(185.75,106.937+3.5*i)] if i<6 else [(184,126.187)]
    if tab: return p+[(185.746,127.933),(185.746,129.9),(189.246,133.4),(189.246,137.8),(186.246,141),(186.246,yb)]
    return p+[(185.746,127.933),(185.746,yb)]
def outline(L):
    l,r=zig_left(L['yb'],tab=L['tab']),zig_right(L['yb'],L['tab'])
    if L['top'] is not None: l=[(101.687,L['top'])]+l; r=[(182.313,L['top'])]+r
    return l+r[::-1]
def layout(name,sub,yb,J,holes,chip=None,yc=0,parts=(),top=None,tab=False,old=False):
    return dict(name=name,sub=sub,yb=yb,J=J,holes=holes,chip=chip,yc=yc,parts=parts,top=top,tab=tab,old=old)
def around(yc,span,ys):
    """supply capacitors and resistors in one column on each side of the chip, bulk capacitors and regulator beside them"""
    d=span/2+.25+1.75; P=[]
    for y,n in zip(ys,('0.1u','0.47u','0.1u','0.47u','Rset')): P.append((n,XC-d,y,'0805'))
    for y,n in zip(ys,('0.47u','0.1u','0.47u','R','R')): P.append((n,XC+d,y,'0805'))
    if len(ys)<5: P+=[('Rset',XC-d-3.5,ys[0],'0805'),('R',XC+d+3.5,ys[0],'0805')]
    y=ys[2] if len(ys)<5 else yc
    return P+[('22u',XC-d-4.2,y+.4,'1206'),('3.3 V',XC+d+4.2,y+.6,'sot23'),('1u',XC+d+8,y-.5,'0805'),('1u',XC+d+8,y+1.6,'0805')]
TQ=dict(chip='eTQFP-48',yc=134.2,parts=around(134.2,9.41,[130.3+1.97*i for i in range(5)]))
QF=dict(chip='QFN-48',yc=133.55,parts=around(133.55,6.60,[130.3+2.0*i for i in range(4)]))
A=layout('A  eTQFP-48 chip, legs you can see (recommended)','39.5 x 85.75 mm. All SMD on the hot plate. 2 M3 holes, shared with the carrier.',139.5,132.5,[(112.8,136.2),(180.3,136.2)],**TQ)
B=layout('B  QFN-48 chip, pads under the chip','38 x 85.75 mm. All SMD on the hot plate. 2 M3 holes, shared with the carrier.',138.0,131.0,[(112.8,134.7),(180.3,134.7)],**QF)
C=layout('C  Like A, plus a strip with 2 more holes on top','45.6 x 85.75 mm. All SMD on the hot plate. 4 M3 holes: 2 shared, 2 for the tile only.',139.5,132.5,[(112.8,136.2),(180.3,136.2),(112.8,97.1),(178.9,97.1)],top=93.9,**TQ)
OLD=layout('Today (3x MAX7221 on the back)','50 x 89.2 mm. SMD parts on both sides, no screw holes.',150,142.5,[],tab=True,old=True)
def boxes(L):
    out=[(n,x-CY[t][0]/2,y-CY[t][1]/2,x+CY[t][0]/2,y+CY[t][1]/2) for n,x,y,t in L['parts']]
    if L['chip']: s=CHIP[L['chip']]['span']/2+.25; out.append(('chip',XC-s,L['yc']-s,XC+s,L['yc']+s))
    for n,x in(('J1',104.706),('J2',167.706)): out.append((n,x-.85,L['J']-.85,x+2.54+.85,L['J']+5.08+.85))
    return out
def inside(p,poly):
    c=False
    for (x1,y1),(x2,y2) in zip(poly,poly[1:]+poly[:1]):
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1: c=not c
    return c
def check(L):
    bad=[]; b=boxes(L); poly=outline(L); ledbot=ROWS[-1]+2.8*S2
    for i,p in enumerate(b):
        for q in b[i+1:]:
            ox,oy=min(p[3],q[3])-max(p[1],q[1]),min(p[4],q[4])-max(p[2],q[2])
            if ox>.02 and oy>.02: bad.append('%s/%s overlap %.2f x %.2f'%(p[0],q[0],ox,oy))
        for hx,hy in L['holes']:
            d=math.hypot(max(p[1]-hx,0,hx-p[3]),max(p[2]-hy,0,hy-p[4]))
            if d<HEAD: bad.append('%s in screw-head zone (%.2f)'%(p[0],d))
        if not all(inside(c,poly) for c in((p[1],p[2]),(p[3],p[2]),(p[3],p[4]),(p[1],p[4]))): bad.append(p[0]+' crosses the outline')
        if p[2]<ledbot: bad.append('%s overlaps the last LED row by %.2f'%(p[0],ledbot-p[2]))
    for hx,hy in L['holes']:
        if not all(inside((hx+(HEAD-.02)*math.cos(k*math.pi/12),hy+(HEAD-.02)*math.sin(k*math.pi/12)),poly) for k in range(24)): bad.append('screw head at %.1f,%.1f crosses the outline'%(hx,hy))
        if hy>120 and (abs(hy-L['J']-3.7)>.01 or min(abs(hx-112.8),abs(hx-180.3))>.01): bad.append('hole does not match the carrier')
    return bad
# ---- drawing ----
def svg(Ls,path):
    o=[]; CW=116; W=2*CW; YS=[5,5]; esc=lambda s:s.replace('&','&amp;')
    def T(x,y,s,size=2.6,anchor='start',fill='#222',w=400): o.append(f'<text transform="translate({x:.2f} {y:.2f}) scale(.05)" font-size="{size*20:.0f}" text-anchor="{anchor}" fill="{fill}" font-weight="{w}">{esc(s)}</text>')
    for n_,L in enumerate(Ls):
        c=n_%2; y0=YS[c]; ox=c*CW
        top=L['top'] if L['top'] is not None else 100
        T(8+ox,y0+3,L['name'],3.6,w=700); T(8+ox,y0+7.2,L['sub'],2.35,fill='#444')
        dy=y0+11-top; dx=-92+ox; X=lambda x:x+dx; Y=lambda y:y+dy
        poly=lambda pts,**k:o.append('<polygon points="%s" %s/>'%(' '.join('%.3f,%.3f'%(X(a),Y(b)) for a,b in pts),' '.join('%s="%s"'%(a.replace('_','-'),v) for a,v in k.items())))
        rect=lambda x1,y1,x2,y2,**k:poly([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],**k)
        poly(outline(L),fill='#1f5b3a',stroke='#0c2e1c',stroke_width=.25)
        for cx in COLS:
            for cy in ROWS:
                for s in(-1,1): poly(led(cx+s*1.5*S2,cy+s*1.5*S2,.6,.7),fill='#d8b25a')
                poly(led(cx,cy,1.0,.8),fill='#fff7d1')
        c0=L['J']-142.5
        cp=[(106.5,116),(127.5,116),(127.5,123.5),(146.5,123.5),(146.5,116),(183.5,116),(183.5,149.5),(103.5,149.5),(103.5,141.5),(106.5,138.5)]
        poly([(a,b+c0) for a,b in cp],fill='none',stroke='#4aa3ff',stroke_width=.35,stroke_dasharray='1.4 .8')
        if L['old']:
            for i,x in enumerate((116.146,136.746,157.346)):
                for k in range(12):
                    for s in(-1,1): rect(x+s*4.65-1.02,139.3-6.985+1.27*k-.3,x+s*4.65+1.02,139.3-6.985+1.27*k+.3,fill='#d8b25a',fill_opacity=.45)
                rect(x-3.75,131.6,x+3.75,147,fill='#111',fill_opacity=.45,stroke='#fff',stroke_width=.25,stroke_dasharray='.8 .5'); T(X(x),Y(140.2),'IC%d (back)'%(i+1),2.4,'middle','#fff')
        if L['chip']:
            k=CHIP[L['chip']]; yc=L['yc']; r=k['span']/2-k['l']/2
            rect(XC-k['ep']/2,yc-k['ep']/2,XC+k['ep']/2,yc+k['ep']/2,fill='#d8b25a')
            for i in range(12):
                a=(i-5.5)*k['p']
                for s in(-1,1): rect(XC+a-k['w']/2,yc+s*r-k['l']/2,XC+a+k['w']/2,yc+s*r+k['l']/2,fill='#d8b25a'); rect(XC+s*r-k['l']/2,yc+a-k['w']/2,XC+s*r+k['l']/2,yc+a+k['w']/2,fill='#d8b25a')
            h=k['body']/2; rect(XC-h,yc-h,XC+h,yc+h,fill='#111',stroke='#999',stroke_width=.12); T(X(XC),Y(yc)+.2,'IS31FL',1.6,'middle','#fff'); T(X(XC),Y(yc)+2,'3733B' if 'TQ' in L['chip'] else '3733',1.6,'middle','#fff')
        for n,x,y,t in L['parts']:
            w,h=CY[t]; d=t=='sot23'
            rect(x-w/2+.2,y-h/2+.15,x+w/2-.2,y+h/2-.15,fill='#3b3b3b' if d else '#b9a58a',stroke='#eee',stroke_width=.1); T(X(x),Y(y)+.5,n,1.3,'middle','#fff' if d else '#222')
        for x in(104.706,167.706):
            for a in(0,2.54):
                for b in(0,2.54,5.08): o.append(f'<circle cx="{X(x+a):.2f}" cy="{Y(L["J"]+b):.2f}" r=".85" fill="#d8b25a"/><circle cx="{X(x+a):.2f}" cy="{Y(L["J"]+b):.2f}" r=".5" fill="#222"/>')
        for hx,hy in L['holes']: o.append(f'<circle cx="{X(hx):.2f}" cy="{Y(hy):.2f}" r="3.2" fill="none" stroke="#ff6b5e" stroke-width=".3"/><circle cx="{X(hx):.2f}" cy="{Y(hy):.2f}" r="1.6" fill="#fff" stroke="#ff6b5e" stroke-width=".2"/>')
        xr=X(190.5); o.append(f'<path d="M{xr} {Y(top)}V{Y(L["yb"])}M{xr-1} {Y(top)}h2M{xr-1} {Y(L["yb"])}h2" stroke="#444" stroke-width=".25"/>'); T(xr+1.2,Y((top+L['yb'])/2)+.9,'%.4g mm'%(L['yb']-top),2.8)
        YS[c]=Y(max(L['yb'],149.5+c0))+7
        if c: YS=[max(YS)]*2
    y0=max(YS); T(8,y0+1,'Front view, true scale. Red ring = M3 hole and screw head. Blue dashes = the carrier board behind the tile. 2x3 pins = the IN (left) and OUT (right) sockets on the back.',2.2,fill='#444')
    H=y0+4
    open(path,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.1f}" width="{W*10}" height="{H*10:.0f}" font-family="Helvetica,Arial,sans-serif"><rect width="100%" height="100%" fill="#fff"/>'+''.join(o)+'</svg>')
if __name__=='__main__':
    for L in(A,B,C): print(L['name'],'->',check(L) or 'no overlaps')
    here=os.path.dirname(os.path.abspath(__file__)); svg([A,B,C,OLD],os.path.join(here,'layouts.svg'))
