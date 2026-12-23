# UN1CA unica/mods, the ones that change functions  (ADAPTED to Android 17)
# blocklist, multiuser, pinconfirm, outdoor, monotype, csc, daagent, tweaks, bootsound, callsounds, settings (small parts)
edit_code framework/framework.jar mods_framework.py
edit_code framework/services.jar mods_services.py
edit_code priv-app/SecSettings/SecSettings.apk mods_settings.py
edit_code app/DAAgent/DAAgent.apk mods_daagent.py
M=$P/rom/unica/mods
# tweaks: the text of quick panel buttons and carrier names no longer scrolls all the time
S=system_ext/priv-app/SystemUI/SystemUI.apk; mkdir "$W/ui"; ops=()
for l in keyguard_status_bar sec_qs_large_tile_label sec_qs_tile_label sec_status_bar_notification_shelf shade_carrier; do
    unzip -p "$SYS/$S" "res/layout/$l.xml" > "$W/ui/$l"; python3 -I "$HERE/axml_no_marquee.py" "$W/ui/$l"; ops+=("replace=res/layout/$l.xml:$W/ui/$l"); done
python3 -I "$HERE/edit_apk_assets.py" "$SYS/$S" "$W/ui/new.apk" "${ops[@]}"; mv -f "$W/ui/new.apk" "$SYS/$S"; chmod 644 "$SYS/$S"
edit_code $S mods_systemui.py
# blocklist: advertising installers that carriers use. Add names to the file to block more.
cp "$M/blocklist/system/etc/unica_blocklist.xml" "$SYS/etc/unica_blocklist.xml"; chmod 644 "$SYS/etc/unica_blocklist.xml"; meta system/etc/unica_blocklist.xml 0 0 644 system_file
# callsounds: the 2018 sounds when a call starts and ends
A=priv-app/Telecom/Telecom.apk; python3 -I "$HERE/edit_apk_assets.py" "$SYS/$A" "$W/telecom.apk" "replace=res/raw/call_connect.ogg:$M/callsounds/Telecom.apk/res/raw/call_connect.ogg" \
    "replace=res/raw/call_disconnect.ogg:$M/callsounds/Telecom.apk/res/raw/call_disconnect.ogg"; mv -f "$W/telecom.apk" "$SYS/$A"; chmod 644 "$SYS/$A"
# bootsound: persist.sys.unica.bootsound=false turns it off
[ ! -e "$SYS/media/audio/ui/PowerOn.ogg" ]; cp "$M/bootsound/system/etc/init/powersnd.rc" "$W/t"; mv -f "$W/t" "$SYS/etc/init/powersnd.rc"
cp "$M/bootsound/system/media/audio/ui/PowerOn.ogg" "$SYS/media/audio/ui/PowerOn.ogg"; chmod 644 "$SYS/etc/init/powersnd.rc" "$SYS/media/audio/ui/PowerOn.ogg"; meta system/media/audio/ui/PowerOn.ogg 0 0 644 system_file
echo persist.sys.unica.bootsound=true >> "$SYS/build.prop"
# settings: battery information page (cycles, health, dates)
F=$SYS/etc/floating_feature.xml; ! grep -q EU_BATTERY_REGULATORY "$F"; [ "$(grep -c '</SecFloatingFeatureSet>' "$F")" = 1 ]
sed 's#</SecFloatingFeatureSet>#<SEC_FLOATING_FEATURE_SETTINGS_ENABLE_EU_BATTERY_REGULATORY>TRUE</SEC_FLOATING_FEATURE_SETTINGS_ENABLE_EU_BATTERY_REGULATORY>\n&#' "$F" > "$W/t"; mv -f "$W/t" "$F"; chmod 644 "$F"
