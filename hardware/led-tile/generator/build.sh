#!/bin/bash
# Runs the generator in Docker (KiCad 9.0.9, the image of the carrier: ../esp-carrier/generator/Dockerfile). Nothing is installed on the host.
#   ./build.sh sch      schematic, ERC, netlist
#   ./build.sh board    board from placement.py + matrix.py, then DRC with schematic parity
#   ./build.sh fab      Gerbers, BOM, CPL, PDFs into fab/
#   ./build.sh render   3D renders into renders/
#   ./build.sh check DIR   compare with the old tile (DIR holds MarVin2_LED.brd) and with the interface to the carrier rev 2.0
#   ./build.sh step DIR    STEP file with all parts into DIR, origin at x = y = 100 mm
#   ./build.sh all      sch board fab render
#   ./build.sh sh '...' any command in the container
# /g = generator/, /w = kicad/, /h = hardware/led-tile/, /t = scratch files, outside the repository (set MARVIN2_TMP to move them; the
# default is one folder per checkout under $TMPDIR)
set -euo pipefail
G="$(cd "$(dirname "$0")" && pwd)"; H="$(dirname "$G")"; IMG=marvin2-kicad:9.0.9
docker image inspect "$IMG" >/dev/null 2>&1 || docker build --platform linux/amd64 -t "$IMG" "$H/../esp-carrier/generator"
T="${MARVIN2_TMP:-${TMPDIR:-/tmp}/marvin2-led-tile-$(printf %s "$H" | cksum | cut -d" " -f1)}"; mkdir -p "$T"
run(){ docker run --rm --platform linux/amd64 -v "$G":/g -v "$H/kicad":/w -v "$H":/h -v "$T":/t "$IMG" bash -c "$1"; }
case "${1:-}" in
  sch) run 'bash /g/sch.sh';;
  board) [ -f "$T/padnets.json" ] && [ -f "$T/refuuid.json" ] || "$0" sch    # both come from the schematic step
    run 'bash /g/board.sh';;
  fab) run 'bash /g/fab.sh';;
  render) run 'bash /g/render.sh';;
  check) docker run --rm --platform linux/amd64 -v "$G":/g:ro -v "$H/kicad":/w:ro -v "$H/fab":/f:ro -v "$(cd "$2" && pwd)":/old:ro -v "$T":/t "$IMG" bash /g/check.sh;;
  step) run 'rm -rf /t/s && mkdir -p /t/s && cp -r /w /t/s/w && cd /t/s/w && kicad-cli pcb export step --subst-models --force --user-origin=100x100mm -o /t/s/tile.step marvin2_led_tile.kicad_pcb >/t/step.log 2>&1'
    V=$(sed -n "s/^REV='\(.*\)'/\1/p" "$G/design.py"); cp "$T/s/tile.step" "$2/marvin2_led_tile_rev$V.step"; ls -l "$2/marvin2_led_tile_rev$V.step";;
  all) for s in sch board fab render; do "$0" $s; done;;
  sh) run "$2";;
  *) sed -n '2,13p' "$0"; exit 1;;
esac
