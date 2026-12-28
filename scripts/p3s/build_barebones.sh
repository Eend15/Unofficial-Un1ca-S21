#!/usr/bin/env bash
# Barebones One UI 9 / Android 17 test build for the Galaxy S21 Ultra (p3s).
# Only changes needed to boot. No ROM patches, tweaks, debloat or root.
#
# usage: build_barebones.sh WORKSPACE STOCK_IMAGES KERNEL_DIR STOCK_BOOT OUTPUT [--bootwatch]
# --bootwatch adds a log collector that returns to recovery after a failed boot (test builds only).
# All inputs are read only. OUTPUT must not exist yet.
set -euo pipefail
P=$1 STOCK=$2 KERNEL=$3 STOCK_BOOT=$4 OUT=$5
HERE=$(cd "$(dirname "$0")" && pwd)
DONOR=$P/firmware/SM-S721B_EUX TGT=$P/firmware/SM-G998B_AUT_HZC2 SEC=$P/rom/security
export PATH=$P/tools/bin:$PATH:/usr/sbin
[ ! -e "$OUT" ] || { echo "$OUT already exists"; exit 1; }
W=$OUT/work; mkdir -p "$W" "$OUT/images"
say() { echo "[$(date +%T)] $*"; }
from_stock() { debugfs -R "dump \"$1\" \"$2\"" "$STOCK/system.img" 2>/dev/null; [ -s "$2" ] || { echo "missing in stock: $1"; exit 1; }; }

say "Copying donor system"
cp -a "$DONOR/system" "$W/system"
cp "$DONOR/fs_config-system" "$W/fs_config-system"; cp "$DONOR/file_context-system" "$W/file_context-system"
SYS=$W/system/system EXT=$W/system/system/system_ext
esc() { sed -E 's/[].[+*?(){}^$|]/\\&/g' <<< "$1"; }
meta() { # path uid gid mode label
    echo "$1 $2 $3 $4 capabilities=0x0" >> "$W/fs_config-system"
    local e; e=$(esc "$1"); [ -n "$e" ]; echo "/$e u:object_r:$5:s0" >> "$W/file_context-system"
}
unmeta() { awk -v p="$1" '$1!=p' "$W/fs_config-system" > "$W/t"; mv "$W/t" "$W/fs_config-system"
    P2="/$(esc "$1")" awk '$1!=ENVIRON["P2"]' "$W/file_context-system" > "$W/t"; mv "$W/t" "$W/file_context-system"; }

say "1. SELinux mapping for the Android 11 vendor"
M=system/etc/selinux/mapping X=system/system_ext/etc/selinux/mapping
for f in 30.0.cil 30.0.compat.cil 31.0.cil; do from_stock "/$M/$f" "$W/sys_$f"; from_stock "/$X/$f" "$W/ext_$f"; done
python3 -I "$HERE/derive_mapping.py" "$W/sys_31.0.cil" "$DONOR/system/$M/31.0.cil" "$W/sys_30.0.cil" "$SYS/etc/selinux/mapping/30.0.cil"
python3 -I "$HERE/derive_mapping.py" "$W/ext_31.0.cil" "$DONOR/system/$X/31.0.cil" "$W/ext_30.0.cil" "$EXT/etc/selinux/mapping/30.0.cil"
cp "$W/sys_30.0.compat.cil" "$SYS/etc/selinux/mapping/30.0.compat.cil"
cp "$W/ext_30.0.compat.cil" "$EXT/etc/selinux/mapping/30.0.compat.cil"
L1=$(awk '$1 ~ /^\/system\/etc\/selinux\/mapping\/31/{split($2,a,":");print a[3];exit}' "$DONOR/file_context-system")
L2=$(awk '$1 ~ /^\/system\/system_ext\/etc\/selinux\/mapping\/31/{split($2,a,":");print a[3];exit}' "$DONOR/file_context-system")
for f in 30.0.cil 30.0.compat.cil; do meta "$M/$f" 0 0 644 "$L1"; meta "$X/$f" 0 0 644 "$L2"; done

