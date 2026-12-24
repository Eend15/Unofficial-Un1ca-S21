# Sourced by the build script. Series files register code edits, apply_code_edits builds each file once with all of them.
declare -A EDITS=() RUNES=()
edit_code() { EDITS[$1]=${EDITS[$1]:+${EDITS[$1]},}$HERE/smali/$2; }   # edit_code framework/x.jar script.py
enable_rune() { RUNES[$1]="${RUNES[$1]:-} $2"; }                       # enable_rune framework/framework.jar FLAG
drop_paths() { # list of paths (relative to /) on stdin: forget their owner, mode and label
    python3 -I - "$W/fs_config-system" "$W/file_context-system" 3<&0 <<'PY'
import os, re, sys
gone = {l.rstrip('\n') for l in os.fdopen(3)}
for f, key in ((sys.argv[1], lambda l: l.split()[0]), (sys.argv[2], lambda l: re.sub(r'\\(.)', r'\1', l.split()[0])[1:])):
    keep = [l for l in open(f) if not l.strip() or key(l) not in gone]; open(f + '.t', 'w').writelines(keep); os.replace(f + '.t', f)
PY
}
apply_code_edits() {
    [ ${#EDITS[@]} -gt 0 ] || return 0
    export APKTOOL=$P/tools/bin/apktool.jar BUILD_TOOLS=${BUILD_TOOLS:-$HOME/android-sdk/build-tools/36.0.0} P3S_KEY=${P3S_KEY:-$P/keys/p3s_platform} P3S_TMP=$W/code
    local C=$P/work/edit-cache f sum key; mkdir -p "$C" "$P3S_TMP"
    # The platform key is made on this PC and never shipped or committed (UN1CA's default is the public AOSP test key).
    if [ ! -f "$P3S_KEY.pk8" ]; then
        mkdir -p "$(dirname "$P3S_KEY")"; chmod 700 "$(dirname "$P3S_KEY")"
        openssl req -x509 -newkey rsa:4096 -nodes -sha256 -days 10000 -subj "/CN=UN1CA p3s local build" -keyout "$W/k.pem" -out "$P3S_KEY.x509.pem" 2>/dev/null
        openssl pkcs8 -topk8 -nocrypt -outform DER -in "$W/k.pem" -out "$P3S_KEY.pk8"; rm "$W/k.pem"; chmod 600 "$P3S_KEY.pk8"
    fi
    one() { # file: build into the cache unless the same input and edits were built before
        local f=$1 in=$SYS/$1 key=(); [[ $f == *.apk ]] && key=(--key "$P3S_KEY")
        if [ -n "${RUNES[$f]:-}" ]; then python3 -I "$HERE/patch_corerune.py" "$in" "$P3S_TMP/rune.jar" ${RUNES[$f]}; in=$P3S_TMP/rune.jar; fi
        python3 -I "$HERE/smali_jar.py" "$in" "$2.part" "${EDITS[$f]}" "${key[@]}" && mv "$2.part" "$2"
    }
    declare -A SUM=(); local n=0
    for f in "${!EDITS[@]}"; do
        SUM[$f]=$(cat "$SYS/$f" ${EDITS[$f]//,/ } "$HERE"/patches/*/*.patch "$HERE/smali_jar.py" "$HERE/patch_corerune.py" "$P3S_KEY.x509.pem" <(echo "${RUNES[$f]:-}") | sha256sum | cut -c1-32)
        [ -f "$C/${SUM[$f]}" ] && { echo "  = $f (unchanged edits)"; continue; }
        one "$f" "$C/${SUM[$f]}" > "$W/code-$(basename "$f").log" 2>&1 & n=$((n+1)); [ $((n%2)) = 0 ] && wait
    done; wait
    for f in "${!EDITS[@]}"; do [ -f "$C/${SUM[$f]}" ] || { echo "edit failed: $f"; cat "$W/code-$(basename "$f").log"; exit 1; }; done
    for f in "${!EDITS[@]}"; do
        if [ "$f" = framework/framework.jar ] || [ "$f" = framework/knoxsdk.jar ]; then
            # boot-image.bprof has no checksums and stays as it is
            python3 -I "$HERE/remap_profile.py" "$SYS/etc/boot-image.prof" "$W/t" "$SYS/$f" "$C/${SUM[$f]}" || { echo "boot-image.prof cannot be kept"; exit 1; }
            rm "$SYS/etc/boot-image.prof"; mv "$W/t" "$SYS/etc/boot-image.prof"; chmod 644 "$SYS/etc/boot-image.prof"
        elif [ -f "$SYS/$f.prof" ]; then
            if python3 -I "$HERE/remap_profile.py" "$SYS/$f.prof" "$W/t" "$SYS/$f" "$C/${SUM[$f]}"; then rm "$SYS/$f.prof"; mv "$W/t" "$SYS/$f.prof"; chmod 644 "$SYS/$f.prof"
            # without its profile all of services.jar is compiled: 97 MB of code instead of 4 (builds 26 to 28)
            elif [ "$f" = framework/services.jar ]; then echo "services.jar.prof cannot be kept"; exit 1
            else rm "$SYS/$f.prof"; echo "system/$f.prof" | drop_paths; fi
        fi
        rm "$SYS/$f"; cp "$C/${SUM[$f]}" "$SYS/$f"; chmod 644 "$SYS/$f"; echo "  * $f"
    done
    if [ -n "${EDITS[framework/framework.jar]:-}" ]; then
        # UN1CA "_debloat", dexpreopt part: all precompiled code was made for the old framework.jar; Android compiles it again on first boot.
        (cd "$W/system" && { find system -type d -name oat; find system/framework -maxdepth 1 -type d -name "arm*"; find system/framework -maxdepth 1 -name '*.vdex'; } | while read -r d; do find "$d"; done | sort -u) > "$W/dexpreopt"
        drop_paths < "$W/dexpreopt"; (cd "$W/system" && tac "$W/dexpreopt" | while read -r d; do if [ -d "$d" ] && [ ! -L "$d" ]; then rmdir "$d"; else rm "$d"; fi; done); echo "  - $(wc -l < "$W/dexpreopt") precompiled files and folders"
    fi
}
