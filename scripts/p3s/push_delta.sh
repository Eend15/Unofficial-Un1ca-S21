#!/usr/bin/env bash
# Apply block deltas from make_delta.py in recovery, then start Android and watch the boot.
# usage: push_delta.sh ADB DELTA_DIR LOG_DIR PARTITION...
set -u; export MSYS_NO_PATHCONV=1
A=$1 D=$2 L=$3 H=$(cd "$(dirname "$0")" && pwd); shift 3
"$A" devices | grep -qE '[[:space:]]recovery[[:space:]]*$' || { echo "phone is not in recovery"; exit 2; }
for p in "$@"; do
    "$A" push "$D/$p.delta" "/tmp/$p.delta" | tail -1; "$A" push "$D/$p.apply.sh" "/tmp/$p.apply.sh" > /dev/null
    h=$("$A" shell "sha256sum /tmp/$p.delta" 2>/dev/null | cut -d' ' -f1)
    grep -q "^$h .*$p.delta" "$D/SHA256SUMS" || { echo "$p: copy is damaged, nothing written"; exit 1; }
    r=$("$A" shell "umount /$p 2>/dev/null; sh /tmp/$p.apply.sh /dev/block/mapper/$p /tmp/$p.delta; rm -f /tmp/$p.delta" 2>/dev/null | tr -d '\r'); echo "$p: $r"
    [[ $r == *APPLIED* ]] || { echo "stopped; the phone was not restarted"; exit 1; }
done
"$A" reboot; t0=$SECONDS; echo "restarted $(date +%T)"; sleep 12; last=
while [ $((SECONDS - t0)) -lt 780 ]; do
    s=$("$A" devices | tr -d '\r' | awk 'NR>1&&NF{print $2}'); s=${s:-none}
    [ "$s" != "$last" ] && { echo "+$((SECONDS - t0))s adb=$s"; last=$s; }
    [ "$s" = recovery ] && { sleep 5; bash "$H/collect_boot_logs.sh" "$A" "$L" 30; exit 3; }
    [ "$s" = device ] && [ "$("$A" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && { echo "+$((SECONDS - t0))s BOOT_COMPLETED"; exit 0; }
    sleep 3
done
echo "no result; adb=$last"; exit 4
