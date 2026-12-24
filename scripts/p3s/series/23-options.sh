# UN1CA unica/mods/settings (ADAPTED: UN1CA's own page; the spoof part works with 31-spoof), and wake locks for the old vendor
# 1. Wake locks. The Android 11 modem, GPS and sensor services ask for android.system.suspend@1.0; Android 17 only has the AIDL version.
#    A second copy of the phone's own service offers just that one interface (patch_suspend_hidl.py).
N=android.system.suspend-hidl-service; from_stock /system/bin/hw/android.system.suspend-service "$W/suspend"
[ ! -e "$SYS/bin/hw/$N" ]; python3 -I "$HERE/patch_suspend_hidl.py" "$W/suspend" "$SYS/bin/hw/$N"; chmod 755 "$SYS/bin/hw/$N"; meta "system/bin/hw/$N" 0 2000 755 system_suspend_exec
cat > "$SYS/etc/init/$N.rc" <<'RC'
service system_suspend_hidl /system/bin/hw/android.system.suspend-hidl-service
    class early_hal
    user system
    group system wakelock
    capabilities BLOCK_SUSPEND
RC
cat > "$SYS/etc/vintf/manifest/$N.xml" <<'XML'
<manifest version="8.0" type="framework">
    <hal format="hidl" max-level="6">
        <name>android.system.suspend</name>
        <transport>hwbinder</transport>
        <fqname>@1.0::ISystemSuspend/default</fqname>
    </hal>
</manifest>
XML
for f in "init/$N.rc" "vintf/manifest/$N.xml"; do chmod 644 "$SYS/etc/$f"; done
meta "system/etc/init/$N.rc" 0 0 644 system_file; meta "system/etc/vintf/manifest/$N.xml" 0 0 644 system_file
# 2. The choices themselves
edit_code framework/services.jar options_services.py
edit_code priv-app/MultiSoundSetting/MultiSoundSetting.apk multisound.py
[ "$(tail -c1 "$SYS/build.prop" | wc -l)" = 1 ]; printf '%s\n' persist.sys.unica.asks=true persist.sys.unica.vulkan=false >> "$SYS/build.prop"
install -m 644 "$P/rom/unica/mods/settings/system/etc/init/"*.rc "$W/vulkan.rc"; [ ! -e "$SYS/etc/init/unica_settings.rc" ]; cp "$W/vulkan.rc" "$SYS/etc/init/unica_settings.rc"; meta system/etc/init/unica_settings.rc 0 0 644 system_file
# 3. UN1CA's page in Samsung's Settings app, and its place in the search of that app
A=priv-app/SecSettings/SecSettings.apk; mkdir -p "$W/page"
APKTOOL=$P/tools/bin/apktool.jar BUILD_TOOLS=${BUILD_TOOLS:-$HOME/android-sdk/build-tools/36.0.0} python3 -I "$HERE/unica_page.py" "$SYS/$A" "$W/page.apk" "$P/rom/unica/mods/settings/SecSettings.apk" \
    "$HERE/apps/unica_page/strings-nl.xml" "$SYS/framework/framework-res.apk" "$W/page" "${P3S_KEY:-$P/keys/p3s_platform}"
rm "$SYS/$A"; mv "$W/page.apk" "$SYS/$A"; chmod 644 "$SYS/$A"
edit_code $A unica_page_search.py
edit_code priv-app/SecSettingsIntelligence/SecSettingsIntelligence.apk unica_page_intelligence.py
# 4. The vendor names a preview sound of the S21; Android 17 has the newer one
[ ! -e "$SYS/media/audio/ui/Media_preview_Touch_the_light.ogg" ]; cp "$SYS/media/audio/ui/Media_preview_Over_the_horizon.ogg" "$SYS/media/audio/ui/Media_preview_Touch_the_light.ogg"
chmod 644 "$SYS/media/audio/ui/Media_preview_Touch_the_light.ogg"; meta system/media/audio/ui/Media_preview_Touch_the_light.ogg 0 0 644 system_file
