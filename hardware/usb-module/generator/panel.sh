set -eo pipefail
P=marvin2_carrier_usb_panel; rm -rf /t/panel; mkdir -p /t/panel; cp -r /c/MarVin2.pretty /c/MarVin2.3dshapes /c/fp-lib-table /t/panel/
python3 /m/panel.py /c/marvin2_esp_carrier.kicad_pcb /w/marvin2_usb_module.kicad_pcb /t/panel/$P.kicad_pcb /t/panel/$P.kicad_pro 2>&1 | grep -vE "^$|Debug"
cd /t/panel; kicad-cli pcb drc --severity-all -o /h/fab/drc_panel.rpt $P.kicad_pcb >/dev/null || true
cp $P.kicad_pcb $P.kicad_pro /w/
grep -E "^\[|^\*\* Found" /h/fab/drc_panel.rpt | sed 's/]:.*/]/' | sort | uniq -c
