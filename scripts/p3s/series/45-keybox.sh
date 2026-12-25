# UN1CA mods/keybox: spoof hardware attestation  (restored)
# Keybox card: Spoof hardware attestation toggle, Import keybox XML, Delete keybox data.
# Classes + keystore hooks: smali/keybox_framework.py (framework.jar). The imported keybox is stored at
# runtime in Settings.Secure "unica_keybox_data"; the enable flag/status is persist.sys.unica.keybox.
# The user supplies their own Google-signed keybox XML (Import); nothing is shipped here.
# Works with 44-pif.sh: PlayIntegrityHooks lets the imitation keybox answer key attestation (DEVICE/STRONG).
# Opt-in while the backing is finished: new classes + KeyStore2 hooks apply, but the IKeystore*$Stub$Proxy
# hunks need per-method scoping (non-unique anchors under smali_jar's line-agnostic patch). Gated until then.
[ "${RESTORE_KEYBOX:-}" ] || return 0

edit_code framework/framework.jar keybox_framework.py

# Enable flag off by default (user turns it on in the page after importing a keybox).
[ "$(tail -c1 "$SYS/build.prop" | wc -l)" = 1 ]; ! grep -q '^persist.sys.unica.keybox=' "$SYS/build.prop"
printf '%s\n' 'persist.sys.unica.keybox=false' >> "$SYS/build.prop"

# Property context for the keybox enable/status prop (keybox data itself is a Settings.Secure value,
# managed by the system, so no extra context/dir is needed for it).
C=$SYS/etc/selinux/plat_property_contexts; ! grep -q 'persist.sys.unica.keybox' "$C"; cp "$C" "$W/t"
printf '\n%s\n' 'persist.sys.unica.keybox u:object_r:system_prop:s0 exact bool' >> "$W/t"
rm "$C"; mv "$W/t" "$C"; chmod 644 "$C"; meta system/etc/selinux/plat_property_contexts 0 0 644 system_file
# VERIFY on device: Settings.Secure value size limit is ample for a keybox XML; confirm the import + a
# test attestation (e.g. Key Attestation Demo / Play Integrity API) returns the imitation chain and that
# keystore stays stable (no app crashes). KeyboxDbHelper uses an in-process "unica_keystore.db" cache.
