# UN1CA unica/mods/settings, repairs for Android 17  (ADAPTED)
edit_code framework/services.jar fixes_services.py
edit_code priv-app/SecSettings/SecSettings.apk fixes_settings.py
# Security and privacy page: Settings reports the state of face and fingerprint, but Samsung's list of sources does not know that name and the
# report is refused. A second small overlay adds the line that Android's own list has; Samsung's signed overlay stays as it is.
O=$W/safety; mkdir -p "$O/res/raw-v37" "$O/res/xml"; SRC=$PRODUCT/overlay/SafetyCenterOverlay.apk
X=$("$BT/aapt2" dump resources "$SRC" | awk '/raw\/safety_center_config_overlay/{f=1} f&&/\(v37\)/{print $3;exit}'); [ -n "$X" ]; unzip -p "$SRC" "$X" > "$O/in.xml"
python3 -I - "$O/in.xml" "$O/res/raw-v37/unica_safety_center_config.xml" <<'PY'
import sys, xml.dom.minidom as m
t = open(sys.argv[1], encoding='utf-8').read(); a = '<dynamic-safety-source'; assert 'AndroidBiometrics' not in t and t.count('id="AndroidLockScreen"') == 1
i = t.index('id="AndroidLockScreen"'); s = t.rindex(a, 0, i); e = t.index('/>', i) + 2; assert t.count('<', s, e) == 1
g = '@com.google.android.safetycenter.resources:string/google_biometrics_'
x = ''.join('\n                %s="%s%s"' % (k, g, v) for k, v in (('title', 'title'), ('titleForWork', 'title_for_work'), ('titleForPrivateProfile', 'title_for_private_profile'),
    ('summary', 'summary'), ('searchTerms', 'search_terms'), ('initialDisplayState', 'initial_display_state')))
t = t[:e] + '\n            <dynamic-safety-source\n                id="AndroidBiometrics"\n                packageName="com.android.settings"\n                profile="all_profiles"' + x + '\n                refreshOnPageOpenAllowed="true"\n                maxSeverityLevel="200"/>' + t[e:]
m.parseString(t.encode()); open(sys.argv[2], 'w', encoding='utf-8').write(t)
PY
echo '<overlay><item target="raw/safety_center_config" value="@raw/unica_safety_center_config"/></overlay>' > "$O/res/xml/overlays.xml"
cat > "$O/AndroidManifest.xml" <<'XML'
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="io.mesalabs.unica.safetycenter" android:versionCode="3702001" android:versionName="1.0">
    <uses-sdk android:minSdkVersion="36" android:targetSdkVersion="37"/>
    <overlay android:isStatic="true" android:priority="1" android:resourcesMap="@xml/overlays" android:targetName="SafetyCenterConfig" android:targetPackage="com.google.android.safetycenter.resources"/>
    <application android:hasCode="false" android:extractNativeLibs="false" android:label="UN1CA Safety Center"/>
</manifest>
XML
"$BT/aapt2" compile --dir "$O/res" -o "$O/c.zip"; "$BT/aapt2" link --auto-add-overlay -I "$SYS/framework/framework-res.apk" --manifest "$O/AndroidManifest.xml" -o "$O/u.apk" "$O/c.zip"
# Samsung's overlay has a v37 file, which wins from a file without version: ours must carry v37 too (minSdk 37 would drop the mark)
"$BT/aapt2" dump resources "$O/u.apk" | grep -A1 "raw/unica_safety_center_config" | grep -q "(v37)"
"$BT/zipalign" -f 4 "$O/u.apk" "$O/z.apk"; N=product/overlay/UnicaSafetyCenterOverlay.apk; [ ! -e "$PRODUCT/${N#product/}" ]
"$BT/apksigner" sign --key "$KEY.pk8" --cert "$KEY.x509.pem" --v4-signing-enabled false --out "$PRODUCT/${N#product/}" "$O/z.apk"; chmod 644 "$PRODUCT/${N#product/}"
echo "$N 0 0 644 capabilities=0x0" >> "$W/fs_config-product"; echo "/${N%.apk}\\.apk u:object_r:system_file:s0" >> "$W/file_context-product"
# Samsung's package scanner skips system packages that are not on this list
L=$SYS/etc/sysconfig/allowed-system-preload-apps.xml; [ "$(grep -c '^</config>' "$L")" = 1 ]; sed 's#^</config>#\t<allowed-system-preload package="io.mesalabs.unica.safetycenter"/>\n&#' "$L" > "$W/t"; mv -f "$W/t" "$L"; chmod 644 "$L"; grep -q '"io.mesalabs.unica.safetycenter"' "$L"
