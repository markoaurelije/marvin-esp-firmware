#!/bin/sh
# Sends the built firmware to the box over Wi-Fi: tools/ota.sh [name of the box, or its address]
# The password appears on the screen of the box. To build first: pio run
file="$(dirname "$0")/../.pio/build/${ENV:-tft35}/firmware.bin"
host=${1:-partsbox.local}
[ -f "$file" ] || { echo "Build first: pio run"; exit 1; }
for try in 1 2 3; do
  curl -4 -s -m 15 -o /dev/null "http://$host/update" || { echo "No answer from $host"; exit 1; }   # makes the box show the password
  echo "Type the 8 digits that are on the screen of the box now. You don't see them while you type."
  answer=$(curl -4 -sS --digest -u ota -H "X-Parts-Box: 1" -F "firmware=@$file" -w '\n%{http_code}' "http://$host/update") || exit 1
  case "$answer" in
    *200) echo "Stored. The box starts again."; exit 0 ;;
    *401) echo "Wrong password." ;;
    *) echo "$answer"; exit 1 ;;
  esac
done
exit 1
