set -e
bash /home/user/gen/mksch.sh
cd /home/user/proj
./run.sh kicad-cli sch export netlist -o /w/netlist.net marvin2_esp_carrier.kicad_sch >/dev/null
python3 -I - <<'PY'
import sys,json; sys.path.insert(0,'/home/user/gen')
from sexp import parse, find, find1
n=parse(open('/home/user/proj/netlist.net').read())[0]
m={}
for net in find(find1(n,'nets'),'net'):
    for node in find(net,'node'): m.setdefault(find1(node,'ref')[1],{})[find1(node,'pin')[1]]=find1(net,'name')[1]
json.dump(m,open('/home/user/proj/padnets.json','w'))
PY
