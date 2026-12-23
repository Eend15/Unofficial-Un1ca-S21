# UN1CA unica/patches/nfc  (ADAPTED; idea of the antenna part: MonsterROM unica/patches/nfc)
# 1. The donor's NFC settings are for an S.LSI chip; this phone has NXP SN100U. Use its own file, and no second file, as in stock.
rm "$SYS/etc/libnfc-nci.conf" "$SYS/etc/libnfc-nci_temp.conf"; from_stock /system/etc/libnfc-nci.conf "$SYS/etc/libnfc-nci.conf"; chmod 644 "$SYS/etc/libnfc-nci.conf"
echo system/etc/libnfc-nci_temp.conf | drop_paths
# 2. Antenna position and its picture; position 1 is "center" in the stock Settings app
grep -qx ro.vendor.nfc.info.antpos=1 "$TGT/vendor/build.prop" "$TGT/vendor/default.prop"
N=priv-app/SecSettings/SecSettings.apk; mkdir -p "$W/nfc"; from_stock "/system/$N" "$W/nfc/stock.apk"; ops=()
for q in raw raw-night-v8; do unzip -p "$W/nfc/stock.apk" "res/$q/sec_nfc_ant_center.json" > "$W/nfc/$q.json"; python3 -I -c 'import json,sys; json.load(open(sys.argv[1]))["layers"]' "$W/nfc/$q.json"
    ops+=("replace=res/$q/sec_nfc_antenna_animation.json:$W/nfc/$q.json"); done
python3 -I "$HERE/edit_apk_assets.py" "$SYS/$N" "$W/nfc/new.apk" "${ops[@]}"; rm "$SYS/$N"; mv "$W/nfc/new.apk" "$SYS/$N"; chmod 644 "$SYS/$N"
edit_code $N nfc_settings.py
