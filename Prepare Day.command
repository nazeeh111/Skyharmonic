#!/bin/sh
set -u
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null 2>&1; then
  printf '%s\n' "Install Python 3.12 to prepare a traffic day."
  exit 1
fi
python3 -m sky.day "$@"
result=$?
if [ -t 0 ]; then
  printf '%s' 'Press Return to close this window. '
  read -r answer
fi
exit "$result"
