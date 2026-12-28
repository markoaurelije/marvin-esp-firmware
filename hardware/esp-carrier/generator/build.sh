#!/bin/bash
# Runs the generator in Docker (KiCad 9.0.9, see Dockerfile). Nothing is installed on the host.
#   ./build.sh sch      schematic, ERC, netlist
#   ./build.sh board    board from placement.py + tracks.json, then DRC with schematic parity
#   ./build.sh route    route.py adds what tracks.json leaves open (result in the scratch folder as tracks.json, to review and copy)
#   ./build.sh fab      Gerbers, BOM, CPL, PDFs into fab/
#   ./build.sh render   3D renders into renders/, STEP files of both boards into the scratch folder (step/)
#   ./build.sh all      sch board fab render
#   ./build.sh sh '...' any command in the container
# /g = generator/, /w = kicad/, /h = hardware/esp-carrier/, /tile = the LED tile's kicad/ (MARVIN2_TILE), /t = scratch files, outside the repository (set
# MARVIN2_TMP to move them; the default is one folder per checkout under $TMPDIR)
set -euo pipefail
G="$(cd "$(dirname "$0")" && pwd)"; H="$(dirname "$G")"; IMG=marvin2-kicad:9.0.9
docker image inspect "$IMG" >/dev/null 2>&1 || docker build --platform linux/amd64 -t "$IMG" "$G"
T="${MARVIN2_TMP:-${TMPDIR:-/tmp}/marvin2-esp-carrier-$(printf %s "$H" | cksum | cut -d" " -f1)}"; mkdir -p "$T"
TILE="${MARVIN2_TILE:-$H/../led-tile/kicad}"
run(){ docker run --rm --platform linux/amd64 -v "$G":/g -v "$H/kicad":/w -v "$H":/h -v "$TILE":/tile:ro -v "$T":/t "$IMG" bash -c "$1"; }
case "${1:-}" in
  sch) run 'bash /g/sch.sh';;
  board|route) [ -f "$T/padnets.json" ] && [ -f "$T/refuuid.json" ] || "$0" sch    # both come from the schematic step
    run "bash /g/board.sh $([ "$1" = route ] && echo route || true)";;
  fab) run 'bash /g/fab.sh';;
  render) run 'bash /g/render.sh';;
  all) for s in sch board fab render; do "$0" $s; done;;
  sh) run "$2";;
  *) sed -n '2,12p' "$0"; exit 1;;
esac
