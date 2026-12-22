# board from placement.py and tracks.json. "board.sh route": Freerouting first adds what tracks.json leaves open.
set -eo pipefail
cd /w; P=marvin2_esp_carrier; B=/t/build/$P.kicad_pcb
rm -rf /t/build; mkdir -p /t/build; cp -r /w/MarVin2.pretty /w/fp-lib-table /w/$P.kicad_pro /w/$P.kicad_sch /t/build/
python3 /g/gen_pcb.py $B | grep saved
python3 /g/mkpro.py /t/build/$P.kicad_pro
python3 /g/tracks.py $B load /g/tracks.json
if [ "$1" = route ]; then
  python3 /g/dsn.py $B export /t/route.dsn
  rm -f /t/route.ses
  # the only open +5V links are the LM339 side (about 20 mA) and the power LED, so 0.4 mm instead of the class's 0.8 mm
  python3 -I - <<'PY'
import re
s=open('/t/route.dsn').read()
n=re.subn(r'(\(class Power5V.*?\(width )\d+',r'\g<1>400',s,flags=re.S); assert n[1]==1,n[1]
open('/t/route.dsn','w').write(n[0])
PY
  timeout 600 java -jar /opt/freerouting.jar -de /t/route.dsn -do /t/route.ses -mp ${MP:-20} -mt 1 --gui.enabled=false > /t/fr.log 2>&1 || true
  tail -3 /t/fr.log
  python3 /g/dsn.py $B import /t/route.ses $B
  for i in 1 2 3 4 5 6 7 8; do python3 /g/dsn.py $B clean $B 2>/dev/null || break; done
  python3 /g/tracks.py $B dump /t/tracks.json    # look at it, then copy it to generator/tracks.json
fi
python3 /g/dsn.py $B finish $B 2>&1 | grep vias
python3 /g/silkfix.py $B; python3 /g/relabel.py $B > /t/relabel.log 2>&1 || { cat /t/relabel.log; exit 1; }
grep -E "ref (inside|to fab)" /t/relabel.log | tr '\n' ' ' || true; echo
cd /t/build; kicad-cli pcb drc --severity-all --schematic-parity -o /h/fab/drc.rpt $P.kicad_pcb >/dev/null || true
cp $P.kicad_pcb $P.kicad_pro /w/
grep -E "^\[|^\*\* Found" /h/fab/drc.rpt | sed 's/]:.*/]/' | sort | uniq -c
