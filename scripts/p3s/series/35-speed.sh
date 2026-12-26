# Speed and rest (not in UN1CA; asked for by the owner). Only changes with a measured effect; nothing is switched off that works.
# 1. The donor ships its apps compiled, but that code belongs to the unedited framework and is left out. Android then only checks the apps at the first
#    start and compiles them later, when idle and charging. Compile at once what comes with a profile (camera, gallery, phone, contacts, keyboard and others):
#    1 to 2 s per app, and they open 10 to 25 % faster (gallery 157 -> 138 ms, contacts 195 -> 172, phone 277 -> 206).
B=$SYS/build.prop; chmod u+w "$B"
for r in first-boot boot-after-ota; do [ "$(grep -c "^pm.dexopt.$r=verify$" "$B")" = 1 ]; sed -i "s/^pm.dexopt.$r=verify$/pm.dexopt.$r=speed-profile/" "$B"; done
# 2. Always On Display: "activeclock" lets the panel draw the clock by itself. The donor's system service was built without that code, so every minute the
#    clock sent an order that failed, eight times, with the processor awake. The S24 FE does not ask for it either.
F=$SYS/etc/floating_feature.xml; [ "$(grep -c '_CONFIG_AOD_ITEM>activeclock=7,aodversion=7' "$F")" = 1 ]
sed 's#_CONFIG_AOD_ITEM>activeclock=7,#_CONFIG_AOD_ITEM>#' "$F" > "$W/t"; rm "$F"; mv "$W/t" "$F"; chmod 644 "$F"
# 3. Samsung compiles only a small part of the system service (3.5 of 98 MB); starting and ending a window animation is not in it. Compile all of it:
#    9 % less processor time and about 25 % fewer late frames while switching apps fast. Costs 95 MB of storage and about 10 s at the first start.
B=$SYS/build.prop; ! grep -q '^dalvik.vm.systemservercompilerfilter=' "$B"; echo dalvik.vm.systemservercompilerfilter=speed >> "$B"
