# usage: chunks.sh IMAGE OUT : sha256 per 64 MiB piece, 8 at a time
f=$1; s=$(stat -c %s $f); n=$(( (s+67108863)/67108864 ))
seq 0 $((n-1)) | xargs -P 8 -I{} sh -c 'echo {} $(dd if='$f' bs=1048576 skip=$(({}*64)) count=64 2>/dev/null | sha256sum | cut -d" " -f1)' | sort -n > $2
