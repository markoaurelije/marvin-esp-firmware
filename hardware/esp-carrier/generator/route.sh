set -e
cd /home/user/proj
./run.sh python3 /g/gen_pcb.py /w/marvin2_esp_carrier.kicad_pcb
python3 /home/user/gen/mkpro.py marvin2_esp_carrier.kicad_pro
./run.sh python3 /g/dsn.py /w/marvin2_esp_carrier.kicad_pcb export /w/route.dsn
rm -f route.ses
timeout 900 java -jar /home/user/tools/freerouting.jar -de route.dsn -do route.ses -mp ${MP:-40} -mt 1 --gui.enabled=false > fr.log 2>&1 || true
tail -3 fr.log
./run.sh python3 /g/dsn.py /w/marvin2_esp_carrier.kicad_pcb import /w/route.ses /w/marvin2_esp_carrier.kicad_pcb
for i in 1 2 3 4 5 6 7 8; do
  set +e; ./run.sh python3 /g/dsn.py /w/marvin2_esp_carrier.kicad_pcb clean /w/marvin2_esp_carrier.kicad_pcb > clean.log 2>&1; rc=$?; set -e
  grep removed clean.log || true; [ $rc -ne 0 ] && break
done
./run.sh python3 /g/dsn.py /w/marvin2_esp_carrier.kicad_pcb finish /w/marvin2_esp_carrier.kicad_pcb
./run.sh kicad-cli pcb drc --severity-all --schematic-parity -o drc.rpt marvin2_esp_carrier.kicad_pcb >/dev/null || true
grep -E "^\[" drc.rpt | sed 's/:.*//' | sort | uniq -c
