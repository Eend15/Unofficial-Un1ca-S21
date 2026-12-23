# UN1CA unica/patches/stock_blobs, audio effects part  (DIRECT)
# The donor's effect libraries are tuned for its own speakers; /vendor/etc/SoundBoosterParam.txt here is written for version 1050.
AU="lib_SoundAlive_play_plus_ver800 lib_SoundBooster_ver2000"; mkdir -p "$W/moved-out"
for l in libaudiosaplus_sec_legacy libsamsungSoundbooster_plus_legacy; do [ -f "$SYS/lib64/$l.so" ] || { echo "not in donor: $l"; exit 1; }
    rm "$SYS/lib64/$l.so"; from_stock "/system/lib64/$l.so" "$SYS/lib64/$l.so"; chmod 644 "$SYS/lib64/$l.so"; done
for l in lib_SoundAlive_play_plus_ver500 lib_SoundBooster_ver1050; do [ ! -e "$SYS/lib64/$l.so" ]; from_stock "/system/lib64/$l.so" "$SYS/lib64/$l.so"; chmod 644 "$SYS/lib64/$l.so"; meta "system/lib64/$l.so" 0 0 644 system_lib_file; done
for l in $AU; do
    if grep -lF "$l.so" "$SYS"/lib64/*.so "$SYS"/lib64/soundfx/*.so "$SYS/bin/audioserver" 2>/dev/null | grep -v "/$l.so$"; then echo "$l is still used"; exit 1; fi
    mv -n "$SYS/lib64/$l.so" "$W/moved-out/"; echo "system/lib64/$l.so"; done > "$W/audio-old"
drop_paths < "$W/audio-old"
