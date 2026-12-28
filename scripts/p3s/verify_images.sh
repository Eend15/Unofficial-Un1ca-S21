#!/usr/bin/env bash
# Offline checks on finished images. Extracts them again and tests the result, not the inputs.
# usage: verify_images.sh WORKSPACE BUILD_DIR STOCK_IMAGES KERNEL_DIR
set -uo pipefail
P=$1 B=$2 STOCK=$3 KERNEL=$4; HERE=$(cd "$(dirname "$0")" && pwd)
D=$P/firmware/SM-S721B_EUX T=$P/firmware/SM-G998B_AUT_HZC2; export PATH=$P/tools/bin:$PATH:/usr/sbin
C=$B/check; rm -rf "$C"; mkdir -p "$C/v" "$C/t30" "$C/rt" "$C/i18n"; fails=0
ok() { echo "PASS  $*"; }; bad() { echo "FAIL  $*"; fails=$((fails+1)); }
t() { local n=$1; shift; if "$@" > "$C/last.log" 2>&1; then ok "$n"; else bad "$n"; head -5 "$C/last.log"; fi; }
(cd "$B/images" && sha256sum -c --quiet ../SHA256SUMS) && ok "checksums" || bad "checksums"
fsck.erofs "$B/images/product.img" > "$C/p.log" 2>&1 & a=$!
fsck.erofs --extract="$C/s" --no-preserve "$B/images/system.img" > "$C/s.log" 2>&1 & b=$!
debugfs -R "rdump / $C/v" "$B/images/vendor.img" > /dev/null 2>&1 & c=$!
wait $a && ok "product filesystem" || { bad "product filesystem"; tail -3 "$C/p.log"; }
wait $b && ok "system filesystem" || { bad "system filesystem"; tail -3 "$C/s.log"; }
wait $c; t "vendor filesystem" e2fsck -fn "$B/images/vendor.img"; t "odm filesystem" e2fsck -fn "$B/images/odm.img"
S=$C/s/system
echo "--- changes against the donor system"
diff -rq --no-dereference "$D/system" "$C/s" | grep -v 'File .* is a' > "$C/system.diff"; sed "s#$D/system#donor#; s#$C/s#build#" "$C/system.diff" | head -40
echo "--- changes against the stock vendor"
diff -rq --no-dereference "$T/vendor" "$C/v" | grep -v 'File .* is a' > "$C/vendor.diff"; sed "s#$T/vendor#stock#; s#$C/v#build#" "$C/vendor.diff"
echo "--- labels and ownership"
lab() { dump.erofs --path="$1" "$B/images/system.img" 2>/dev/null | grep -E 'Uid|Access' | tr -s ' \n' ' '; echo; }
for f in /system/bin/init /system/bin/linker /system/bin/bootstrap/linker /system/lib/libc++.so /system/lib/bootstrap/libc.so /system/apex/com.android.runtime.apex; do echo "$f $(lab $f)"; done
for f in /etc/seccomp_policy/samsung.software.media.c2-base-policy /etc/seccomp_policy/samsung.software.media.c2-ext-policy /default.prop /etc/ueventd.rc /etc/fstab.exynos2100 /etc/selinux/vendor_file_contexts /etc/selinux/vendor_property_contexts; do
    n=$(debugfs -R "ea_get $f security.selinux" "$B/images/vendor.img" 2>/dev/null); o=$(debugfs -R "ea_get $f security.selinux" "$STOCK/vendor.img" 2>/dev/null)
    m=$(debugfs -R "stat $f" "$B/images/vendor.img" 2>/dev/null | grep -E 'Mode|User' | tr -s ' \n' ' ' | grep -oE 'Mode: [0-7]+|User: [0-9]+|Group: [0-9]+' | tr '\n' ' ')
    if [ "$n" = "$o" ] || [ $f = /etc/ueventd.rc ]; then ok "$f $m$n"; else bad "$f label: $n / stock $o"; fi; done
