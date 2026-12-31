"""Draws which pin of which sensor goes to which wire of the ribbon cable: python3 tools/sensor_wiring.py ../renders/sensor_wiring.svg"""
import sys
W,H=1700,1090; o=[]
def t(x,y,s,size=24,c="#222",a="middle",w=400): o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>')
def l(p,c,w=5):
    d="M"+" L".join(f"{x} {y}" for x,y in p)
    o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w+8}"/><path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
def dot(x,y,c): o.append(f'<circle cx="{x}" cy="{y}" r="10" fill="{c}" stroke="#fff" stroke-width="2"/>')
RED,BLK,ORG,GRN="#d92020","#111","#e07818","#1a8a3c"
col={1:RED,2:ORG,3:ORG,4:ORG,5:BLK,**{n:GRN for n in range(6,11)}}
# pin: wire of the ribbon, or (sensor, pin) for the two links between sensors
PINS={1:{1:1,2:(2,1),3:6,4:5},2:{1:(1,2),2:2,3:7,4:5},3:{1:1,2:(4,1),3:8,4:5},4:{1:(3,2),2:3,3:9,4:5},5:{1:1,2:4,3:10,4:5}}
POS={1:2,2:6,3:7,4:13,5:14}
X=lambda s: 155+(s-1)*272
Y=lambda n: 520+(n-1)*50
DX={4:-105,1:-75,2:75,3:105}; PY={1:300,2:300,3:230,4:230}; LINK=440
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
t(40,58,"From the sensors to the ribbon cable",42,a="start",w=700)
t(40,98,"Sensors seen from below, as they lie in the holder. The side with the cut corner points to the middle.",25,"#555","start")
t(1545,440,"Ribbon cable",28,w=700); t(1545,474,"wire 1 is red",22,"#555")
for n in range(1,11): l([(40,Y(n)),(1600,Y(n))],col[n],5)
for s in PINS:
    for p in (4,3,1,2):
        q=PINS[s][p]; x=X(s)+DX[p]; y0=PY[p]
        if isinstance(q,int): l([(X(s)+(48 if p in(2,3) else -48),y0),(x,y0),(x,Y(q))],col[q])
        elif p==2: l([(X(s)+48,y0),(x,y0),(x,LINK),(X(q[0])-75,LINK),(X(q[0])-75,300),(X(q[0])-48,300)],ORG)
for s in PINS:
    for p,q in PINS[s].items():
        if isinstance(q,int): dot(X(s)+DX[p],Y(q),col[q])
for s in PINS:
    x=X(s)
    o.append(f'<path d="M{x-52} 180 H{x+52} V350 H{x-30} L{x-52} 328 Z" fill="#3a4048" stroke="#111" stroke-width="3"/>')
    o.append(f'<rect x="{x-38}" y="194" width="76" height="62" fill="#8d97a3"/><path d="M{x-38} 272 H{x+38} V336 H{x-24} L{x-38} 322 Z" fill="#cfd6de"/>')
    t(x,232,"light",18,"#111"); t(x,311,"LED",18,"#111")
    t(x,155,f"Sensor {s}",28,w=700); t(x,384,f"position {POS[s]}",22,"#555")
    for p in DX:
        px=x+(66 if p in(2,3) else -66); py=PY[p]
        o.append(f'<circle cx="{px}" cy="{py}" r="16" fill="#fff" stroke="#111" stroke-width="2.5"/>'); t(px,py+7,p,21,w=700)
for n in range(1,11):
    o.append(f'<rect x="1522" y="{Y(n)-20}" width="46" height="40" rx="8" fill="#fff" stroke="{col[n]}" stroke-width="3"/>'); t(1545,Y(n)+9,n,24,w=700)
o.append('<path d="M1622 560 V930 L1680 745 Z" fill="#c9d3dd"/>'); t(1640,1000,"to the",22,"#555"); t(1640,1026,"stand",22,"#555")
dot(56,1021,"#555"); t(80,1030,"Dot = soldered together. Where lines only cross, they are not connected.",24,"#333","start")
t(80,1066,"One wire goes from sensor 1 straight to sensor 2, and one from sensor 3 to sensor 4 (pin 2 to pin 1).",24,"#333","start")
open(sys.argv[1],"w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">\n'+"\n".join(o)+"\n</svg>\n")