say "2. VNDK 30"
rm "$EXT/apex/com.android.vndk.v34.apex"; unmeta system/system_ext/apex/com.android.vndk.v34.apex
from_stock /system/system_ext/apex/com.android.vndk.v30.apex "$EXT/apex/com.android.vndk.v30.apex"
meta system/system_ext/apex/com.android.vndk.v30.apex 0 0 644 system_file
[ "$(grep -c '<version>34</version>' "$EXT/etc/vintf/manifest.xml")" = 1 ]
sed -i 's|<version>34</version>|<version>30</version>|' "$EXT/etc/vintf/manifest.xml"

say "3. VINTF matrices for the vendor's level"
for l in 5 6; do
    from_stock /system/etc/vintf/compatibility_matrix.$l.xml "$SYS/etc/vintf/compatibility_matrix.$l.xml"
    meta system/etc/vintf/compatibility_matrix.$l.xml 0 0 644 system_file
done

# Android 17 dropped vendor policy 30.0 from its list; step 1 ships the matching mapping, so declare it.
DM=$SYS/etc/vintf/compatibility_matrix.device.xml
grep -q '<sepolicy-version>30.0<' "$DM" && { echo "30.0 already listed"; exit 1; }
sed 's#^\( *\)<sepolicy-version>31.0</sepolicy-version>#\1<sepolicy-version>30.0</sepolicy-version>\n&#' "$DM" > "$W/t"
[ "$(grep -c '<sepolicy-version>30.0<' "$W/t")" = 1 ]; python3 -I -c 'import sys,xml.dom.minidom as m; m.parse(sys.argv[1])' "$W/t"
rm "$DM"; mv "$W/t" "$DM"; chmod 644 "$DM"

say "4. 32-bit libraries, linker and runtime APEX (from the S21 Ultra's own firmware)"
[ "$(ls "$SYS/lib")" = modules ]
while IFS= read -r f; do
    [ "$f" = modules ] && continue   # stock link to a kernel module partition p3s does not have
    s=$TGT/system/lib/$f d=$SYS/lib/$f; label=system_lib_file; [[ $f == bootstrap* ]] && label=system_bootstrap_lib_file
    if [ -L "$s" ]; then cp -P "$s" "$d"; meta "system/lib/$f" 0 0 644 $label
    elif [ -d "$s" ]; then mkdir "$d"; meta "system/lib/$f" 0 0 755 $label
    else cp "$s" "$d"; meta "system/lib/$f" 0 0 644 $label; fi
done < <(cd "$TGT/system/lib" && find . -mindepth 1 -printf '%P\n' | LC_ALL=C sort)
from_stock /system/bin/bootstrap/linker "$SYS/bin/bootstrap/linker"
meta system/bin/bootstrap/linker 0 2000 755 system_linker_exec
ln -s /apex/com.android.runtime/bin/linker "$SYS/bin/linker"; meta system/bin/linker 0 2000 755 system_linker_exec
rm "$SYS/apex/com.android.runtime.apex"
python3 -I "$HERE/build_runtime_apex.py" "$DONOR/system/system/apex/com.android.runtime.apex" \
    "$TGT/system/apex/com.android.runtime.apex" "$SYS/apex/com.android.runtime.apex" "$W/runtime" "$P/tools/bin" "$SEC"

