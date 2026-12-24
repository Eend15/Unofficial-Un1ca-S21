# UN1CA unica/patches/product_feature (API level, audio) and unica/patches/__props  (ADAPTED: values from this phone's stock HZC2)
# Not needed: RIL_FEATURES (no Android 17 code asks for the two extra names), SIM slot count (Android 17 already handles old vendors).
# Left alone: HdmSakManager and TAProxy give the same result for 30 and 34 on this vendor.
edit_code framework/services.jar api_level_services.py
edit_code framework/esecomm.jar api_level_esecomm.py
edit_code framework/framework.jar product_framework.py
edit_code priv-app/SecSettings/SecSettings.apk product_settings.py
# Shown in the UN1CA page as "1.0 (Cinnamon Bun)": UN1CA's own form, version and code name (Android 17's).
# A fingerprint of this build, so that Android notices every new build. The donor's fingerprint never changes between two builds.
B=$(basename "$OUT"); T=$(date +%s); chmod u+w "$SYS/build.prop"
printf '%s\n' '' '# UN1CA' "ro.unica.version=${ROM_VERSION:-1.0}" "ro.unica.codename=Cinnamon Bun" "ro.unica.build=$B" "ro.unica.timestamp=$T" ro.unica.device=p3s "ro.unica.fingerprint=unica/p3s:17/$B/$T:user/test-keys" >> "$SYS/build.prop"
C=$SYS/etc/selinux/plat_property_contexts; ! grep -q ro.unica "$C"; cp "$C" "$W/t"; printf '\n' >> "$W/t"
for p in version codename build timestamp device fingerprint; do echo "ro.unica.$p u:object_r:build_prop:s0 exact string"; done >> "$W/t"; rm "$C"; mv "$W/t" "$C"; chmod 644 "$C"
