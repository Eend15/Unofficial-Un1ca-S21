# KernelSU Next app for the KernelSU in the Floppy kernel, installed at the first start (asked for by the owner)
# Official release v3.4.2; not in this repository: put it in $P/inputs/store. Its certificate is the one the kernel accepts.
F=$P/inputs/store/com.rifsxd.ksunext.apk; echo "774a5511f7034a4930e881114e202319cbdc34c5aaaa5c7c6b6d2902364e4c58  $F" | sha256sum -c --quiet
[ ! -e "$SYS/etc/unica" ]; mkdir "$SYS/etc/unica"; cp "$F" "$SYS/etc/unica/KernelSU-Next.apk"
cp "$HERE/ksu/unica-ksu.sh" "$SYS/bin/unica-ksu.sh"; cp "$HERE/ksu/unica-ksu.rc" "$SYS/etc/init/unica-ksu.rc"
chmod 755 "$SYS/etc/unica" "$SYS/bin/unica-ksu.sh"; chmod 644 "$SYS/etc/unica/KernelSU-Next.apk" "$SYS/etc/init/unica-ksu.rc"
meta system/etc/unica 0 0 755 system_file; meta system/etc/unica/KernelSU-Next.apk 0 0 644 system_file
meta system/bin/unica-ksu.sh 0 2000 755 system_file; meta system/etc/init/unica-ksu.rc 0 0 644 system_file
