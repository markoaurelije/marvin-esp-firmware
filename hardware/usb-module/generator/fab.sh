# Gerbers and drill files of the module and of the panel (for the stencil), parts list, schematic PDF and picture
set -e
P=marvin2_carrier_usb_panel; M=marvin2_usb_module; F=/h/fab; rm -rf /t/fab; mkdir -p /t/fab
gerbers(){   # board name, folder
  mkdir -p /t/fab/$2/g /t/fab/$2/k1 /t/fab/$2/k2; cp /w/$1.kicad_p* /t/fab/$2/k1/; cp /w/$1.kicad_p* /t/fab/$2/k2/
  kicad-cli pcb export gerbers -o /t/fab/$2/g/ --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts /t/fab/$2/k1/$1.kicad_pcb >/dev/null
  kicad-cli pcb export drill -o /t/fab/$2/g/ --format excellon --excellon-separate-th --generate-map --map-format gerberx2 /t/fab/$2/k2/$1.kicad_pcb >/dev/null
  rm -f $F/${1}_gerbers_JLCPCB.zip; (cd /t/fab/$2/g && zip -q $F/${1}_gerbers_JLCPCB.zip *)
}
wait_all(){ for p in "$@"; do wait "$p"; done; }
gerbers $P p & a=$!
gerbers $M m & b=$!
( kicad-cli sch export pdf -o $F/${M}_schematic.pdf /w/$M.kicad_sch >/dev/null; kicad-cli sch export svg -o /t/fab/svg /w/$M.kicad_sch >/dev/null
  python3 -c "import cairosvg; cairosvg.svg2png(url='/t/fab/svg/$M.svg', write_to='/h/renders/schematic.png', output_width=2400, background_color='white')" ) & c=$!
wait_all $a $b $c
python3 -I - <<'P'
import sys,csv,re; sys.path.insert(0,'/g'); import design as D
rows={}
for p in D.parts:
    if p['ref'][:2]!='TP' and p['ref'][0]!='H': rows.setdefault((p['lcsc'],p['val']),[]).append(p['ref'])
w=csv.writer(open('/h/fab/parts.csv','w',newline=''),lineterminator='\n'); w.writerow(['LCSC Part Number','Per module','For 5 modules','Designator','Description'])
for (l,v),r in sorted(rows.items(),key=lambda x:x[1][0]):
    t={'J12':'six wires, 28 AWG, 3 cm','U11':'PL2303HXD (own stock)','J11':'USB-C socket TYPE-C-31-M-12','U12':'USBLC6-2SC6, static protection','Q31':'UMH3N, two transistors, SOT-363'}.get(r[0],v+' 1206'+(' 25V' if v=='22uF' else ''))
    w.writerow([l,len(r),5*len(r),','.join(r),t])
P
ls -la $F; cat $F/parts.csv
