# Large assembly drawing (3:1) of the parts side: labels from the silkscreen, values in the middle of the parts
import sys; sys.path.insert(0,'/g')
import pcbnew, subprocess, cairosvg
from placement import *
b=pcbnew.LoadBoard('/w/marvin2_esp_carrier.kicad_pcb')
for f in b.GetFootprints():
    v=f.Value()
    if f.GetReference()[0] in 'RC' and not f.IsFlipped(): v.SetPosition(f.GetPosition()); v.SetTextSize(pcbnew.VECTOR2I_MM(.7,.8)); v.SetTextThickness(pcbnew.FromMM(.1)); v.SetTextAngleDegrees(f.GetOrientationDegrees()%180)
    elif f.GetReference() in ('U2','U3','U5','D1','F1','D2'): v.SetPosition(f.GetPosition()); v.SetTextSize(pcbnew.VECTOR2I_MM(.6,.7)); v.SetTextThickness(pcbnew.FromMM(.1))
    else: v.SetVisible(False)
for f in b.GetFootprints():      # the labels inside the parts would cover the values
    for i in f.GraphicalItems():
        if i.GetClass()=='PCB_TEXT' and i.GetLayer()==pcbnew.F_Fab: i.SetLayer(pcbnew.Dwgs_User)
for s,y in (('Old tile only: U4 R11 R12 R13 R16 R17 C9, J1 and J2 on the other side.',142.0),('ESP32-C3: fit R21, leave R10 empty. ESP8266: fit R10, leave R21 empty.',144.0)):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(pcbnew.F_Fab); t.SetTextSize(pcbnew.VECTOR2I_MM(1.1,1.1)); t.SetPosition(pcbnew.VECTOR2I_MM((X0+X1)/2,y)); b.Add(t)
b.Save('/t/assembly.kicad_pcb')
subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Fab,F.SilkS,Edge.Cuts','--page-size-mode','2','--exclude-drawing-sheet','--mode-single','--black-and-white','-o','/t/assembly.svg','/t/assembly.kicad_pcb'],check=True,stdout=subprocess.DEVNULL)
cairosvg.svg2pdf(url='/t/assembly.svg',write_to='/h/fab/assembly_top.pdf',scale=3)