say "4b. Thermal policy: stock S21 Ultra instead of S24 FE"
# The S24 FE policy limits an NPU clock this phone does not have, and the health service crashes on it.
# Without the encrypted policies the unmodified app reads plain XML named by the floating feature.
SD=priv-app/SamsungDeviceHealthManagerService/SamsungDeviceHealthManagerService.apk
from_stock /system/$SD "$W/stock-sdhms.apk"; mkdir -p "$W/sdhms"
unzip -q -o -j "$W/stock-sdhms.apk" res/raw/siop_p3s_exynos2100.xml -d "$W/sdhms"
bash "$HERE/read_sdhms_policy.sh" "$DONOR/system/system/$SD" siop_r12s_s5e9945 "$W/sdhms/donor"
python3 -I "$HERE/check_sdhms_policy.py" "$DONOR/system/system/$SD" "$W/sdhms/siop_p3s_exynos2100.xml" "$W/sdhms/p3s.xml"
for f in "$W/sdhms/p3s.xml" "$W/sdhms/donor/siop_default.xml" "$W/sdhms/donor/ssrm_default.xml"; do python3 -I "$HERE/check_sdhms_policy.py" "$DONOR/system/system/$SD" "$f"; done
python3 -I "$HERE/edit_apk_assets.py" "$DONOR/system/system/$SD" "$W/sdhms/new.apk" \
    remove=assets/siop_default remove=assets/siop_model remove=assets/ssrm_default \
    "add=assets/siop_default.xml:$W/sdhms/donor/siop_default.xml" \
    "add=assets/siop_p3s_exynos2100.xml:$W/sdhms/p3s.xml" "add=assets/ssrm_default.xml:$W/sdhms/donor/ssrm_default.xml"
rm "$SYS/$SD"; cp "$W/sdhms/new.apk" "$SYS/$SD"
rm -f "$W/t"; sed 's#>siop_r12s_s5e9945</SEC_FLOATING_FEATURE_SYSTEM_CONFIG_SIOP#>siop_p3s_exynos2100</SEC_FLOATING_FEATURE_SYSTEM_CONFIG_SIOP#' "$SYS/etc/floating_feature.xml" > "$W/t"
grep -q '>siop_p3s_exynos2100<' "$W/t"; rm "$SYS/etc/floating_feature.xml"; mv "$W/t" "$SYS/etc/floating_feature.xml"

say "4c. Secure storage and engineering mode clients that speak the vendor's HIDL interfaces"
# The A17 clients only know the AIDL services; without an answer Bluetooth times out while reading its key.
for l in libvkmanager.so libvkjni.so lib.engmode.samsung.so lib.engmodejni.samsung.so; do
    rm "$SYS/lib64/$l"; from_stock /system/lib64/$l "$SYS/lib64/$l"
done
for l in vendor.samsung.hardware.security.{engmode@1.0,vaultkeeper@2.0}.so; do
    [ ! -e "$SYS/lib64/$l" ]; from_stock /system/lib64/$l "$SYS/lib64/$l"; meta system/lib64/$l 0 0 644 system_lib_file
done
rm "$SYS/apex/com.android.bt.apex"
python3 -I "$HERE/build_runtime_apex.py" "$DONOR/system/system/apex/com.android.bt.apex" - "$SYS/apex/com.android.bt.apex" "$W/bt" "$P/tools/bin" "$SEC" \
    link=lib64/libhidlbase.so:/system/lib64/libhidlbase.so \
    link=lib64/vendor.samsung.hardware.security.vaultkeeper@2.0.so:/system/lib64/vendor.samsung.hardware.security.vaultkeeper@2.0.so

say "5. 64-bit app ABI only"
chmod u+w "$SYS/build.prop"
printf '%s\n' '' '# p3s barebones: the donor has no 32-bit app runtime' ro.product.cpu.abilist=arm64-v8a \
    ro.product.cpu.abilist32= ro.product.cpu.abilist64=arm64-v8a >> "$SYS/build.prop"

