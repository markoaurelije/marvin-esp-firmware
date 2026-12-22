import pcbnew
from pcbnew import VECTOR2I_MM as V
b=pcbnew.LoadBoard('/w/marvin2_esp_carrier.kicad_pcb')
fpd={f.GetReference():f for f in b.GetFootprints()}
def dummy(ref,pos,model,z):
    fp=pcbnew.FOOTPRINT(b); fp.SetReference(ref); fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    b.Add(fp); fp.SetPosition(pos)
    m=pcbnew.FP_3DMODEL(); m.m_Filename=model; m.m_Offset=pcbnew.VECTOR3D(0,0,z); fp.Models().push_back(m)
p1=[p for p in fpd['J1'].Pads() if p.GetNumber()=='1'][0].GetPosition()
dummy('TILE',p1,'${KIPRJMOD}/marvin2_tile.step',2.54+8.5)
j3=[p for p in fpd['J3'].Pads() if p.GetNumber()=='1'][0].GetPosition()
dummy('MOD',j3,'${KIPRJMOD}/ch9102_module.wrl',0)
b.Save('/h/assembly-3d/asm.kicad_pcb')
print('ok',pcbnew.ToMM(p1.x),pcbnew.ToMM(j3.x),pcbnew.ToMM(j3.y))
