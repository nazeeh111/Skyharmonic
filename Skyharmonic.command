#!/bin/sh
set -eu
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  printf '%s\n' "Skyharmonic Live needs Python 3.12. Open Skyharmonic.html to use the standalone viewer."
  exit 1
fi
printf '%s\n' "Keep this window open while using Live. Press Control-C here to stop."
exec python3 -m sky --port 0 --open --live
