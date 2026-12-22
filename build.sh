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
# PORT=/dev/cu.usbserial-XXX overrides serial port auto-detection.
# HOST=192.168.x.x overrides marvin2.local for ota.
set -euo pipefail
cd "$(dirname "$0")"

IMAGE=marvin-pio:latest
VENV="$HOME/.pyenv/versions/marvin2-esp/bin"
FW=.pio/build/esp8266/firmware.bin
HOST="${HOST:-marvin2.local}"
PWFILE=.ota-password  # not in git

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

running_fw() { curl -4 -s -m 3 "http://$HOST/api/status" | sed -n 's/.*"fw":"\([0-9a-f]*\)".*/\1/p'; }

ota() {
  [[ -s "$PWFILE" ]] || { echo "No $PWFILE: run ./build.sh ota-setup with the board on USB first." >&2; exit 1; }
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
