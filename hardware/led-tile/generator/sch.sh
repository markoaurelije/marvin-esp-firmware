# custom footprints, schematic from design.py, ERC, then pad -> net map for gen_pcb.py
set -e
cd /w; P=marvin2_led_tile
python3 -I /g/mkfp.py /w/MarVin2.pretty
python3 -I -c "import sys;sys.argv=['x','/w/$P.kicad_sch'];sys.path.insert(0,'/g');exec(open('/g/gen_sch.py').read())"
python3 -I /g/mkpro.py $P.kicad_pro
kicad-cli sch erc --severity-all -o /h/fab/erc.rpt $P.kicad_sch >/dev/null
kicad-cli sch export netlist -o /t/netlist.net $P.kicad_sch >/dev/null
grep -E "^\[|ERC messages" /h/fab/erc.rpt | sort | uniq -c
python3 -I - <<'PY'
import sys,json; sys.path.insert(0,'/g')
from sexp import parse, find, find1
n=parse(open('/t/netlist.net').read())[0]
m={}
for net in find(find1(n,'nets'),'net'):
    for node in find(net,'node'): m.setdefault(find1(node,'ref')[1],{})[find1(node,'pin')[1]]=find1(net,'name')[1]
json.dump(m,open('/t/padnets.json','w'))
PY
