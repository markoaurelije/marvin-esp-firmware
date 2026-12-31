#!/usr/bin/env python3
"""Draws how the sensors find the position of the lid, with the pattern from LidCode.h.
   python3 firmware/tools/position_sensing.py renders/position_sensing.svg"""
import re, sys
from math import cos, sin, radians
from pathlib import Path
code = (Path(__file__).parent.parent / "src/LidCode.h").read_text()
PAT = re.search(r'LID_PATTERN\b[^"]*"([01]{24})"', code)[1]
SEN = [int(n) for n in re.search(r"LID_SENSORS\b[^{]*\{([^}]*)\}", code)[1].split(",")]
W,H=1700,1690; o=[]
def t(x,y,s,z=26,c="#222",a="start",w=400): o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>')
def r(x,y,w,h,f,s="none",rx=0,sw=2): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
def ln(x,y,X,Y,c,w=6,d=""): o.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {d}/>')
def head(x,y,up,c="#d92020"):
    k=-1 if up else 1; o.append(f'<path d="M{x-13} {y-k*20} L{x+13} {y-k*20} L{x} {y+k*4} z" fill="{c}"/>')
r(0,0,1700,1700,"#fff")
t(40,60,"1. One sensor looks down at the lid",36,w=700)
for x,win in ((60,0),(900,1)):
    r(x,110,740,90,"#3d434c"); t(x+20,163,"Centre holder, stays still",24,"#fff")
    r(x+370,140,130,60,"#e8781c"); t(x+435,178,"Sensor",24,"#fff","middle",700)
    if win: r(x,240,350,60,"#e4e4de","#777"); r(x+520,240,220,60,"#e4e4de","#777"); t(x+20,279,"Lid, turns",24); t(x+435,390,"",20)
    else: r(x,240,740,60,"#e4e4de","#777"); t(x+20,279,"Lid, turns",24)
    if win:
        ln(x+410,205,x+410,345,"#d92020"); head(x+410,360,False); t(x+20,350,"Window in the lid: no light comes back",27,w=700); o[-1]=""
        t(x,410,"Window: the light goes through, none comes back = 0",28,w=700)
    else:
        ln(x+410,205,x+432,236,"#d92020"); ln(x+438,236,x+458,215,"#d92020"); head(x+461,208,True)
        t(x,410,"Plastic: the infrared light comes back = 1",28,w=700)
t(40,500,"2. Five sensors read a pattern of 24 fields around the lid (seen from above)",36,w=700)
def read(p): return "".join(PAT[(k-p)%24] for k in SEN)
def ring(cx,cy,p,title):
    P=lambda R,a:(cx+R*cos(radians(a)),cy+R*sin(radians(a)))      # angle clockwise on the page, 0 = right
    ang=lambda k: 90-15*k                                          # slider at the bottom, positions to the right
    for f in range(24):
        a=ang(f+p); q=[P(255,a-7.5),P(255,a+7.5),P(175,a+7.5),P(175,a-7.5)]
        b=PAT[f]; o.append(f'<path d="M{q[0][0]:.1f} {q[0][1]:.1f} A255 255 0 0 1 {q[1][0]:.1f} {q[1][1]:.1f} L{q[2][0]:.1f} {q[2][1]:.1f} A175 175 0 0 0 {q[3][0]:.1f} {q[3][1]:.1f} z" fill="{"#e4e4de" if b=="1" else "#39424e"}" stroke="#fff" stroke-width="3"/>')
    a=ang(p); q=[P(262,a-7),P(262,a+7),P(300,a+7),P(300,a-7)]
    o.append('<path d="M'+" L".join(f"{x:.1f} {y:.1f}" for x,y in q)+' z" fill="#2f7fd6"/>')
    for i,k in enumerate(SEN):
        x,y=P(215,ang(k)); o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="21" fill="#e8781c" stroke="#fff" stroke-width="3"/>'); t(x,y+9,str(i+1),25,"#fff","middle",700)
        x,y=P(140,ang(k)); t(x,y+12,PAT[(k-p)%24],36,"#c25a08","middle",700)
    t(cx,cy-12,title,30,a="middle",w=700); t(cx,cy+34,read(p),40,"#c25a08","middle",700)
ring(400,850,0,"Closed"); ring(1290,850,1,"Position 1")
ln(690,850,960,850,"#2f7fd6",8); o.append('<path d="M955 832 L985 850 L955 868 z" fill="#2f7fd6"/>'); t(835,825,"one click",28,a="middle",w=700); t(835,895,"15 degrees",26,"#555","middle")
y=1205
for x,f,s in ((60,"#e4e4de","plastic = 1"),(290,"#39424e","window = 0"),(520,"#e8781c","sensor, stays still"),(820,"#2f7fd6","opening of the lid, turns with it")): r(x,y-24,32,32,f,"#999",4,1); t(x+44,y+2,s,25)
t(40,1290,"3. Every position gives a different code",36,w=700)
codes=[read(p) for p in range(24)]; assert len(set(codes))==24 and "00000" not in codes and "11111" not in codes
assert all(sum(a!=b for a,b in zip(codes[i],codes[(i+1)%24]))>=2 for i in range(24))
for p,c in enumerate(codes):
    x=40+(p%8)*204; yy=1325+(p//8)*82; r(x,yy,192,70,"#f4f6f8","#c4ccd4",8); t(x+14,yy+44,"Closed" if p==0 else str(p),23,"#555",w=700)
    for i,b in enumerate(c): r(x+98+i*17,yy+20,14,30,"#e4e4de" if b=="1" else "#39424e","#888",2,1)
t(40,1615,"Neighbouring codes always differ in at least two sensors. Never all plastic or all windows:",25,"#555"); t(40,1650,"this shows the firmware that the cable or the box is missing.",25,"#555")
open(sys.argv[1],"w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1700 1700" width="1700" height="1700" font-family="Helvetica, Arial, sans-serif">'+"\n".join(o)+"</svg>")
