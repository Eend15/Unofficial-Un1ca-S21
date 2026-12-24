# UN1CA unica/mods blocklist, tweaks, pinconfirm and setupwizard: parts that Android 17 needs extra  (ADAPTED)
edit_code framework/services.jar mods2_services.py
edit_code priv-app/SecSettings/SecSettings.apk mods2_settings.py
# Setup wizard: UN1CA's own page and closing picture, no "recommended apps" step
A=priv-app/SecSetupWizard_Global/SecSetupWizard_Global.apk; mkdir -p "$W/wizard"; [ -s "${P3S_KEY:-$P/keys/p3s_platform}.pk8" ]
APKTOOL=$P/tools/bin/apktool.jar BUILD_TOOLS=${BUILD_TOOLS:-$HOME/android-sdk/build-tools/36.0.0} python3 -I "$HERE/setup_wizard_res.py" "$SYS/$A" "$W/wizard.apk" \
    "$P/rom/unica/mods/setupwizard/SecSetupWizard_Global.apk/res" "$SYS/framework/framework-res.apk" "$W/wizard" "${P3S_KEY:-$P/keys/p3s_platform}"
rm "${SYS:?}/${A:?}"; mv "$W/wizard.apk" "$SYS/$A"; chmod 644 "$SYS/$A"
edit_code $A setup_wizard_page.py
