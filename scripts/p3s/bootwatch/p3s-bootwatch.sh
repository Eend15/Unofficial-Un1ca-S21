#!/system/bin/sh
# p3s test builds only: save boot logs and return to recovery when a boot fails.
# Runs before the APEXes are ready, so every tool goes through the bootstrap linker.
L=/system/bin/bootstrap/linker64
t() { $L /system/bin/toybox "$@"; }
prop() { $L /system/bin/toolbox getprop "$1"; }
M=/metadata/p3s; STATE=$M/attempt; LIMIT=600
case "$(t cat /proc/cmdline)" in *androidboot.mode=charger*) exit 0;; esac
t mkdir -p $M; t chmod 0700 $M
OUT=$M
say() { echo "p3s-bootwatch: $*" > /dev/kmsg; }
snap() { t dmesg > $OUT/dmesg.tmp 2>/dev/null && t mv $OUT/dmesg.tmp $OUT/dmesg.txt; t sync; }
to_recovery() {
    say "going to recovery: $1"; echo "$1" > $OUT/reason.txt
    echo 0 > $STATE; snap
    if [ "$OUT" != $M ]; then
        $L /system/bin/toolbox getprop > $OUT/props.txt 2>&1
        t ps -A -o PID,PPID,USER,STAT,NAME > $OUT/ps.txt 2>&1
        t cat /proc/mounts > $OUT/mounts.txt; t cp -r /data/tombstones $OUT/ 2>/dev/null
        $L /system/bin/logcat -b all -d -t 20000 > $OUT/logcat-final.txt 2>&1 &
        t sleep 5; t cp $M/dmesg-early.txt $OUT/ 2>/dev/null
    fi
    t sync
    $L /system/bin/toolbox setprop sys.powerctl reboot,recovery
    t sleep 60; say "clean reboot did not happen, forcing it"; echo 2 > $STATE; t sync
    echo b > /proc/sysrq-trigger
}
trap 'snap; exit 0' TERM

last=$(t cat $STATE 2>/dev/null); last=${last:-0}
# One interrupted start can be somebody using the buttons; two in a row are a failure.
[ "$last" -gt 0 ] && [ -f $M/dmesg.txt ] && t mv $M/dmesg.txt $M/dmesg-previous-boot.txt
[ "$last" -gt 1 ] && to_recovery "the last two starts stopped without finishing (see dmesg-previous-boot.txt or the newest boot folder)"
echo $((last+1)) > $STATE; t rm -f $M/dmesg.txt $M/dmesg-early.txt $M/reason.txt; t sync
say started

# Stage 1: only /metadata is available.
i=0
while [ $i -lt 240 ]; do
    snap
    case "$(t cat /proc/mounts)" in *" /cache "*) break;; esac
    t sleep 0.5; i=$((i+1))
done
case "$(t cat /proc/mounts)" in *" /cache "*)
    t cp $M/dmesg.txt $M/dmesg-early.txt
    n=$(t cat /cache/p3s/count 2>/dev/null); n=$(( ${n:-0} + 1 )); t mkdir -p /cache/p3s; echo $n > /cache/p3s/count
    t rm -rf /cache/p3s/boot-$((n-3)); OUT=/cache/p3s/boot-$n; t mkdir -p $OUT
    $L /system/bin/logcat -b all -v threadtime -f $OUT/logcat.txt -r 4096 -n 3 > /dev/null 2>&1 & LC=$!
    ;;
*) say "/cache is not mounted; keeping logs in /metadata";; esac

# Stage 2: wait for Android, a crash loop, or the time limit.
start=$(t cut -d. -f1 /proc/uptime); z= zn=0 s= sn=0
while :; do
    snap
    case "$(prop sys.boot.reason)" in *rescueparty*) to_recovery "Android restarted itself after repeated crashes: $(prop sys.boot.reason)";; esac
    if [ "$(prop sys.boot_completed)" = 1 ]; then
        echo 0 > $STATE; echo "boot completed" > $OUT/reason.txt; say "boot completed"
        j=0; while [ $j -lt 30 ]; do
            [ "$(prop init.svc.adbd)" = running ] || /system/bin/cmd settings put global adb_enabled 1 > /dev/null 2>&1
            t sleep 10; snap; j=$((j+1))
        done; [ -n "$LC" ] && kill $LC; t sync; exit 0
    fi
    # Logd is not running yet when logcat first starts; restart it if it left.
    if [ -n "$LC" ] && ! kill -0 $LC 2>/dev/null; then $L /system/bin/logcat -b all -v threadtime -f $OUT/logcat.txt -r 4096 -n 3 > /dev/null 2>&1 & LC=$!; fi
    p=$(prop init.svc_debug_pid.zygote); [ -n "$p" ] && [ "$p" != "$z" ] && { z=$p; zn=$((zn+1)); }
    p=$(prop init.svc_debug_pid.surfaceflinger); [ -n "$p" ] && [ "$p" != "$s" ] && { s=$p; sn=$((sn+1)); }
    [ $zn -gt 4 ] && to_recovery "zygote started $zn times"
    [ $sn -gt 5 ] && to_recovery "surfaceflinger started $sn times"
    now=$(t cut -d. -f1 /proc/uptime); [ $((now-start)) -gt $LIMIT ] && to_recovery "no boot after $LIMIT seconds"
    t sleep 2
done
