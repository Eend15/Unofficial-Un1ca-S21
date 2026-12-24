# UN1CA unica/mods/deknox, the version for Android 17: only Java code and files, no programs of another phone  (ADAPTED)
# Off: DualDAR, HDM, KnoxGuard, mPOS, blockchain, MDF, Knox Matrix AI privacy. Kept: Secure Folder, screen lock, key storage, KnoxCore.
# Not needed on Android 17: UN1CA's older vold, SQLite and SDP parts; Samsung removed SDP itself.
[ -d "$PRODUCT" ] && declare -F gone > /dev/null || { echo "series 15 must come first"; exit 1; }
# 1. Apps, programs and start scripts
gone "$SYS" app/BlockchainBasicKit bin/dualdard etc/init/dualdard.rc etc/init/kpp.init.rc etc/init/kss.init.rc \
    priv-app/HdmApk priv-app/KnoxFrameBufferProvider priv-app/KnoxGuard priv-app/KnoxMposAgent priv-app/KnoxNeuralNetworkRuntime priv-app/KnoxPushManager priv-app/KnoxSandbox priv-app/KnoxZtFramework \
    etc/permissions/signature-permissions-com.samsung.android.kgclient.xml etc/sysconfig/preinstalled-packages-com.samsung.android.coldwalletservice.xml
for n in hdmapp kgclient knox.kfbp knox.knnr knox.mpos knox.pushmanager knox.sandbox knox.zt.framework; do gone "$SYS" etc/permissions/privapp-permissions-com.samsung.android.$n.xml; done
# 2. Code
edit_code framework/framework.jar deknox_framework.py
edit_code framework/services.jar deknox_services.py
for f in framework/knoxsdk.jar app/Traceur/Traceur.apk priv-app/DeviceDiagnostics/DeviceDiagnostics.apk priv-app/ManagedProvisioning/ManagedProvisioning.apk \
    priv-app/SecSettings/SecSettings.apk priv-app/SecSettingsIntelligence/SecSettingsIntelligence.apk system_ext/priv-app/StorageManager/StorageManager.apk; do edit_code $f deknox_knoxsdk.py; done
edit_code system_ext/priv-app/SystemUI/SystemUI.apk deknox_systemui.py
edit_code priv-app/KnoxCore/KnoxCore.apk deknox_knoxcore.py
# 3. Properties (UN1CA's list) and the blockchain feature
prop() { # file name [value]: change the line, or remove it without a value; it must be there exactly once
    [ "$(grep -c "^$2=" "$1")" = 1 ] || { echo "property $2 not found once in $1"; exit 1; }
    awk -v n="$2=" -v v="${3:-}" 'index($0,n)==1{if(v!="")print n v; next}{print}' "$1" > "$W/t"; cat "$W/t" > "$1"; }
B=$SYS/build.prop; chmod u+w "$B"
for n in security.mdf.result security.mdf ro.security.mdf.ver ro.security.mdf.release ro.security.wlan.ver ro.security.wlan.release ro.security.bt.ver ro.security.bt.release ro.security.bio.ver ro.security.bio.release ro.security.mdf.ux ro.security.ai.privacy; do prop "$B" $n; done
prop "$B" ro.config.dmverity N; grep -qx ro.security.fips.ux=Disabled "$B"
V25=$W/vendor-edit/replace/build.prop; [ ! -e "$V25" ]; mkdir -p "${V25%/*}"; cp "$TGT/vendor/build.prop" "$V25"; chmod u+w "$V25"
prop "$V25" ro.security.fips.ux Disabled; prop "$V25" ro.security.fips_skc.ver; prop "$V25" ro.security.fips_scrypto.ver
F=$SYS/etc/floating_feature.xml; [ "$(grep -c FRAMEWORK_SUPPORT_BLOCKCHAIN_SERVICE "$F")" = 1 ]; grep -v FRAMEWORK_SUPPORT_BLOCKCHAIN_SERVICE "$F" > "$W/t"; mv -f "$W/t" "$F"; chmod 644 "$F"
python3 -I -c 'import sys,xml.dom.minidom as m; m.parse(sys.argv[1])' "$F"
