#!/bin/bash
# Builds the USB-C module, then one file with ESP carrier and module together, for the shared stencil. Runs in Docker, like the carrier's build.sh.
#   ./build.sh sch      schematic, ERC, netlist
#   ./build.sh board    board from placement.py + tracks.json, then DRC with schematic parity
#   ./build.sh route    adds what tracks.json leaves open (result in the scratch folder as tracks.json, to review and copy)
#   ./build.sh panel    the finished carrier and the module as one board with break-off bridges, then DRC
#   ./build.sh fab      Gerbers of the module and of the panel, parts list, PDF into fab/
#   ./build.sh render   3D pictures into renders/, STEP file of the module into kicad/
#   ./build.sh all      everything except route
#   ./build.sh sh '...' any command in the container
# The schematic writer, the router and the helpers come from ../../esp-carrier/generator (/g), with this folder's design.py and placement.py laid over its own.
# /m = this generator/, /w = kicad/, /h = hardware/usb-module/, /c = the carrier's kicad/, /t = scratch files outside the repository (MARVIN2_USB_TMP)
set -euo pipefail
G="$(cd "$(dirname "$0")" && pwd)"; H="$(dirname "$G")"; C="$(cd "$H/../esp-carrier" && pwd)"; IMG=marvin2-kicad:9.0.9
docker image inspect "$IMG" >/dev/null 2>&1 || docker build --platform linux/amd64 -t "$IMG" "$C/generator"
T="${MARVIN2_USB_TMP:-${TMPDIR:-/tmp}/marvin2-usb-module-$(printf %s "$H" | cksum | cut -d" " -f1)}"; mkdir -p "$T"
run(){ docker run --rm --platform linux/amd64 -v "$C/generator":/g:ro -v "$G/design.py":/g/design.py:ro -v "$G/placement.py":/g/placement.py:ro -v "$G":/m -v "$H/kicad":/w -v "$H":/h -v "$C/kicad":/c:ro -v "$T":/t -e PYTHONDONTWRITEBYTECODE=1 "$IMG" bash -c "$1"; }
case "${1:-}" in
  sch) run 'bash /m/sch.sh';;
  board|route) [ -f "$T/padnets.json" ] && [ -f "$T/refuuid.json" ] || "$0" sch
    run "bash /m/board.sh $([ "$1" = route ] && echo route || true)";;
  panel|fab|render) run "bash /m/$1.sh";;
  all) for s in sch board panel fab render; do "$0" $s; done;;
  sh) run "$2";;
  *) sed -n '2,14p' "$0"; exit 1;;
esac
