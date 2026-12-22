# board: parts, computed tracks (matrix.py), zones and silkscreen (finish.py), DRC with parity
set -eo pipefail
cd /w; P=marvin2_led_tile; B=/t/build/$P.kicad_pcb
rm -rf /t/build; mkdir -p /t/build; cp -r /w/MarVin2.pretty /w/fp-lib-table /w/$P.kicad_pro /w/$P.kicad_sch /t/build/
python3 /g/gen_pcb.py $B 2>&1 | grep -E "saved|Error|error"
python3 /g/mkpro.py /t/build/$P.kicad_pro
python3 /g/tracks.py $B load /t/matrix.json
python3 /g/finish.py $B 2>&1 | grep -vE "^$|memory leak"
cd /t/build; kicad-cli pcb drc --severity-all --schematic-parity -o /h/fab/drc.rpt $P.kicad_pcb >/dev/null || true
cp $P.kicad_pcb $P.kicad_pro /w/
grep -E "^\[|^\*\* Found" /h/fab/drc.rpt | sed 's/]:.*/]/' | sort | uniq -c
