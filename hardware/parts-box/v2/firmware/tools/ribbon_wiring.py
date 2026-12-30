"""Draws how the sensors, the ribbon cable and the perfboard are connected: python3 tools/ribbon_wiring.py ../renders/ribbon_wiring.svg"""
import sys
W,H=1700,1170; o=[]
def t(x,y,s,size=24,c="#222",a="start",w=400): o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>')
def r(x,y,w,h,f,s="none",rx=0,sw=2): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
def l(p,c="#333",w=4): o.append(f'<path d="M'+" L".join(f"{x} {y}" for x,y in p)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
def dot(x,y,c="#333"): o.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{c}"/>')
r(0,0,W,H,"#fff")
t(40,62,"Sensors, ribbon cable and perfboard",42,w=700)
r(30,100,650,1040,"#eef3f7","#b8c6d2",14); r(900,100,500,1040,"#f8f1e4","#d8c49a",14); r(1440,100,230,1040,"#1d2733","none",14)
t(355,145,"In the box: 5 sensors",28,a="middle",w=700); t(790,145,"Ribbon cable",28,a="middle",w=700); t(1140,145,"Perfboard in the stand",28,a="middle",w=700); t(1555,145,"ESP32",28,"#fff","middle",700)
Y=lambda n: 205+(n-1)*88+(30 if n>4 else 0)
RED,BLK,ORG,GRN="#d92020","#111","#e07818","#1a8a3c"
col={1:RED,2:ORG,3:ORG,4:ORG,5:BLK,**{n:GRN for n in range(6,11)}}
def esp(y,s,c): o.append(f'<circle cx="1465" cy="{y}" r="11" fill="{c}" stroke="#fff" stroke-width="3"/>'); t(1492,y+10,s,28,"#fff",w=700)
def sens(x,y,n,p,q,kind):
    r(x,y-30,130,60,"#fff","#445",8); t(x+65,y-3,f"Sensor {n}",21,a="middle",w=700); t(x+65,y+20,kind,17,"#555","middle"); t(x-7,y-9,p,20,"#222","end",700); t(x+137,y-9,q,20,"#222",w=700)
def res(x,y,s): r(x,y-19,110,38,"#fff","#445",4); t(x+55,y+8,s,22,a="middle",w=700)
for n in range(1,11):
    l([(680,Y(n)),(900,Y(n))],col[n],6); r(768,Y(n)-20,44,40,"#fff",col[n],8,3); t(790,Y(n)+9,n,24,a="middle",w=700)
# LEDs
bx=90; l([(680,Y(1)),(bx,Y(1)),(bx,Y(4))],RED); dot(bx,Y(2),RED); dot(bx,Y(3),RED)
for n,(a,b) in {2:(1,2),3:(3,4),4:(5,None)}.items():
    y=Y(n); l([(bx,y),(170,y)],RED); sens(170,y,a,"1","2","LED")
    if b: l([(300,y),(430,y)],ORG); sens(430,y,b,"1","2","LED"); l([(560,y),(680,y)],ORG)
    else: l([(300,y),(680,y)],ORG)
# light sensors
l([(680,Y(5)),(bx,Y(5)),(bx,Y(10))],BLK)
for i in range(5):
    y=Y(6+i); l([(bx,y),(300,y)],BLK); sens(300,y,i+1,"4","3","light sensor"); l([(430,y),(680,y)],GRN)
    if i<4: dot(bx,y,BLK)
# perfboard
l([(900,Y(1)),(1465,Y(1))],RED); esp(Y(1),"5V",RED)
cx=1105
for n,s in ((2,"150 ohm"),(3,"150 ohm"),(4,"220 ohm")): l([(900,Y(n)),(940,Y(n))],ORG); res(940,Y(n),s); l([(1050,Y(n)),(cx,Y(n))],ORG)
l([(cx,Y(2)),(cx,Y(4))],ORG); dot(cx,Y(3),ORG); dot(cx,Y(2),ORG)
qx,qy=1178,Y(3)+8                          # transistor, base from the right
l([(cx,Y(2)),(qx-22,Y(2)),(qx-22,qy-32),(qx+12,qy-12)],ORG)
l([(qx+12,qy+12),(qx-22,qy+32),(qx-22,Y(5))],BLK); l([(qx+12,qy-30),(qx+12,qy+30)],"#111",7)
o.append(f'<circle cx="{qx}" cy="{qy}" r="46" fill="none" stroke="#445" stroke-width="3"/><path d="M{qx-20} {qy+31} l17 -1 l-9 -15 z" fill="#111"/>')
l([(qx+12,qy),(1262,qy)]); res(1262,qy,"1 kohm"); l([(1372,qy),(1465,qy)]); esp(qy,"25","#777")
t(1236,qy-72,"NPN transistor",22,w=700); t(1236,qy-46,"BC337, 2N2222",19,"#555")
t(qx-34,qy-50,"C",19,"#555","end",700); t(qx-34,qy+62,"E",19,"#555","end",700); t(qx+53,qy-12,"B",19,"#555",w=700)
l([(900,Y(5)),(1465,Y(5))],BLK); dot(qx-22,Y(5),BLK); esp(Y(5),"GND",BLK)
vy=Y(10)+76; vx=1345; VIO="#8a3fc0"; esp(vy,"3V3",VIO)
l([(vx,Y(6)+40),(vx,vy),(1465,vy)],VIO)
for i,g in enumerate(("36 (VP)","39 (VN)","34","35","32")):
    y=Y(6+i)
    if i: r(vx-6,y-8,12,16,"#f8f1e4")          # the signal passes over the 3.3 V line
    l([(900,y),(1465,y)],GRN); esp(y,g,GRN); dot(980,y,GRN); l([(980,y),(980,y+40),(1080,y+40)],GRN); res(1080,y+40,"10 kohm"); l([(1190,y+40),(vx,y+40)],VIO); dot(vx,y+40,VIO)
open(sys.argv[1],"w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">\n'+"\n".join(o)+"\n</svg>\n")
