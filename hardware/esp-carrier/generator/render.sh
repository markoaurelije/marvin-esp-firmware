# 3D renders: the board alone, and with the LED tile. Also STEP files for the case, origin 100 x 100 mm:
#   marvin2_esp_carrier.step (own frame, parts side up, as fitted with the new tile), marvin2_led_tile.step, marvin2_stack.step (both boards, in the tile's frame)
set -e
R="kicad-cli pcb render --quality high --background opaque -w 2384"; O=/h/renders; X="--subst-models --force --user-origin=100x100mm"
rm -rf /t/r && mkdir -p /t/r /t/step && cp -r /w /t/r/b && cp -r /w /t/r/b2 && cp -r /tile /t/r/t    # the renderer writes project files next to its input
N=marvin2_esp_carrier; L=/t/r/t/marvin2_led_tile.kicad_pcb
rm -f $O/carrier_*.png $O/stack_*.png; cp -r /w /t/r/n; python3 /g/stack.py strip /w/$N.kicad_pcb /t/r/n/$N.kicad_pcb >/dev/null 2>&1
wait_all(){ for p in "$@"; do wait "$p"; done; }
( $R --height 1400 --zoom 1.25 --side top -o $O/carrier_parts_side.png /t/r/b/$N.kicad_pcb >/t/r/1.log 2>&1 ) & a=$!
( $R --height 1400 --zoom 1.25 --side bottom -o $O/carrier_tile_side.png /t/r/b2/$N.kicad_pcb >/t/r/2.log 2>&1 ) & b=$!
( kicad-cli pcb export step $X -o /t/step/$N.step /t/r/n/$N.kicad_pcb >/t/r/3.log 2>&1 ) & c=$!
( kicad-cli pcb export step $X -o /t/step/marvin2_led_tile.step $L >/t/r/4.log 2>&1 ) & d=$!
wait_all $a $b $c $d
mkdir /t/r/s1; python3 /g/stack.py stack $L /t/step/$N.step /t/r/s1/stack.kicad_pcb >/dev/null 2>&1; cp -r /t/r/s1 /t/r/s2; cp -r /t/r/s1 /t/r/s3
( $R --height 1568 --perspective --rotate "-35,0,15" -o $O/stack_front.png /t/r/s1/stack.kicad_pcb >/t/r/5.log 2>&1 ) & a=$!
( $R --height 1568 --perspective --side bottom --rotate "35,0,-20" -o $O/stack_back.png /t/r/s2/stack.kicad_pcb >/t/r/6.log 2>&1 ) & b=$!
( $R --height 700 --zoom 1.3 --side front -o $O/stack_side.png /t/r/s3/stack.kicad_pcb >/t/r/7.log 2>&1 ) & c=$!
( kicad-cli pcb export step $X -o /t/step/marvin2_stack.step /t/r/s1/stack.kicad_pcb >/t/r/8.log 2>&1 ) & d=$!
wait_all $a $b $c $d
ls -la $O /t/step
