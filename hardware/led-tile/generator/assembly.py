# Assembly drawing of the front, enlarged to A4 landscape: reference and value in every part. The bar on an LED marks the cathode.
import pcbnew, subprocess, cairosvg, re
from pcbnew import VECTOR2I_MM as V, FromMM as MM, F_Fab, Dwgs_User
b=pcbnew.LoadBoard('/w/marvin2_led_tile.kicad_pcb')
def text(s,x,y,h,ang=0):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(F_Fab); t.SetTextSize(V(h,h)); t.SetTextThickness(MM(h*.14)); t.SetPosition(V(x,y)); t.SetTextAngleDegrees(ang); b.Add(t)
for f in b.GetFootprints():
    r=f.GetReference(); p=f.GetPosition(); x,y=pcbnew.ToMM(p.x),pcbnew.ToMM(p.y); v=f.GetValue().split()[0]
    f.Reference().SetVisible(False); f.Value().SetVisible(False)
    for g in f.GraphicalItems():
        if g.GetClass()=='PCB_TEXT': g.SetLayer(Dwgs_User)
    if r[0]=='D': text(r,x-.15,y-.15,.62,-45)
    elif r[0] in 'CR':
        if f.GetOrientationDegrees()%180==90: text(r,x,y+(2.3 if r=='C1' else 1.6),.6); text(v,x,y,.4,90)
        else: text(r,x-1.75-.35*(len(r)>2),y,.6); text(v,x,y,.4)
    elif r=='U1': text('U1',x,y-.8,1); text('IS31FL3733',x,y+.8,.6)
    elif r=='U2': text('U2',x,y,.6,90)
    elif r in('J1','J2'): text(f.GetValue()+' socket',x-1.27,y-2.1,.6); text('on the back',x-1.27,y+6.3,.5)
b.Save('/t/assembly.kicad_pcb')
subprocess.run('kicad-cli pcb export svg --layers F.Fab,Edge.Cuts --mode-single --page-size-mode 2 --exclude-drawing-sheet --black-and-white -o /t/assembly.svg /t/assembly.kicad_pcb',shell=True,check=True,stdout=subprocess.DEVNULL)
s=open('/t/assembly.svg').read(); m=re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"',s); w,h=map(float,m.groups()); k=277/w
s=s.replace(m.group(0),'x="10mm" y="%.1fmm" width="277mm" height="%.1fmm"'%((210-h*k)/2,h*k)); s=s[s.index('<svg'):]
cairosvg.svg2pdf(bytestring=('<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm"><text x="40" y="60" font-size="16" font-family="sans-serif">MarVin2 LED tile rev 2.1, front. The bar on each LED marks the cathode (lower right).</text>'+s+'</svg>').encode(),write_to='/h/fab/assembly_front.pdf')
