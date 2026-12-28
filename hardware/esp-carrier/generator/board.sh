# board from placement.py and tracks.json. "board.sh route": only adds what tracks.json leaves open, into /t/tracks.json.
set -eo pipefail
cd /w; P=marvin2_esp_carrier; B=/t/build/$P.kicad_pcb
rm -rf /t/build; mkdir -p /t/build; cp -r /w/MarVin2.pretty /w/fp-lib-table /w/sym-lib-table /w/MarVin2.kicad_sym /w/$P.kicad_pro /w/$P.kicad_sch /t/build/
python3 /g/gen_pcb.py $B | grep saved
python3 /g/mkpro.py /t/build/$P.kicad_pro
python3 /g/tracks.py $B load /g/tracks.json
if [ "$1" = route ]; then
  python3 /g/geo.py $B /t/geo.json; python3 -I /g/route.py /t/geo.json /g/tracks.json /t/tracks.json    # look at it, then copy it to generator/tracks.json
  exit
fi
python3 /g/dsn.py $B finish $B 2>&1 | grep vias
python3 /g/relabel.py $B > /t/relabel.log 2>&1 || { cat /t/relabel.log; exit 1; }
grep -E "ref (inside|to fab)" /t/relabel.log | tr '\n' ' ' || true; echo
cd /t/build; kicad-cli pcb drc --severity-all --schematic-parity -o /h/fab/drc.rpt $P.kicad_pcb >/dev/null || true
cp $P.kicad_pcb $P.kicad_pro /w/
grep -E "^\[|^\*\* Found" /h/fab/drc.rpt | sed 's/]:.*/]/' | sort | uniq -c
