#!/usr/bin/env bash
# Build in Docker (arm64 Linux), flash and monitor from macOS.
#
#   ./build.sh            build only
#   ./build.sh flash      build + flash
#   ./build.sh monitor    serial monitor (115200)
#   ./build.sh all        build + flash + monitor
#
# PORT=/dev/cu.usbserial-XXX overrides serial port auto-detection.
set -euo pipefail
cd "$(dirname "$0")"

IMAGE=marvin-pio:latest
VENV="$HOME/.pyenv/versions/marvin2-esp/bin"
FW=.pio/build/esp8266/firmware.bin

build() {
  docker image inspect "$IMAGE" >/dev/null 2>&1 || docker build -t "$IMAGE" .
  # Named volume caches the PlatformIO platform/toolchain between runs.
  docker run --rm -v "$PWD":/proj -v marvin-pio-cache:/root/.platformio "$IMAGE" pio run
}

port() {
  if [[ -n "${PORT:-}" ]]; then echo "$PORT"; return; fi
  local p
  p=$(ls /dev/cu.usbserial-* /dev/cu.wchusbserial* 2>/dev/null | head -1 || true)
  [[ -n "$p" ]] || { echo "No USB serial port found. Is the board plugged in?" >&2; exit 1; }
  echo "$p"
}

flash() {
  local p; p=$(port)
  "$VENV/esptool" --port "$p" --baud 460800 write-flash 0x0 "$FW"
}

monitor() {
  local p; p=$(port)
  "$VENV/python" -m serial.tools.miniterm --raw --rts 0 --dtr 0 --eol LF "$p" 115200
}

case "${1:-build}" in
  build) build ;;
  flash) build; flash ;;
  monitor) monitor ;;
  all) build; flash; monitor ;;
  *) echo "usage: $0 [build|flash|monitor|all]" >&2; exit 2 ;;
esac
