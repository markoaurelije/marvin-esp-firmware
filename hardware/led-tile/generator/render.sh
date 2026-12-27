# 3D renders: front and back
set -e
R="kicad-cli pcb render --quality high --background opaque -w 2400"; O=/h/renders
rm -rf /t/r && mkdir -p /t/r && cp -r /w /t/r/b; B=/t/r/b/marvin2_led_tile.kicad_pcb
$R --height 1400 --zoom 1.25 --side top -o $O/tile_front.png $B >/dev/null 2>&1 &
$R --height 1400 --zoom 1.25 --side bottom -o $O/tile_back.png $B >/dev/null 2>&1 &
wait
