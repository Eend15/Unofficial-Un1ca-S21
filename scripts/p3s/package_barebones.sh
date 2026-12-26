#!/usr/bin/env bash
# Package verified barebones images as a recovery zip. Does not touch any device.
# usage: package_barebones.sh WORKSPACE BUILD_DIR LABEL
set -euo pipefail
P=$1 B=$2 LABEL=$3; export PATH=$P/tools/bin:$PATH
Z=$B/zip; OUT=$B/UN1CA_p3s_OneUI9_test_$LABEL.zip
[ ! -e "$OUT" ] || { echo "$OUT already exists"; exit 1; }
rm -rf "$Z"; M=$Z/META-INF/com/google/android; mkdir -p "$M"
cp "$P/rom/prebuilts/bootable/deprecated-ota/updater" "$M/update-binary"
parts="system vendor product odm"
{ echo remove_all_groups; echo "add_group group_basic 11739856896"
  for p in $parts; do echo "add $p group_basic"; done
  for p in $parts; do s=$(stat -c %s "$B/images/$p.img"); case $p in system) s=$((s + 536870912));; vendor) s=$((s + 67108864));; esac; echo "resize $p $s"; done; } > "$Z/dynamic_partitions_op_list" # spare room for later fixes
for p in $parts; do img2sdat -o "$Z" "$B/images/$p.img" > "$B/work/img2sdat-$p.log" 2>&1 & done; wait
for p in $parts; do [ -s "$Z/$p.transfer.list" ] && [ -e "$Z/$p.new.dat" ] || { echo "conversion failed: $p"; exit 1; }; done
cp "$B"/images/{boot,vendor_boot,dtbo}.img "$Z/"
{ cat <<'S'
ui_print("********************************************");
ui_print(" UN1CA - One UI 9 test build for p3s");
ui_print(" Test build: has root ADB for one PC. Not for daily use.");
ui_print("********************************************");
getprop("ro.boot.em.model") == "SM-G998B" || abort("E3004: This package is only for SM-G998B; this is \"" + getprop("ro.boot.em.model") + "\".");
getprop("ro.boot.bootloader") == "G998BXXSJHZC2" || abort("E3003: This package needs firmware G998BXXSJHZC2; found \"" + getprop("ro.boot.bootloader") + "\".");
assert(update_dynamic_partitions(package_extract_file("dynamic_partitions_op_list")));
S
for p in $parts; do echo "ui_print(\"Writing $p...\");"
    echo "block_image_update(map_partition(\"$p\"), package_extract_file(\"$p.transfer.list\"), \"$p.new.dat\", \"$p.patch.dat\") || abort(\"E2001: Failed to write $p.\");"; done
for b in dtbo vendor_boot boot; do echo "ui_print(\"Writing $b...\");"; echo "package_extract_file(\"$b.img\", \"/dev/block/by-name/$b\") || abort(\"E2002: Failed to write $b.\");"; done
echo 'ui_print("Done. Data was not wiped. Coming from another ROM: format data before the first boot.");'; } > "$M/updater-script"
(cd "$Z" && zip -q -1 -r "$OUT" META-INF dynamic_partitions_op_list ./*.img ./*.transfer.list ./*.patch.dat ./*.new.dat)
unzip -tq "$OUT"
for p in $parts; do cmp <(unzip -p "$OUT" "$p.new.dat") "$Z/$p.new.dat"; done
rm -rf "$Z"
(cd "$B" && sha256sum "$(basename "$OUT")" | tee "$(basename "$OUT").sha256"); ls -l "$OUT"
