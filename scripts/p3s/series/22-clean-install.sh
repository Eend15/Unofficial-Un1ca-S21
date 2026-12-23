# UN1CA unica/mods/setupwizard (navigation step), unica/patches/bluetooth/sbm, unica/mods/preload  (ADAPTED)
# 1. Setup wizard. UN1CA's own disclaimer page is left out; the "recommended apps" step does nothing without OMCAgent (series 15).
edit_code priv-app/SecSetupWizard_Global/SecSetupWizard_Global.apk setup_wizard.py
# 2. Bluetooth module: only this app inside it changes
mkdir "$W/bt2"; mv "$SYS/apex/com.android.bt.apex" "$W/bt2/com.android.bt.apex"; [ -s "${P3S_KEY:-$P/keys/p3s_platform}.pk8" ]
b=$(cd "$W/bt/donor/tree" && ls app/Bluetooth@*/Bluetooth.apk); [ -f "$W/bt/donor/tree/$b" ]
mkdir -p "$W/bt2/t"; APKTOOL=$P/tools/bin/apktool.jar BUILD_TOOLS=${BUILD_TOOLS:-$HOME/android-sdk/build-tools/36.0.0} P3S_TMP=$W/bt2/t \
    python3 -I "$HERE/smali_jar.py" "$W/bt/donor/tree/$b" "$W/bt2/Bluetooth.apk" "$HERE/smali/bluetooth_sbm.py" --key "${P3S_KEY:-$P/keys/p3s_platform}"
python3 -I "$HERE/build_runtime_apex.py" "$W/bt2/com.android.bt.apex" - "$SYS/apex/com.android.bt.apex" "$W/bt2/w" "$P/tools/bin" "$SEC" "file=$b:$W/bt2/Bluetooth.apk"
# 3. Clock, Calculator and Calendar: Samsung ships them in the userdata image, which a ROM does not have.
#    Files from Samsung's Galaxy Store, not in this repository; put them in $P/inputs/store. Only these exact files are accepted.
add_app() { # folder package sha256
    local f=$P/inputs/store/$2.apk d=$SYS/app/$1 l; [ ! -e "$d" ]; echo "$3  $f" | sha256sum -c --quiet
    mkdir "$d"; cp "$f" "$d/$1.apk"; chmod 644 "$d/$1.apk"; meta "system/app/$1" 0 0 755 system_file; meta "system/app/$1/$1.apk" 0 0 644 system_file
    # Android does not unpack libraries of system apps: compressed ones must lie beside the app
    [ "$(unzip -v "$f" 'lib/arm64-v8a/*' | grep -c 'Defl')" -gt 0 ] || return 0
    mkdir -p "$d/lib/arm64"; unzip -q -j "$f" 'lib/arm64-v8a/*.so' -d "$d/lib/arm64"; meta "system/app/$1/lib" 0 0 755 system_lib_file; meta "system/app/$1/lib/arm64" 0 0 755 system_lib_file
    for l in "$d"/lib/arm64/*.so; do chmod 644 "$l"; meta "system/app/$1/lib/arm64/${l##*/}" 0 0 644 system_lib_file; done; echo "  $1: $(ls "$d/lib/arm64" | wc -l) libraries"; }
add_app ClockPackage com.sec.android.app.clockpackage 9a7475774a654dc2190227bf1e2bd9567dc1ba562999e68f4c9aaec1842b1858
add_app SecCalculator_R com.sec.android.app.popupcalculator 50aa3f9b70ee7af8e9243d826107605b358ef4af6e999e1a4b714e067e48b8d1
add_app SamsungCalendar com.samsung.android.calendar 50161bb01e22966dbba78f90491a3695a3d870ea5630d1bd28e021557ebadc56
L=$SYS/etc/sysconfig/allowed-system-preload-apps.xml; for a in com.sec.android.app.clockpackage com.sec.android.app.popupcalculator com.samsung.android.calendar; do
    grep -q "\"$a\"" "$L" || { sed "s#^</config>#\t<allowed-system-preload package=\"$a\"/>\n&#" "$L" > "$W/t"; mv -f "$W/t" "$L"; chmod 644 "$L"; }; grep -q "\"$a\"" "$L"; done
