# UN1CA mods/pif: Play Integrity Fix  (restored)
# PIF card of the Spoof page: enable toggle, Update, Import custom props. The page itself comes from 23-options.
# Classes + hooks: smali/pif_framework.py (framework.jar) and smali/pif_services.py (services.jar).
# Props live in persist.sys.pif.* system properties, set by the Update/Import actions in SecSettings;
# the enable flag is persist.sys.unica.pif (off until the user turns it on in the page).
# Both patchers validate clean against this port's framework.jar / services.jar. pif_framework.py keeps
# PlayIntegrityHooks.shouldBlockKeyAttestation()'s real body, which references the keybox classes that
# 45-spoof-keybox.sh installs, so select 44 and 45 together in P3S_SERIES (framework.jar won't resolve otherwise).
edit_code framework/framework.jar pif_framework.py
edit_code framework/services.jar pif_services.py

# Enable flag off by default (user turns it on in the page).
[ "$(tail -c1 "$SYS/build.prop" | wc -l)" = 1 ]; ! grep -q '^persist.sys.unica.pif=' "$SYS/build.prop"
printf '%s\n' 'persist.sys.unica.pif=false' >> "$SYS/build.prop"

# Let SecSettings (system_app) set + persist the PIF props, and let readers read them.
# VERIFY on device: if SELinux denies system_app set_prop on system_prop, define a dedicated pif_prop type
# (plat_property_contexts + a .te allow) or set the props from a privileged init trigger instead.
C=$SYS/etc/selinux/plat_property_contexts; ! grep -q 'persist.sys.pif.' "$C"; cp "$C" "$W/t"; printf '\n' >> "$W/t"
{
    echo 'persist.sys.unica.pif u:object_r:system_prop:s0 exact bool'
    for p in brand device fingerprint id incremental manufacturer model product release security_patch; do
        echo "persist.sys.pif.$p u:object_r:system_prop:s0 exact string"
    done
    echo 'persist.sys.pif.first_api_level u:object_r:system_prop:s0 exact int'
} >> "$W/t"
rm "$C"; mv "$W/t" "$C"; chmod 644 "$C"; meta system/etc/selinux/plat_property_contexts 0 0 644 system_file
