# UN1CA unica/patches/stock_blobs (rest), platform/exynos2100/patches/blobs, target/p3s/patches/raw_camera, unica/patches/legacy (heatmap)  (ADAPTED)
add() { [ ! -e "$SYS/$1" ] || { echo "already there: $1"; exit 1; }; from_stock "/system/$1" "$SYS/$1"; chmod 644 "$SYS/$1"; meta "system/$1" 0 0 644 "$2"; }
swap() { [ -e "$SYS/$1" ]; rm "$SYS/$1"; from_stock "/system/$1" "$SYS/$1"; chmod 644 "$SYS/$1"; }
# 1. Samsung logo at the panel's own 1440x3200 (donor: 1080x2340). UN1CA's 2024 animation has no 1440x3200 version and skips this phone too.
for f in bootsamsung bootsamsungloop shutdown; do swap media/$f.qmg; done
# 2. Secure element script for another chip (JCOP 6.2; this phone has 5.4). Stock has none.
rm "$SYS/etc/COSPatchScript"; echo system/etc/COSPatchScript | drop_paths
# 3. Battery heat map service: reads sec_auth, a battery chip this phone does not have
rm "$SYS/bin/heatmap" "$SYS/etc/init/init.sec-heatmap.rc"; printf '%s\n' system/bin/heatmap system/etc/init/init.sec-heatmap.rc | drop_paths
# 4. Battery health model of this phone's own battery; the donor's is for another cell and its result is written to /efs
A=priv-app/SohService/SohService.apk; mkdir -p "$W/soh"; from_stock /system/$A "$W/soh/stock.apk"; ops=()
for d in A L default; do for f in Slope hiddenBias Probe_R01 Vsei_Soc_initial hiddenWeight inputBias inputWeight; do
    s=$d; [ $d != default ] || s=A; unzip -p "$W/soh/stock.apk" "assets/0/$s/$f.csv" > "$W/soh/$d-$f"; [ -s "$W/soh/$d-$f" ]; ops+=("replace=assets/0/$d/$f.csv:$W/soh/$d-$f"); done; done
python3 -I "$HERE/edit_apk_assets.py" "$SYS/$A" "$W/soh/new.apk" "${ops[@]}"; rm "$SYS/$A"; mv "$W/soh/new.apk" "$SYS/$A"; chmod 644 "$SYS/$A"
# 5. Device key and credential libraries: this vendor speaks keymaster 4 and HIDL, the donor's libraries only keymint and AIDL (same JNI functions)
swap lib64/lib_nativeJni.dk.samsung.so; swap lib64/libucm_esecomm_adapter.so
rm "$SYS/lib64/libdk_native_keymint.so"; echo system/lib64/libdk_native_keymint.so | drop_paths
for l in libdk_native_keymaster libucm_tlc_hidl_api vendor.samsung.hardware.tlc.ucm@2.0; do add lib64/$l.so system_lib_file; done
sed -i 's/^libdk_native_keymint\.so/libdk_native_keymaster.so/' "$SYS"/etc/public.libraries*.txt
# 6. Graphics driver packages that this phone's vendor/build.prop names, LED cover, sensor feature
for a in GameDriver-EX2100 DevGPUDriver-EX2100 LedBackCoverAppUnbound; do mkdir "$SYS/priv-app/$a"; meta system/priv-app/$a 0 0 755 system_file; add priv-app/$a/$a.apk system_file; done
# Android 17 skips system apps that are not on this list
L=$SYS/etc/sysconfig/allowed-system-preload-apps.xml; [ "$(grep -c '^</config>' "$L")" = 1 ]
sed 's#^</config>#\t<allowed-system-preload package="com.samsung.gamedriver.ex2100"/>\n\t<allowed-system-preload package="com.samsung.pregpudriver.ex2100"/>\n\t<allowed-system-preload package="com.samsung.android.app.ledbackcover"/>\n&#' "$L" > "$W/t"; mv -f "$W/t" "$L"; chmod 644 "$L"
for f in android.hardware.sensor.hifi_sensors privapp-permissions-com.samsung.android.app.ledbackcover; do add etc/permissions/$f.xml system_file; done
# 7. "Hey Google" enrolment for this phone's audio chip
for a in OKGoogle XGoogle; do
    o=priv-app/HotwordEnrollment${a}Ex4CORTEXM55; n=priv-app/HotwordEnrollment${a}Ex3CORTEXM4; [ -d "$PRODUCT/$o" ]; rm -r "${PRODUCT:?}/$o"; mkdir "$PRODUCT/$n"
    debugfs -R "dump /$n/${n#*/}.apk $PRODUCT/$n/${n#*/}.apk" "$STOCK/product.img" 2>/dev/null; [ -s "$PRODUCT/$n/${n#*/}.apk" ]; chmod 644 "$PRODUCT/$n/${n#*/}.apk"
    for m in fs_config-product file_context-product; do grep -v "$o" "$W/$m" > "$W/t"; mv "$W/t" "$W/$m"; done
    printf '%s\n' "product/$n 0 0 755 capabilities=0x0" "product/$n/${n#*/}.apk 0 0 644 capabilities=0x0" >> "$W/fs_config-product"
    printf '%s\n' "/product/$n u:object_r:system_file:s0" "/product/$n/${n#*/}\.apk u:object_r:system_file:s0" >> "$W/file_context-product"
done
# 8. RAW photos on every camera: one test in this phone's own camera library is skipped (UN1CA's own patterns, each found exactly once)
for l in lib/libexynoscamera3.so:f0b12649:00bf2649 lib64/libexynoscamera3.so:88020036c10d00b0:1f2003d5c10d00b0; do IFS=: read -r f a b <<< "$l"
    mkdir -p "$W/vendor-edit/replace/${f%/*}"
    python3 -I -c 'import sys; s,d,a,b=sys.argv[1:]; a,b=bytes.fromhex(a),bytes.fromhex(b); t=open(s,"rb").read(); assert t.count(a)==1 and len(a)==len(b); open(d,"wb").write(t.replace(a,b))' "$TGT/vendor/$f" "$W/vendor-edit/replace/$f" $a $b; done
