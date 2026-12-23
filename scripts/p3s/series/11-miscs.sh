# UN1CA unica/patches/miscs  (ADAPTED)
# RescueParty: not needed, this Android 17 already ships ro.config.crashrecovery.disable_factory_reset=true. CoreRune: only looks for SM-A07 and SM-S91.
# Background freezing has rules for SM-G99x, but looks at the donor's system model name.
edit_code framework/services.jar miscs_services.py
# The boot loader must stay unlocked for this system: hide the switch that could lock it.
[ "$(grep -c '^ro.oem_unlock_supported=1$' "$SYS/build.prop")" = 1 ]; sed -i 's/^ro.oem_unlock_supported=1$/ro.oem_unlock_supported=0/' "$SYS/build.prop"
