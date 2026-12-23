# tile + carrier for the renders: the carrier as one STEP model behind the tile, 2.54 + 8.5 mm between the boards, 10 mm higher
import pcbnew
b=pcbnew.LoadBoard('/t/r/b/marvin2_led_tile.kicad_pcb'); fp=pcbnew.FOOTPRINT(b); fp.SetReference('CARRIER'); fp.Reference().SetVisible(False); fp.Value().SetVisible(False); b.Add(fp)
m=pcbnew.FP_3DMODEL(); m.m_Filename='/t/r/carrier.step'; m.m_Offset=pcbnew.VECTOR3D(0,10,-(1.6+2.54+8.5+1.55)); fp.Models().push_back(m); b.Save('/t/r/b/stack.kicad_pcb')
