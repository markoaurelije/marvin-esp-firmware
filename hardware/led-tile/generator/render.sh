# 3D renders: front, back, and the sandwich with the carrier
set -e
R="kicad-cli pcb render --quality high --background opaque -w 2400"; O=/h/renders
rm -rf /t/r && mkdir -p /t/r && cp -r /w /t/r/b && cp -r /c /t/r/c; B=/t/r/b/marvin2_led_tile.kicad_pcb; S=/t/r/b/stack.kicad_pcb
(cd /t/r/c && kicad-cli pcb export step --subst-models --force -o /t/r/carrier.step marvin2_esp_carrier.kicad_pcb) >/t/step.log 2>&1
python3 /g/stack.py 2>/dev/null || true; [ -f $S ]
$R --height 1400 --zoom 1.25 --side top -o $O/tile_front.png $B >/dev/null 2>&1 &
$R --height 1400 --zoom 1.25 --side bottom -o $O/tile_back.png $B >/dev/null 2>&1 &
wait
$R --height 1400 --perspective --side bottom --rotate "35,0,-20" -o $O/sandwich_back.png $S >/dev/null 2>&1 &
$R --height 1000 --side front -o $O/sandwich_side.png $S >/dev/null 2>&1 &
wait