echo "--- SELinux and libraries"
unzip -qo "$S/system_ext/apex/com.android.vndk.v30.apex" apex_payload.img -d "$C/t30/z"; debugfs -R "rdump / $C/t30" "$C/t30/z/apex_payload.img" 2>/dev/null
unzip -qo "$S/apex/com.android.runtime.apex" apex_payload.img -d "$C/rt/z"; debugfs -R "rdump / $C/rt" "$C/rt/z/apex_payload.img" 2>/dev/null
unzip -qo "$S/apex/com.android.i18n.apex" apex_payload.img -d "$C/i18n/z"; debugfs -R "rdump / $C/i18n" "$C/i18n/z/apex_payload.img" 2>/dev/null
t "runtime APEX signature" avbtool verify_image --image "$C/rt/z/apex_payload.img"
python3 -I "$HERE/check_elf.py" 64 "$C/v" "$S/lib64" "$C/t30/lib64" "$C/rt/lib64" "$C/i18n/lib64" > "$C/elf64.log" & a=$!
python3 -I "$HERE/check_elf.py" 32 "$C/v" "$S/lib" "$C/t30/lib" "$C/rt/lib" > "$C/elf32.log" & b=$!
python3 -I "$HERE/check_contexts.py" "$S" "$D/product" "$C/v" "$T/odm" "$C/policy" > "$C/contexts.log" & c=$!
wait $c && ok "SELinux context files" || bad "SELinux context files"; cat "$C/contexts.log"
E=$S/system_ext/etc/selinux N=$C/v/etc/selinux
args=("$C/policy/plat_sepolicy.cil" -m -M true -G -N -c 30 "$S/etc/selinux/mapping/30.0.cil" "$S/etc/selinux/mapping/30.0.compat.cil" "$C/policy/system_ext_sepolicy.cil" "$E/mapping/30.0.cil" "$E/mapping/30.0.compat.cil")
[ -s "$D/product/etc/selinux/product_sepolicy.cil" ] && args+=("$D/product/etc/selinux/product_sepolicy.cil")
args+=("$N/plat_pub_versioned.cil" "$N/vendor_sepolicy.cil"); [ -s "$T/odm/etc/selinux/odm_sepolicy.cil" ] && args+=("$T/odm/etc/selinux/odm_sepolicy.cil")
t "SELinux policy compiles (host compiler limits apply)" secilc "${args[@]}" -o "$C/policy.bin" -f /dev/null
wait $a; wait $b; cat "$C/elf64.log" "$C/elf32.log" | cut -c1-150
grep -hE '^(LIB|SYM) /bin' "$C"/elf*.log | grep -vE 'gpsd|taadaemon' && bad "a vendor program has unresolved links" || ok "all vendor programs except gpsd and taadaemon resolve"
echo "--- boot images"
mkdir "$C/b"; unpack_bootimg --boot_img "$B/images/boot.img" --out "$C/b" > "$C/boot.info" 2>&1; grep -E 'version|cmdline|patch' "$C/boot.info"
grep "command line" "$C/boot.info"; grep -q "selinux=permissive" "$C/boot.info" && bad "boot image asks for permissive SELinux" || ok "boot image does not ask for permissive SELinux"
cmp "$C/b/kernel" "$KERNEL/Image" && ok "kernel is FlopKernel's Image" || bad "kernel"
strings "$C/b/kernel" | grep -m1 'Linux version'
python3 -I "$HERE/sensorhub_suspend.py" "$KERNEL/vendor_boot.img" "$C/vb-sensorhub.img" > /dev/null && python3 -I "$HERE/wifi_powersave.py" "$C/vb-sensorhub.img" "$C/vb-expected.img" > /dev/null && cmp "$B/images/vendor_boot.img" "$C/vb-expected.img" && cmp "$B/images/dtbo.img" "$KERNEL/dtbo_p3s.img" && ok "vendor_boot is the kernel's own with the sensor hub and Wi-Fi power save fixes, dtbo unchanged"
gzip -dc "$C/b/ramdisk" | cpio -tv --quiet | head -20
for i in boot:67108864 vendor_boot:67108864 dtbo:8388608; do s=$(stat -c %s "$B/images/${i%:*}.img"); [ $s -le ${i#*:} ] && ok "${i%:*} fits ($s)" || bad "${i%:*} too large"; done
s=$(cd "$B/images"; stat -c %s system.img vendor.img product.img odm.img | paste -sd+ | bc); [ $s -le 11739856896 ] && ok "super fits ($s)" || bad "super too large"
echo "failures: $fails"; [ $fails = 0 ]
