# UN1CA unica/patches/legacy: no sbauth when the phone's own firmware does not have it
[ -z "$(debugfs -R "stat /system/bin/sbauth" "$STOCK/system.img" 2>/dev/null)" ]
for f in bin/sbauth etc/init/sbauth.rc; do rm "$SYS/$f"; unmeta "system/$f"; done
