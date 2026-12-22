#!/usr/bin/env bash
# Bring a logical partition to an image in recovery: compare 64 MiB pieces, send only those that differ, verify the whole.
# usage: push_image.sh ADB IMAGE CHUNK_SUMS PARTITION TMPDIR    (CHUNK_SUMS from chunk_sums.sh IMAGE FILE)
# All sizes are calculated here: recovery's shell has 32-bit arithmetic. "adb exec-in" is not used: it lost the end of the stream.
set -u; export MSYS_NO_PATHCONV=1
A=$1 I=$2 C=$3 T=/dev/block/mapper/$4 X=$5; n=$(basename "$I")
want=$(awk -v n="$n" '$2==n||$2=="*"n{print $1}' "$(dirname "$I")/../SHA256SUMS"); size=$(stat -c %s "$I"); [ -n "$want" ] || { echo "no checksum"; exit 1; }
[ $((size % 4096)) = 0 ] && [ "$(wc -l < "$C")" = $(((size + 67108863) / 67108864)) ] || { echo "sizes do not match"; exit 1; }
"$A" devices | grep -qE '[[:space:]]recovery[[:space:]]*$' || { echo "phone is not in recovery"; exit 2; }
have=$("$A" shell "umount /$4 2>/dev/null; blockdev --setrw $T; blockdev --getsize64 $T" 2>/dev/null | tr -d '\r' | tail -1)
[ "${have:-0}" -ge "$size" ] || { echo "partition too small: ${have:-?} < $size"; exit 1; }
B=$((size / 4096)); len() { local c=$((B - $1 * 16384)); [ $c -gt 16384 ] && c=16384; echo $c; }
"$A" shell "i=0; while [ \$i -lt $((B / 16384)) ]; do echo \"\$i \$(dd if=$T bs=4096 skip=\$((i*16384)) count=16384 2>/dev/null | sha256sum | cut -d' ' -f1)\"; i=\$((i+1)); done
[ $((B % 16384)) = 0 ] || echo \"$((B / 16384)) \$(dd if=$T bs=4096 skip=$((B / 16384 * 16384)) count=$((B % 16384)) 2>/dev/null | sha256sum | cut -d' ' -f1)\"" 2>/dev/null | tr -d '\r' > "$X/phone_sums"
[ "$(wc -l < "$X/phone_sums")" = "$(wc -l < "$C")" ] || { echo "could not read the partition"; exit 1; }
todo=$(diff <(tr -d '\r' < "$C") "$X/phone_sums" | awk '/^</{print $2}'); echo "$4: $(wc -w <<< "$todo") of $(wc -l < "$C") pieces to send"
for i in $todo; do
    w=$(awk -v i="$i" '$1==i{print $2}' "$C" | tr -d '\r'); r=
    for try in 1 2 3 4; do      # nothing is written unless the piece is intact both here and on the phone
        dd if="$I" of="$X/piece" bs=1048576 skip=$((i * 64)) count=64 2>/dev/null
        [ "$(sha256sum < "$X/piece" | cut -d' ' -f1)" = "$w" ] || { echo "piece $i: bad read on the PC (try $try)"; continue; }
        "$A" push "$X/piece" /tmp/piece > /dev/null 2>&1 || { echo "piece $i: copy failed (try $try)"; sleep 3; continue; }
        r=$("$A" shell "[ \"\$(sha256sum < /tmp/piece | cut -d' ' -f1)\" = $w ] && dd if=/tmp/piece of=$T bs=4096 seek=$((i * 16384)) conv=notrunc 2>/dev/null && echo ok; rm -f /tmp/piece" 2>/dev/null | tr -d '\r')
        [ "$r" = ok ] && break; echo "piece $i: damaged on the way (try $try)"
    done
    [ "$r" = ok ] || { echo "$4: INCOMPLETE at piece $i, do not start Android"; exit 1; }
done
rm -f "$X/piece"
got=$("$A" shell "sync; echo 3 > /proc/sys/vm/drop_caches; dd if=$T bs=4096 count=$B 2>/dev/null | sha256sum" 2>/dev/null | cut -d' ' -f1)
[ "$got" = "$want" ] && echo "$4: WRITTEN_OK" || { echo "$4: VERIFY FAILED ($got)"; exit 1; }
