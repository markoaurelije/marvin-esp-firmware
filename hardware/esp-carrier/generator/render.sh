# 3D renders: the board alone, and the sandwich with the tile and the USB-C module (assembly-3d/asm.kicad_pcb)
set -e
python3 /g/mk_asm.py 2>/dev/null
R="kicad-cli pcb render --quality high --floor --background opaque -w 2384"; A=/h/assembly-3d/asm.kicad_pcb
rm -rf /t/r && mkdir -p /t/r && cp -r /w /t/r/b    # the renderer writes project files next to its input
B=/t/r/b/marvin2_esp_carrier.kicad_pcb; O=/h/renders
$R --height 1064 --zoom 1.85 --side top -o $O/review/pcb_top.png $B >/dev/null 2>&1
$R --height 1064 --zoom 1.85 --side bottom -o $O/review/pcb_bottom.png $B >/dev/null 2>&1
$R --height 1568 --perspective --rotate "-40,0,20" -o $O/sandwich_front.png $A >/dev/null 2>&1
$R --height 1568 --perspective --zoom 0.9 --side bottom --rotate "35,0,-20" -o $O/sandwich_back.png $A >/dev/null 2>&1
$R --height 1568 --side front -o $O/sandwich_side.png $A >/dev/null 2>&1
rm -f /h/assembly-3d/asm.kicad_pro /h/assembly-3d/asm.kicad_prl
ls -la $O $O/review
