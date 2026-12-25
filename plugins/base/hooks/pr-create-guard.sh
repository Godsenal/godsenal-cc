#!/bin/sh
# Whatever goes wrong here lets the command through: exit 2 would block it, and python exits 2 when it can't open its file.
input=$(cat) || exit 0
case $input in
  *gh*pr*create* | *gh*pr*new*) ;;
  *) exit 0 ;;
esac
out=$(printf '%s' "$input" | python3 -I "$(dirname "$0")/pr-create-guard.py" 2>/dev/null) || exit 0
printf '%s' "$out"
exit 0
