#!/bin/bash
# Put changed files on a phone with a p3s test build, without building or flashing. Needs root ADB.
# usage: live_push.sh push FILE /system/path [CONTEXT]   (active after a restart)
#        live_push.sh now FILE /system/path              (active at once; Android itself needs a restart)
#        live_push.sh list|on|off|clear | rm /system/path
# The phone goes back to the files of the ROM by itself when a start with live files does not finish.
set -euo pipefail
ADB=${ADB:-adb}; L=${P3S_LIVE:-/system/bin/p3s-live.sh}
ph() { "$ADB" shell "sh $L $*" < /dev/null | tr -d '\r'; }
[ "$("$ADB" shell id -u < /dev/null | tr -d '\r')" = 0 ] || { echo "run 'adb root' first" >&2; exit 1; }
case ${1:-} in
push|now)
    F=$2 T=$3; [ -f "$F" ]; case $T in *[!A-Za-z0-9._/@+-]*) echo "unsafe path: $T" >&2; exit 1;; esac
    # a Windows adb started from WSL needs a Windows path
    P=$F; case $ADB in *.exe) command -v wslpath > /dev/null && P=$(wslpath -w "$F");; esac
    I=/data/local/tmp/p3s-live.in; MSYS_NO_PATHCONV=1 "$ADB" push "$P" $I < /dev/null > /dev/null
    r=$(ph add $I "$T" "${4:-}" || true); "$ADB" shell rm -f $I < /dev/null
    [ "$r" = "$(sha256sum < "$F" | cut -c1-64)" ] || { echo "FAILED: $T: $r" >&2; exit 1; }
    echo "stored: $T"; [ "$1" = push ] || ph now "$T" ;;
list|on|off|clear) ph "$1" ;;
rm) ph rm "$2" ;;
*) sed -n '2,6p' "$0"; exit 2 ;;
esac
