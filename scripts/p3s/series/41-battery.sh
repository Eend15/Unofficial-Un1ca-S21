# "Battery health" where newer S models have it: Settings > Battery. Needs the health value from the battery service (series 20 switches the page on).
C=priv-app/SmartManager_v5/SmartManager_v5.apk; mkdir -p "$W/battery"
APKTOOL=$P/tools/bin/apktool.jar python3 -I "$HERE/battery_page_res.py" "$SYS/$C" "$W/battery/care.apk" "$SYS/priv-app/SecSettings/SecSettings.apk" "$SYS/framework/framework-res.apk" "$W/battery"
rm "$SYS/$C"; mv "$W/battery/care.apk" "$SYS/$C"; chmod 644 "$SYS/$C"
edit_code $C battery_page.py
