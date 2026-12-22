# UN1CA unica/patches/stock_blobs (MATCH_TARGET_FEATURES) and unica/patches/spen  (ADAPTED)
# S Pen apps come from this phone's own firmware instead of the S22 Ultra prebuilts. UN1CA also replaces libandroid_runtime.so and
# adds libsmpsft for pen sounds; both belong to another Android release and are left out (pen sounds: pending).
stock_ls() { debugfs -R "ls -p $1" "$STOCK/system.img" 2>/dev/null | awk -F/ '$6!="" && $6!="." && $6!=".."{print $6}' | sort; }
stock_file() { [ ! -e "$SYS/$1" ] || { echo "already there: $1"; exit 1; }; from_stock "/system/$1" "$SYS/$1"; chmod 644 "$SYS/$1"; meta "system/$1" 0 0 644 system_file; }
ls "$SYS/etc/permissions" | grep '^com\.sec\.feature' | sort > "$W/feat-donor"; stock_ls /system/etc/permissions | grep '^com\.sec\.feature' > "$W/feat-stock"
[ "$(wc -l < "$W/feat-stock")" -gt 5 ]
for f in $(comm -23 "$W/feat-donor" "$W/feat-stock"); do rm "$SYS/etc/permissions/$f"; unmeta "system/etc/permissions/$f"; echo "  - $f"; done
for f in $(comm -13 "$W/feat-donor" "$W/feat-stock"); do stock_file "etc/permissions/$f"; echo "  + $f"; done
for a in app/AirGlance app/LiveDrawing priv-app/AirCommand priv-app/AirReadingGlass; do
    [ ! -e "$SYS/$a" ]; mkdir "$SYS/$a"; meta "system/$a" 0 0 755 system_file; stock_file "$a/${a#*/}.apk"; echo "  + $a"
done
for x in app.readingglass service.aircommand service.airviewdictionary; do stock_file "etc/permissions/privapp-permissions-com.samsung.android.$x.xml"; done
stock_file etc/default-permissions/default-permissions-com.samsung.android.service.aircommand.xml
