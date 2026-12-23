#!/usr/bin/env bash
# Build in Docker (arm64 Linux), flash and monitor from macOS.
#
#   ./build.sh            build only
#   ./build.sh flash      build + flash over USB
#   ./build.sh ota-setup  once per device, over USB: set a random update password
#   ./build.sh ota        build + flash over Wi-Fi
#   ./build.sh monitor    serial monitor (115200)
#   ./build.sh all        build + flash + monitor
#
# BOARD=esp32 builds for the ESP32 (WROVER-E) instead of the ESP8266.
# PORT=/dev/cu.usbserial-XXX overrides serial port auto-detection.
# BAUD=230400 flashes slower, for boards that fail with serial noise.
# HOST=192.168.x.x overrides marvin2.local for ota.
set -euo pipefail
cd "$(dirname "$0")"

IMAGE=marvin-pio:2  # bump when the Dockerfile changes
VENV="$HOME/.pyenv/versions/marvin2-esp/bin"
BOARD="${BOARD:-esp8266}"
[[ "$BOARD" == esp8266 || "$BOARD" == esp32 ]] || { echo "BOARD must be esp8266 or esp32" >&2; exit 2; }
OUT=.pio/build/$BOARD
FW=$OUT/firmware.bin
HOST="${HOST:-marvin2.local}"
PWFILE=.ota-password  # not in git

build() {
  docker image inspect "$IMAGE" >/dev/null 2>&1 || docker build -t "$IMAGE" .
  # Named volume caches the PlatformIO platform/toolchain between runs.
  docker run --rm -v "$PWD":/proj -v marvin-pio-cache:/root/.platformio "$IMAGE" sh -c '
    pio run -e "$1" || exit
    # Flashing the ESP32 over USB also needs this file from the framework.
    [ "$1" != esp32 ] || cp /root/.platformio/packages/framework-arduinoespressif32/tools/partitions/boot_app0.bin "$2/"
  ' sh "$BOARD" "$OUT"
}

port() {
  if [[ -n "${PORT:-}" ]]; then echo "$PORT"; return; fi
  local p
  p=$(ls /dev/cu.usbserial-* /dev/cu.wchusbserial* /dev/cu.SLAB_USBtoUART* /dev/cu.usbmodem* 2>/dev/null | head -1 || true)
  [[ -n "$p" ]] || { echo "No USB serial port found. Is the board plugged in?" >&2; exit 1; }
  echo "$p"
}

flash() {
  local p; p=$(port)
  local parts=(0x0 "$FW")
  # Separate parts, so that the stored Wi-Fi and settings (at 0x9000) survive.
  [[ "$BOARD" != esp32 ]] || parts=(0x1000 "$OUT/bootloader.bin" 0x8000 "$OUT/partitions.bin"
                                    0xe000 "$OUT/boot_app0.bin" 0x10000 "$FW")
  # --chip makes esptool refuse if the other kind of board is connected.
  "$VENV/esptool" --chip "$BOARD" --port "$p" --baud "${BAUD:-460800}" write-flash "${parts[@]}"
}

monitor() {
  local p; p=$(port)
  "$VENV/python" -m serial.tools.miniterm --raw --rts 0 --dtr 0 --eol LF "$p" 115200
}

# Generate the update password (kept in $PWFILE) and store it on the device.
ota_setup() {
  local p; p=$(port)
  [[ -s "$PWFILE" ]] || (umask 077; "$VENV/python" -c 'import secrets; print(secrets.token_hex(12))' > "$PWFILE")
  "$VENV/python" - "$p" "$PWFILE" <<'PY'
import sys, time, serial
pw = open(sys.argv[2]).read().strip()
s = serial.Serial()
s.port, s.baudrate, s.timeout = sys.argv[1], 115200, 0.2
s.dtr = s.rts = False  # don't hold the ESP in reset
s.open()
end = time.time() + 20
while time.time() < end:  # opening the port may reboot the board: retry until it answers
    s.reset_input_buffer()
    s.write(b"\nota password " + pw.encode() + b"\n")
    time.sleep(1.5)
    if b"password saved" in s.read(4096):
        sys.exit(0)
sys.exit("The device did not confirm. Is another serial monitor open?")
PY
  echo "Update password set on the device. User: ota, password: in $PWFILE"
}

status() { curl -4 -s -m 3 "http://$HOST/api/status"; }
running_fw() { status | sed -n 's/.*"fw":"\([0-9a-f]*\)".*/\1/p'; }

# Never send one chip's firmware to the other: both boards use the same host name.
check_chip() {
  local s chip
  s=$(status) || { echo "$HOST does not answer." >&2; exit 1; }
  chip=$(sed -n 's/.*"chip":"\([a-z0-9]*\)".*/\1/p' <<<"$s")
  chip="${chip:-esp8266}"  # firmware from before the ESP32 port doesn't say
  [[ "$chip" == "$BOARD" ]] || { echo "$HOST is an $chip, but this build is for $BOARD (see BOARD, HOST)." >&2; exit 1; }
}

ota() {
  [[ -s "$PWFILE" ]] || { echo "No $PWFILE: run ./build.sh ota-setup with the board on USB first." >&2; exit 1; }
  check_chip
  local md5; md5=$(md5 -q "$FW")
  echo "Uploading to $HOST ..."
  # The password goes in through stdin so that it doesn't show up in ps.
  printf 'user = "ota:%s"\n' "$(cat "$PWFILE")" |
    curl -4 -sS --config - --digest --fail-with-body -m 180 -H 'Expect:' \
      -F "firmware=@$FW" "http://$HOST/update?md5=$md5"
  echo "Waiting for the new firmware to report in ..."
  for _ in $(seq 30); do
    sleep 2
    if [[ "$(running_fw)" == "$md5" ]]; then echo "Done: $HOST runs $md5"; return; fi
  done
  echo "The device did not come back with the new firmware within 60 s." >&2
  exit 1
}

case "${1:-build}" in
  build) build ;;
  flash) build; flash ;;
  ota-setup) ota_setup ;;
  ota) build; ota ;;
  monitor) monitor ;;
  all) build; flash; monitor ;;
  *) echo "usage: $0 [build|flash|ota-setup|ota|monitor|all]" >&2; exit 2 ;;
esac
