# KernelSU Next app for the KernelSU in the Floppy kernel, installed at the first start (asked for by the owner)
# App and kernel must have the same interface version. Kernel and app both say "v3.4.2", but the kernel holds 33767 (interface 7) and the release
# v3.4.2 is 33355 (interface 5). So: the project's own build 33767, commit 637c18ba, "Build Manager CI" run 50348807581, artifact "manager".
# Not in this repository: put it in $P/inputs/store. Its certificate is the one the kernel accepts. Another kernel: look up its number first
# (KSU_VERSION_FALLBACK in drivers/ksunext/kernel/Kbuild, or "ksud debug info" on the phone).
F=$P/inputs/store/com.rifsxd.ksunext.apk; echo "9e362889d0f744af572d58d3fd83e940af82b02b8e4241130c26f05c41dff842  $F" | sha256sum -c --quiet
echo "11bb26cd9355986b2d3740ad41b3fd0c02ac1443766ed44448143cf46583b23a  $KERNEL/Image" | sha256sum -c --quiet || { echo "this app was chosen for kernel floppy-20261226"; exit 1; }
[ ! -e "$SYS/etc/unica" ]; mkdir "$SYS/etc/unica"; cp "$F" "$SYS/etc/unica/KernelSU-Next.apk"; echo 33767 > "$SYS/etc/unica/KernelSU-Next.version"
cp "$HERE/ksu/unica-ksu.sh" "$SYS/bin/unica-ksu.sh"; cp "$HERE/ksu/unica-ksu.rc" "$SYS/etc/init/unica-ksu.rc"
chmod 755 "$SYS/etc/unica" "$SYS/bin/unica-ksu.sh"; chmod 644 "$SYS/etc/unica/KernelSU-Next.apk" "$SYS/etc/unica/KernelSU-Next.version" "$SYS/etc/init/unica-ksu.rc"
meta system/etc/unica 0 0 755 system_file; for f in apk version; do meta system/etc/unica/KernelSU-Next.$f 0 0 644 system_file; done
meta system/bin/unica-ksu.sh 0 2000 755 system_file; meta system/etc/init/unica-ksu.rc 0 0 644 system_file
