#!/usr/bin/env bash
# Wait for the phone to be in recovery, then copy the boot logs to the PC. Reads only.
# usage: collect_boot_logs.sh ADB OUTPUT_PARENT [WAIT_SECONDS]
set -u
export MSYS_NO_PATHCONV=1
A=$1 O=$2/boot-$(date +%Y%m%d-%H%M%S) W=${3:-60}
end=$((SECONDS + W))
until "$A" devices | grep -qE '[[:space:]]recovery[[:space:]]*$'; do
    [ $SECONDS -ge $end ] && { echo "phone is not in recovery"; exit 2; }; sleep 3
done
mkdir -p "$O"; cd "$O" || exit 1
"$A" exec-out 'cd /cache && [ -d p3s ] && tar -cf - p3s 2>/dev/null' > cache.tar
[ -s cache.tar ] && tar -xf cache.tar && rm cache.tar || echo "no logs in /cache/p3s"
# /metadata is not mounted in recovery. Copy the raw partition and read it on the PC with debugfs.
"$A" exec-out 'dd if=/dev/block/by-name/metadata bs=1M 2>/dev/null' > metadata.img
"$A" exec-out 'cat /proc/last_kmsg 2>/dev/null' > last_kmsg.txt
"$A" exec-out 'cd /sys/fs/pstore && tar -cf - . 2>/dev/null' > pstore.tar
"$A" shell 'getprop | grep -iE "reason|bootloader|em.model"' > recovery-props.txt 2>/dev/null
echo "$O"; find . -type f | head -40; cat p3s/*/reason.txt 2>/dev/null
