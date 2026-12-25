# Samsung's NPU runtime (EDEN) 1.6.24 from the SM-A266M (A266MUBSEDZL2) instead of 1.6.23. The new one also answers the AIDL interface that the
# A17 libraries in /system ask for; the Android 11 one only spoke HIDL. On the phone the camera frees
# the NPU wake lock 1 to 2 s after use, 9 of 9 times; 1.6.23 did the same in this test, so a leak in the old version was not reproduced.
# Not taken: libeden_wrapper.so and libeden_wrapper_sdk.so. Their C++ class has another layout, and the camera's own libsnap_vndk.so then crashes
# when the camera closes. The NPU firmware also stays this phone's own.
E=$P/rom/prebuilts/samsung/a26xxx/vendor; EV=$W/vendor-edit; EW=$W/eden; mkdir -p "$EV/replace/etc/vintf" "$EV/replace/etc/selinux" "$EV/from" "$EV/label" "$EW"; touch "$EV/add"
(cd "$E" && sha256sum --quiet -c "$HERE/eden/files.sha256"); cp -r "$E" "$EW/v"; chmod -R u+w "$EW/v"; EN=$EW/v
install -m 644 "$SYS/lib64/android.hardware.common-V2-ndk.so" "$EN/lib64/"; install -m 644 "$SYS/lib/android.hardware.common-V2-ndk.so" "$EN/lib/"
printf 'void abort(void){}' > "$EW/libc.c"; printf 'int __android_log_vprint(void){return 0;}' > "$EW/liblog.c"
for b in lib64:aarch64-linux-android30 lib:armv7a-linux-androideabi30; do l=${b%%:*} t=${b#*:}; mkdir "$EW/$l"
    for s in libc liblog; do clang --target=$t -ffreestanding -fPIC -c "$EW/$s.c" -o "$EW/$l/$s.o"; ld.lld -shared -soname $s.so -o "$EW/$l/$s.so" "$EW/$l/$s.o"; done
    clang --target=$t -Oz -ffreestanding -fPIC -fno-stack-protector -c "$HERE/eden/cxx.c" -o "$EW/$l/cxx.o"
    ld.lld -shared -soname libeden_cxx.so -z now -z relro -z max-page-size=4096 --hash-style=both --no-undefined -o "$EN/$l/libeden_cxx.so" "$EW/$l/cxx.o" "$EW/$l/libc.so" "$EW/$l/liblog.so"
    n=0; for f in "$EN/$l"/*.so; do nm -D --undefined-only "$f" | grep _ZNSt3__122__libcpp_verbose_abortEPKcz > /dev/null || continue; patchelf --add-needed libeden_cxx.so "$f"; n=$((n+1)); done; [ $n = 5 ]
done
# The service keeps the path of the old one: same start script, same SELinux domain
mv "$EN/bin/hw/vendor.samsung_slsi.hardware.eden_runtime_aidl-service" "$EN/bin/hw/vendor.samsung_slsi.hardware.eden_runtime@1.0-service"
(cd "$EN" && find . -type f -printf '%P\n' | LC_ALL=C sort) > "$EW/list"
while read -r f; do
    if [ -f "$TGT/vendor/$f" ]; then d=replace; else d=from; echo "$f" >> "$EV/add"; case $f in lib*) install -D /dev/null "$EV/label/$f"; echo same_process_hal_file > "$EV/label/$f";; esac; fi
    install -D -m 644 "$EN/$f" "$EV/$d/$f"
done < "$EW/list"
# Nothing answers the HIDL interface any more: a program that asks for it would wait forever
python3 -I - "$TGT/vendor/etc/vintf/manifest.xml" "$EV/replace/etc/vintf/manifest.xml" <<'PY'
import re, sys, xml.dom.minidom as m
t = open(sys.argv[1]).read()
n, c = re.subn(r'    <hal format="hidl">\s*<name>vendor\.samsung_slsi\.hardware\.eden_runtime</name>.*?</hal>\n', '', t, flags=re.S)
assert c == 1 and t.count('<hal ') - n.count('<hal ') == 1; m.parseString(n); open(sys.argv[2], 'w').write(n)
PY
S0=$TGT/vendor/etc/selinux
{ cat "$S0/vendor_sepolicy.cil"; cat "$HERE/eden/eden.cil"; } > "$EV/replace/etc/selinux/vendor_sepolicy.cil"
{ cat "$S0/vendor_service_contexts"; echo 'vendor.samsung_slsi.hardware.eden_runtime_aidl.IEdenruntime/default     u:object_r:hal_vendor_eden_runtime_service:s0'; } > "$EV/replace/etc/selinux/vendor_service_contexts"
echo "  * EDEN 1.6.24: $(wc -l < "$EW/list") files"
