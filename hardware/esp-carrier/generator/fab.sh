set -e
cd /home/user/proj
rm -rf fab/gerbers && mkdir -p fab/gerbers
./run.sh kicad-cli pcb export gerbers -o /w/fab/gerbers/ --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts marvin2_esp_carrier.kicad_pcb >/dev/null
./run.sh kicad-cli pcb export drill -o /w/fab/gerbers/ --format excellon --excellon-separate-th --generate-map --map-format gerberx2 marvin2_esp_carrier.kicad_pcb >/dev/null
rm -f fab/marvin2_esp_carrier_gerbers_JLCPCB.zip; (cd fab/gerbers && zip -q ../marvin2_esp_carrier_gerbers_JLCPCB.zip *)
./run.sh python3 /g/fab.py
./run.sh kicad-cli sch export pdf -o /w/fab/marvin2_esp_carrier_schematic.pdf marvin2_esp_carrier.kicad_sch >/dev/null
./run.sh kicad-cli pcb export pdf --layers F.Fab,F.SilkS,Edge.Cuts --mode-single --include-border-title -o /w/fab/assembly_top.pdf marvin2_esp_carrier.kicad_pcb >/dev/null || true
cp drc.rpt erc.rpt fab/