if [ "${6:-}" = --bootwatch ]; then
    say "5b. TEST ONLY: boot log collector and automatic return to recovery"
    cp "$HERE/bootwatch/p3s-bootwatch.sh" "$SYS/bin/"; meta system/bin/p3s-bootwatch.sh 0 2000 755 system_file
    cp "$HERE/bootwatch/p3s-bootwatch.rc" "$SYS/etc/init/"; meta system/etc/init/p3s-bootwatch.rc 0 0 644 system_file
    cat "$HERE/bootwatch/p3s-bootwatch.cil" >> "$EXT/etc/selinux/system_ext_sepolicy.cil"
    [ "$(grep -c "^    start ueventd$" "$SYS/etc/init/hw/init.rc")" = 1 ]
    sed -i "s/^    start ueventd$/&\n    start p3s_bootwatch/" "$SYS/etc/init/hw/init.rc"
    sed -i -E "s/^( *reboot_on_failure) reboot,.*/\1 reboot,recovery/" "$SYS"/etc/init/{apexd,netbpfload,netd,vold,hw/init}.rc
    say "5d. TEST ONLY: files pushed to /data/local/live lie over the system from the next start (live/live_push.sh)"
    cp "$HERE/live/p3s-live.sh" "$SYS/bin/"; meta system/bin/p3s-live.sh 0 2000 755 system_file
    cp "$HERE/live/p3s-live.rc" "$SYS/etc/init/"; meta system/etc/init/p3s-live.rc 0 0 644 system_file
    basename "$OUT" > "$SYS/etc/p3s-build"; meta system/etc/p3s-build 0 0 644 system_file
    [ "$(grep -c "^    exec_start derive_classpath$" "$SYS/etc/init/hw/init.rc")" = 1 ]
    sed -i "s/^    exec_start derive_classpath$/    exec_start p3s_live\n&/" "$SYS/etc/init/hw/init.rc"
    if [ -n "${P3S_ADB_KEYS:-}" ]; then
        say "5c. TEST ONLY: root ADB for the PC key in P3S_ADB_KEYS; ADB authentication stays on"
        rm "$W/system/adb_keys"; awk 'NF{print $1" p3s-test-pc"}' "$P3S_ADB_KEYS" > "$W/system/adb_keys"
        unmeta adb_keys; meta adb_keys 0 0 644 system_file
        grep -q '^ro.debuggable=0$' "$SYS/build.prop"; sed -i 's/^ro.debuggable=0$/ro.debuggable=1/' "$SYS/build.prop"
    fi
fi

# UN1CA patches, one file each; P3S_SERIES="01 02" selects them. Empty = barebones.
. "$HERE/code_edits.sh"
for n in ${P3S_SERIES:-}; do
    f=$(ls "$HERE/series/$n"-*.sh); say "UN1CA $(basename "$f" .sh)"; . "$f"
done
say "Code edits"; apply_code_edits

