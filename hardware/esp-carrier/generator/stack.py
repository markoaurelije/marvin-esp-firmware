# Helpers for the renders and for the case.
#   stack.py strip carrier.kicad_pcb out.kicad_pcb             drops the 3D bodies of what stays empty with the new tile (J3 has wires, no socket)
#   stack.py stack tile.kicad_pcb carrier.step out.kicad_pcb   both boards seen from the front: the carrier turned around, 1.5 mm behind the tile
import sys; sys.path.insert(0,'/g')
import pcbnew, design as D
GAP=1.5
b=pcbnew.LoadBoard(sys.argv[2])
if sys.argv[1]=='strip':
    for f in b.GetFootprints():
        if f.GetReference() in D.OLD_TILE+['J3']: f.Models().clear()
else:
    f=pcbnew.FOOTPRINT(b); f.SetReference('CARRIER'); f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f); f.SetPosition(pcbnew.VECTOR2I_MM(100,100))
    m=pcbnew.FP_3DMODEL(); m.m_Filename=sys.argv[3]; m.m_Rotation=pcbnew.VECTOR3D(0,180,0); m.m_Offset=pcbnew.VECTOR3D(93.1,0,-(1.6+GAP)); f.Models().push_back(m)
b.Save(sys.argv[-1])
