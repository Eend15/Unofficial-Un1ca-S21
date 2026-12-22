#!/usr/bin/env bash
# Read owner, mode, capabilities and SELinux label of every file back from the EROFS images
# and compare them with the donor's own list. usage: verify_labels.sh WORKSPACE BUILD_DIR
set -uo pipefail
P=$1 B=$2; D=$P/firmware/SM-S721B_EUX; X=$B/check/x
if [ "${3:-}" != --reuse ]; then rm -rf "$X"; mkdir -p "$X"; for i in system product; do "$P/tools/bin/extract.erofs" -i "$B/images/$i.img" --only-cfg -x -f -o "$X/$i" > "$X/$i.log" 2>&1 & done; wait; fi
rc=0
for i in system product; do
    c=$(find "$X/$i" -path '*config*' -type f -name "*file_contexts*" | head -1); f=$(find "$X/$i" -path '*config*' -type f -name "*fs_config*" | head -1)
    [ -s "$c" ] && [ -s "$f" ] || { echo "FAIL  could not read $i labels"; tail -5 "$X/$i.log"; rc=1; continue; }
    norm() { sed -E 's/ capabilities=0x0$//; s/^\/ /ROOT /; s/^ /ROOT /; s/^\///; s/\\//g; s/ 0([0-7]{3})( |$)/ \1\2/' "$1" | sed -E 's/^(system|product)\/ /ROOT /' | LC_ALL=C sort -u; }
    for k in "$c:$D/file_context-$i:labels" "$f:$D/fs_config-$i:owner/mode"; do IFS=: read -r n o t <<< "$k"
        norm "$n" | { [ $i = system ] && sed -E "s#^system(/| )#\1#; s#^/##; s#^ #ROOT #" || cat; } | LC_ALL=C sort -u > "$X/n"; norm "$o" > "$X/o"; echo "$i $t: $(wc -l < "$X/n") in image, $(wc -l < "$X/o") in donor list"
        diff "$X/o" "$X/n" | grep '^[<>]' > "$X/$i.${t%%/*}.diff"; grep -vE '^> system/lib/' "$X/$i.${t%%/*}.diff" | head -40; done
done; exit $rc
