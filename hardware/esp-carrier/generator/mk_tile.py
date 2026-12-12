import pcbnew, re, xml.etree.ElementTree as ET
from pcbnew import VECTOR2I_MM as V, FromMM as MM
F='/usr/share/kicad/footprints/'
MAP={'LED-1206':'LED_SMD:LED_1206_3216Metric','SO24W':'Package_SO:SOIC-24W_7.5x15.4mm_P1.27mm','SO8':'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
'R0603':'Resistor_SMD:R_0603_1608Metric','1206':'Capacitor_SMD:C_1206_3216Metric','EIA3216':'Capacitor_Tantalum_SMD:CP_EIA-3216-18_Kemet-A',
'TC38H':'Crystal:Crystal_C38-LF_D3.0mm_L8.0mm_Horizontal','SOD-123':'Diode_SMD:D_SOD-123'}
X=lambda ex:100+ex; Y=lambda ey:200-ey
r=ET.parse('/w/tile/MarVin2_LED.brd').getroot(); bd=r.find('drawing/board')
b=pcbnew.BOARD()
for w in bd.find('plain'):
    if w.tag=='wire' and w.get('layer')=='20':
        x1,y1,x2,y2=[float(w.get(k)) for k in ('x1','y1','x2','y2')]
        s=pcbnew.PCB_SHAPE(b); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05))
        if w.get('curve'):
            cx,cy=(x1+x2)/2,(y1+y2)/2; rad=abs(x2-x1)/2
            s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(V(X(x1),Y(y1)),V(X(cx),Y(cy-rad)),V(X(x2),Y(y2)))
        else:
            s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(X(x1),Y(y1))); s.SetEnd(V(X(x2),Y(y2)))
        b.Add(s)
n=0
for e in bd.find('elements'):
    pk=e.get('package'); rot=e.get('rot','R0'); mir='M' in rot; ang=float(re.sub(r'[^0-9.]','',rot) or 0)
    x,y=X(float(e.get('x'))),Y(float(e.get('y')))
    if pk=='2X3':
        lib,name='Connector_PinSocket_2.54mm','PinSocket_2x03_P2.54mm_Vertical'
        fp=pcbnew.FootprintLoad(F+lib+'.pretty',name); b.Add(fp)
        fp.SetPosition(V(x-2.54,y)); fp.Flip(fp.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetReference(e.get('name')); n+=1; continue
    if pk not in MAP: continue
    lib,name=MAP[pk].split(':')
    fp=pcbnew.FootprintLoad(F+lib+'.pretty',name); b.Add(fp)
    fp.SetReference(e.get('name')); fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(ang-90 if pk.startswith('SO') and pk!='SOD-123' else ang)
    if mir: fp.Flip(fp.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    n+=1
print('placed',n)
b.Save('/w/tile/tile.kicad_pcb')
