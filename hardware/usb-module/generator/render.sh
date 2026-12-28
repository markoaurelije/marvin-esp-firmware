# 3D pictures of the module and of the panel, STEP file of the module for the case (origin: left front corner of its board)
set -e
R="kicad-cli pcb render --quality high --background opaque"; O=/h/renders; M=marvin2_usb_module; P=marvin2_carrier_usb_panel
rm -rf /t/r; for i in 1 2 3 4 5; do mkdir -p /t/r/$i; cp /w/$M.kicad_p* /w/$P.kicad_p* /t/r/$i/; cp -r /c/MarVin2.3dshapes /t/r/$i/; done
wait_all(){ for p in "$@"; do wait "$p"; done; }
( $R -w 1500 --height 1700 --zoom 0.85 --side top -o $O/module_top.png /t/r/1/$M.kicad_pcb >/t/r/1.log 2>&1 ) & a=$!
( $R -w 1500 --height 1700 --zoom 0.85 --side bottom -o $O/module_bottom.png /t/r/2/$M.kicad_pcb >/t/r/2.log 2>&1 ) & b=$!
( $R -w 1800 --height 1400 --zoom 0.72 --perspective --rotate "-45,0,25" -o $O/module_3d.png /t/r/3/$M.kicad_pcb >/t/r/3.log 2>&1 ) & c=$!
( $R -w 2000 --height 1850 --zoom 0.78 --side top -o $O/panel.png /t/r/4/$P.kicad_pcb >/t/r/4.log 2>&1 ) & d=$!
( kicad-cli pcb export step --subst-models --force --user-origin=115x141.5mm -o /w/$M.step /t/r/5/$M.kicad_pcb >/t/r/5.log 2>&1 ) & e=$!
wait_all $a $b $c $d $e; ls -la $O /w/*.step