say "6. Vendor: edit a copy of the stock ext4 image in place"
blocks() { dumpe2fs -h "$1" 2>/dev/null | awk '/^Block count/{print $3}'; }
for i in vendor odm; do cp "$STOCK/$i.img" "$OUT/images/$i.img"; truncate -s $(( $(blocks "$STOCK/$i.img") * 4096 )) "$OUT/images/$i.img"; done
VI=$OUT/images/vendor.img; mkdir "$W/vendor"
put() { # local_file path_in_vendor uid gid mode label
    printf 'u:object_r:%s:s0\0' "$6" > "$W/label"
    debugfs -w -f - "$VI" > "$W/debugfs.log" 2>&1 <<CMD
rm $2
write $1 $2
sif $2 uid $3
sif $2 gid $4
sif $2 mode 0100$5
ea_set -f $W/label $2 security.selinux
CMD
    debugfs -R "dump $2 $W/readback" "$VI" 2>/dev/null; cmp "$1" "$W/readback"
}
V=$TGT/vendor
sed 's/^ro.zygote=zygote64_32$/ro.zygote=zygote64/' "$V/default.prop" > "$W/vendor/default.prop"
grep -qx ro.zygote=zygote64 "$W/vendor/default.prop"
grep -q dex2oat64.enabled "$W/vendor/default.prop" "$V/build.prop" && { echo "dex2oat64 already set"; exit 1; }
printf '%s\n' '# p3s: the A17 runtime has no dex2oat32' dalvik.vm.dex2oat64.enabled=true >> "$W/vendor/default.prop"
cp "$V/ueventd.rc" "$W/vendor/ueventd.rc"
{ cat "$V/etc/selinux/vendor_file_contexts"; printf '\n/dev/ion    u:object_r:ion_device:s0\n'; } > "$W/vendor/vendor_file_contexts"
sed 's/^init\.svc\.vendor\.wvkprov_server_hal/# duplicate of system_ext: &/' "$V/etc/selinux/vendor_property_contexts" > "$W/vendor/vendor_property_contexts"
FF=$W/flop_fstab; mkdir "$W/vb"
python3 -I "$P/tools/bin/unpack_bootimg" --boot_img "$KERNEL/vendor_boot.img" --out "$W/vb" > "$W/vendor_boot.info"
gzip -dc "$W/vb/vendor_ramdisk" | (cd "$W/vb" && cpio -i --quiet --to-stdout fstab.exynos2100 2>/dev/null || true) > "$FF"
[ -s "$FF" ] || { gzip -dc "$W/vb/vendor_ramdisk" | (cd "$W/vb" && cpio -i --quiet --to-stdout ./fstab.exynos2100) > "$FF"; }
{ awk '$2 ~ /^\/(system|vendor|product|odm)$/' "$FF"; awk '!($2 ~ /^\/(system|vendor|product|odm)$/)' "$V/etc/fstab.exynos2100"; } > "$W/vendor/fstab.exynos2100"
owner() { debugfs -R "stat $1" "$STOCK/vendor.img" 2>/dev/null | awk '/^User:/{print $2,$4}'; }
label() { debugfs -R "ea_get $1 security.selinux" "$STOCK/vendor.img" 2>/dev/null | grep -oE 'object_r:[a-z0-9_]+' | cut -d: -f2; }
mode() { debugfs -R "stat $1" "$STOCK/vendor.img" 2>/dev/null | grep -oE 'Mode: +[0-9]+' | grep -oE '[0-7]{3}$'; }
same() { put "$1" "$2" $(owner "$2") "$(mode "$2")" "$(label "$2")"; }
# Some phones already have an f2fs /cache; accept both.
awk '{print} $2=="/cache" && $3=="ext4"{print $1"\t/cache\tf2fs\tnoatime,nosuid,nodev,discard\twait,check"}' "$W/vendor/fstab.exynos2100" > "$W/t"; mv "$W/t" "$W/vendor/fstab.exynos2100"
[ "$(awk '$2=="/cache"' "$W/vendor/fstab.exynos2100" | wc -l)" = 2 ]
same "$W/vendor/default.prop" /default.prop
same "$W/vendor/vendor_file_contexts" /etc/selinux/vendor_file_contexts
same "$W/vendor/vendor_property_contexts" /etc/selinux/vendor_property_contexts
same "$W/vendor/fstab.exynos2100" /etc/fstab.exynos2100
put "$W/vendor/ueventd.rc" /etc/ueventd.rc 0 0 644 vendor_configs_file
[ ! -s "$W/vendor-edit/libexynosdisplay.so" ] || same "$W/vendor-edit/libexynosdisplay.so" /lib64/libexynosdisplay.so
if [ -d "$W/vendor-edit/replace" ]; then (cd "$W/vendor-edit/replace" && find . -type f | cut -c2-) > "$W/vendor-edit/list"; while read -r f <&3; do same "$W/vendor-edit/replace$f" "$f"; echo "  * vendor$f"; done 3< "$W/vendor-edit/list"; fi
# Files of the series for the vendor image (series 17): first make room, then add
if [ -s "$W/vendor-edit/remove" ]; then while read -r f; do debugfs -w -R "rm /$f" "$VI" > /dev/null 2>&1; debugfs -R "stat /$f" "$VI" 2>&1 | grep -q "not found"; done < "$W/vendor-edit/remove"; fi
if [ -s "$W/vendor-edit/add" ]; then while read -r f <&3; do d=
    IFS=/ read -r -a parts <<< "$(dirname "$f")"; for q in "${parts[@]}"; do up=${d:-/}; d=$d/$q     # make the folders that are not there yet
    if debugfs -R "stat $d" "$VI" 2>&1 | grep -q "not found"; then printf 'u:object_r:vendor_configs_file:s0\0' > "$W/label"; printf '%s\n' "mkdir $d" "sif $d mode 040755" "sif $d gid $(debugfs -R "stat $up" "$VI" 2>/dev/null | awk '/^User:/{print $4}')" "ea_set -f $W/label $d security.selinux" | debugfs -w -f - "$VI" > "$W/debugfs.log" 2>&1; fi; done
    s=$W/vendor-edit/from/$f; [ -f "$s" ] || s=$DONOR/vendor/$f; q=$(cat "$W/vendor-edit/label/$f" 2>/dev/null) || q=vendor_configs_file; put "$s" "/$f" 0 0 644 "$q"; done 3< "$W/vendor-edit/add"; echo "$(wc -l < "$W/vendor-edit/add") files added"; fi
