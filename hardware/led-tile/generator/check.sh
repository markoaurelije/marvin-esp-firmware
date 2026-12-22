# 3D models of both boards (from copies: the source folders are mounted read-only), then check.py
set -e
rm -rf /t/k /t/*.stl; mkdir -p /t/k/s1 /t/k/s2; cp -r /w /t/k/w; cp -r /c /t/k/c
# own output folder each: KiCad writes a temporary file with a fixed name there
(cd /t/k/w; kicad-cli pcb export stl --subst-models --force -o /t/k/s1/tile.stl marvin2_led_tile.kicad_pcb >/t/stl1.log 2>&1) &
(cd /t/k/c; kicad-cli pcb export stl --subst-models --force -o /t/k/s2/carrier.stl marvin2_esp_carrier.kicad_pcb >/t/stl2.log 2>&1) &
wait
python3 /g/check.py 2>&1 | grep -v "memory leak" | tee /t/check.txt
