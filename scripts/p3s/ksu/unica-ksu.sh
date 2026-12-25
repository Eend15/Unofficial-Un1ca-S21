#!/system/bin/sh
# Installs the KernelSU Next app that belongs to this ROM's kernel, once per ROM version, also over an older one.
# The kernel only accepts its manager from /data/app, so it cannot be a system app.
# Someone who removes the app later does not get it back, and a newer app stays.
F=${1:-/system/etc/unica/KernelSU-Next.apk} P=com.rifsxd.ksunext K=unica_ksu_app
V=$(cat "${F%.apk}.version") || exit 1
D=$(settings get global $K); [ "$D" = "$V" ] && exit 0
I=$(dumpsys package $P | sed -n 's/^ *versionCode=\([0-9]*\).*/\1/p' | head -1)
if [ "${I:-0}" -lt "$V" ] && { [ -n "$I" ] || [ "$D" = null ]; }; then
    r=$(pm install -r -S "$(stat -c %s "$F")" < "$F" 2>&1); log -t unica-ksu "$r"
    case $r in *Success*) ;; *) exit 1 ;; esac
fi
settings put global $K "$V"
