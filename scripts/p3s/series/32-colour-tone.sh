# UN1CA unica/mods/paradigm/ead: adaptive colour tone, the screen follows the colour of the light around it  (ADAPTED)
# The app is Samsung's own (S25 Ultra); its tables are already in the One UI 9 framework, under other numbers.
A=EnvironmentAdaptiveDisplay; F=$P/rom/prebuilts/samsung/pa2qxxx/system; X=etc/permissions/privapp-permissions-com.samsung.android.sead.xml
[ ! -e "$SYS/priv-app/$A" ]; mkdir "$SYS/priv-app/$A"; cp "$F/priv-app/$A/$A.apk" "$SYS/priv-app/$A/$A.apk"; cp "$F/$X" "$SYS/$X"; chmod 644 "$SYS/priv-app/$A/$A.apk" "$SYS/$X"
meta "system/priv-app/$A" 0 0 755 system_file; meta "system/priv-app/$A/$A.apk" 0 0 644 system_file; meta "system/$X" 0 0 644 system_file
"${BUILD_TOOLS:-$HOME/android-sdk/build-tools/36.0.0}/aapt2" dump resources "$SYS/framework/framework-res.apk" > "$W/fwres.txt" 2>/dev/null
for r in 0x0107004b:config_Blf_Custom_CCT 0x0107004f:config_Camera_App_Launcher 0x0107007d:config_Gallery_App_Launcher; do grep -q "resource ${r%%:*} array/${r#*:}\b" "$W/fwres.txt"; done
[ "$(grep -cE 'resource 0x010700(6[4-9a-f]|7[0-3]) array/config_Ead' "$W/fwres.txt")" = 16 ]
edit_code "priv-app/$A/$A.apk" colour_tone_app.py
edit_code framework/services.jar colour_tone_services.py
edit_code priv-app/SecSettings/SecSettings.apk colour_tone_settings.py
