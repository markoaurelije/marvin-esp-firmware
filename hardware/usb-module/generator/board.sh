# board from placement.py and tracks.json. "board.sh route": only adds what tracks.json leaves open, into /t/tracks.json.
set -eo pipefail
P=marvin2_usb_module; B=/t/build/$P.kicad_pcb
rm -rf /t/build; mkdir -p /t/build; cp /w/*.kicad_sym /w/sym-lib-table /w/$P.kicad_sch /t/build/
python3 /m/gen_pcb.py $B | grep saved
python3 /g/mkpro.py /t/build/$P.kicad_pro; python3 /m/labels.py project /t/build/$P.kicad_pro
python3 /g/tracks.py $B load /m/tracks.json
if [ "$1" = route ]; then
  python3 /g/geo.py $B /t/geo.json; python3 -I /g/route.py /t/geo.json /m/tracks.json /t/tracks.json $NETS     # look at it, then copy it to generator/tracks.json
  exit
fi
python3 /g/dsn.py $B finish $B 2>&1 | grep vias
python3 /m/labels.py $B 2>&1 | grep -E "ref (inside|to fab)|Error" || true
cd /t/build; kicad-cli pcb drc --severity-all --schematic-parity -o /h/fab/drc.rpt $P.kicad_pcb >/dev/null || true
cp $P.kicad_pcb $P.kicad_pro /w/
grep -E "^\[|^\*\* Found" /h/fab/drc.rpt | sed 's/]:.*/]/' | sort | uniq -c
