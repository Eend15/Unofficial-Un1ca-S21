# UN1CA unica/debloat.sh  (ADAPTED: chosen by the owner's request; everything here was first disabled on the phone and the main apps opened)
# Kept on purpose although UN1CA removes it: PaymentFramework (part of the NFC payment page), eSIM (this phone has it),
# Chrome (the only browser and part of WebView), Link to Windows, Live Transcribe, Voice Access, AR Emoji and the hardware test apps.
[ -n "${PRODUCT:-}" ] && [ -d "$PRODUCT/app" ] || { echo "series 09 must come first"; exit 1; }
gone() { local r=$1 f; shift; for f in "$@"; do [ -e "$r/$f" ] || { echo "not in the donor: $f"; exit 1; }; rm -r "${r:?}/$f"; done; }
# 1. Nothing installs itself when Wi-Fi comes up: Samsung's carrier app installer, the Google Play list, app recommendations, Meta's installer
gone "$SYS" priv-app/OMCAgent5 app/PlayAutoInstallConfig app/MAPSAgent app/FBAppManager_NS priv-app/FBInstaller_NS priv-app/FBServices priv-app/AppUpdateCenter preload
: > "$SYS/etc/vpl_apks_count_list.txt"
# 2. Apps that the owner can install from a store: Meet, Gmail, Maps, YouTube, OneDrive, Smart Tutor; Google Messages stays as the SMS app
gone "$PRODUCT" app/Duo app/Gmail2 app/Maps app/YouTube app/BardShell app/AssistantShell priv-app/SearchSelector overlay/GmsConfigOverlaySearchSelector.apk
gone "$SYS" priv-app/OneDrive_Samsung_v3 priv-app/SamsungMessages hidden/SmartTutor priv-app/MyGalaxyService priv-app/IpsGeofence
# 3. Usage reports, and firmware updates that would be meant for another phone
gone "$SYS" app/DsmsAPK priv-app/DeviceQualityAgent38 priv-app/DiagMonAgent97 priv-app/SOAgent77 priv-app/SVCAgent priv-app/BCService priv-app/FotaAgent
# 4. Refuse to work once the bootloader has been unlocked: Samsung Pass and the digital car keys
gone "$SYS" app/SamsungPassAutofill_v1 priv-app/SamsungPass priv-app/AuthFramework priv-app/DigitalKey priv-app/SamsungCarKeyFw etc/init/samsung_pass_authenticator_service.rc
# 5. Voices for reading aloud; German and English stay, others can be downloaded in Settings
for d in "$SYS"/app/SamsungTTSVoice_*; do case $d in *_de_DE_*|*_en_GB_*|*_en_US_*) ;; *) rm -r "$d";; esac; done; [ "$(ls -d "$SYS"/app/SamsungTTSVoice_* | wc -l)" = 3 ]
# 6. Permission files of the removed apps
for n in com.samsung.android.app.omcagent com.samsung.android.app.updatecenter com.microsoft.skydrive com.samsung.android.messaging com.mygalaxy.service com.samsung.android.ipsgeofence \
    com.samsung.android.dsms com.samsung.android.dqagent com.sec.android.diagmonagent com.sec.android.soagent com.samsung.android.svcagent com.sec.bcservice com.wssyncmldm \
    com.samsung.android.samsungpass com.samsung.android.samsungpassautofill com.samsung.android.authfw com.samsung.android.dkey com.samsung.android.carkey meta; do
    c=0; for f in "$SYS"/etc/{permissions/privapp-permissions,permissions/signature-permissions,default-permissions/default-permissions,sysconfig/preinstalled-packages}-$n.xml; do [ ! -e "$f" ] || { rm "$f"; c=1; }; done
    [ $c = 1 ] || { echo "no permission file for $n"; exit 1; }
done
gone "$SYS" etc/sysconfig/meta-hiddenapi-package-allowlist.xml etc/sysconfig/samsungauthframework.xml etc/sysconfig/samsungpassapp.xml etc/permissions/authfw.xml etc/permissions/com.samsung.feature.ipsgeofence.xml
