# Gerbers, drill, BOM, CPL, PDFs from the saved board and schematic
set -e
cd /w; P=marvin2_esp_carrier; F=/h/fab
rm -rf /t/gerbers; mkdir -p /t/gerbers
kicad-cli pcb export gerbers -o /t/gerbers/ --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts $P.kicad_pcb >/dev/null
kicad-cli pcb export drill -o /t/gerbers/ --format excellon --excellon-separate-th --generate-map --map-format gerberx2 $P.kicad_pcb >/dev/null
rm -f $F/${P}_gerbers_JLCPCB.zip; (cd /t/gerbers && zip -q $F/${P}_gerbers_JLCPCB.zip *)
python3 /g/fab.py
kicad-cli sch export pdf -o $F/${P}_schematic.pdf $P.kicad_sch >/dev/null
kicad-cli pcb export pdf --layers F.Fab,F.SilkS,Edge.Cuts --mode-single --include-border-title -o $F/assembly_top.pdf $P.kicad_pcb >/dev/null
kicad-cli sch export svg -o /t/svg $P.kicad_sch >/dev/null
python3 -c "import cairosvg; cairosvg.svg2png(url='/t/svg/$P.svg', write_to='/h/renders/schematic.png', output_width=3000, background_color='white')"