# Samsung's A17 rules for the same software codec service: the Android 11 ones kill it (SIGSYS) under the A17 libc.
for f in base ext; do f=samsung.software.media.c2-$f-policy; tr -d '\r' < "$DONOR/vendor/etc/seccomp_policy/$f" > "$W/vendor/$f"; same "$W/vendor/$f" "/etc/seccomp_policy/$f"; done
e2fsck -fn "$VI" > "$W/e2fsck.log" 2>&1 || { cat "$W/e2fsck.log"; exit 1; }

say "7. Boot images"
mkdir "$W/boot" "$W/boot/r"
unpack_bootimg --boot_img "$STOCK_BOOT/boot.img" --out "$W/boot" --format mkbootimg -0 > "$W/boot/args"
gzip -dc "$W/boot/ramdisk" > "$W/boot/r.cpio"; (cd "$W/boot/r" && cpio -id --quiet --no-absolute-filenames < ../r.cpio)
cp "$FF" "$W/boot/r/fstab.exynos2100"
mkbootfs "$W/boot/r" | gzip -n > "$W/boot/ramdisk"
cp "$KERNEL/Image" "$W/boot/kernel"
CMD=$(python3 -I "$P/tools/bin/unpack_bootimg" --boot_img "$STOCK_BOOT/boot.img" --out "$W/boot/x" | sed -n "s/^command line args: //p")
CMD=$(sed "s/androidboot\.selinux=permissive *//" <<< "$CMD")   # Samsung ships this flag; release init ignores it
[ "${6:-}" = --bootwatch ] && CMD="$CMD androidboot.init_fatal_reboot_target=recovery"
mapfile -d "" -t args < "$W/boot/args"
mkbootimg "${args[@]}" --cmdline "$CMD" --output "$OUT/images/boot.img"   # the last --cmdline wins
printf SEANDROIDENFORCE >> "$OUT/images/boot.img"
python3 -I "$HERE/sensorhub_suspend.py" "$KERNEL/vendor_boot.img" "$OUT/vb-sensorhub.img"   # the sensor chip keeps running in suspend
python3 -I "$HERE/wifi_powersave.py" "$OUT/vb-sensorhub.img" "$OUT/images/vendor_boot.img"; rm "$OUT/vb-sensorhub.img"   # the Wi-Fi chip goes back to power save
cp "$KERNEL/dtbo_p3s.img" "$OUT/images/dtbo.img"
[ "$(stat -c %s "$OUT/images/boot.img")" -le 67108864 ]

say "8. EROFS system and product"
mk() { mkfs.erofs -z lz4hc,9 -b 4096 -T 1640995200 --mount-point "$2" --fs-config-file "$4" --file-contexts "$5" "$OUT/images/$1.img" "$3" > "$W/mkfs-$1.log" 2>&1; }
mk system / "$W/system" "$W/fs_config-system" "$W/file_context-system" & a=$!
mk product product "${PRODUCT:-$DONOR/product}" "${PRODUCT_META:-$DONOR}/fs_config-product" "${PRODUCT_META:-$DONOR}/file_context-product" & b=$!
wait $a || { tail "$W/mkfs-system.log"; exit 1; }; wait $b || { tail "$W/mkfs-product.log"; exit 1; }
(cd "$OUT/images" && ls -l && sha256sum *.img > ../SHA256SUMS)
total=$(cd "$OUT/images" && stat -c %s system.img vendor.img product.img odm.img | paste -sd+ | bc)
say "Logical partitions: $total of 11739856896 bytes"; [ "$total" -le 11739856896 ]
say "Images built"
