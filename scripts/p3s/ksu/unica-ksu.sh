#!/system/bin/sh
# Installs the KernelSU Next app once. The kernel only accepts its manager from /data/app, so it cannot be a system app.
# Someone who removes the app later does not get it back at the next start.
F=${1:-/system/etc/unica/KernelSU-Next.apk} P=com.rifsxd.ksunext K=unica_ksu_app
[ "$(settings get global $K)" = 1 ] && exit 0
if ! pm path $P > /dev/null 2>&1; then
    r=$(pm install -S "$(stat -c %s "$F")" < "$F" 2>&1); log -t unica-ksu "$r"
    case $r in *Success*) ;; *) exit 1 ;; esac
fi
settings put global $K 1
