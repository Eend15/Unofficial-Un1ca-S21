# how long window animations wait for system_server during fast switching
AP="com.android.settings/.Settings com.sec.android.app.clockpackage/.ClockPackage com.sec.android.gallery3d/com.samsung.android.gallery.app.activity.GalleryActivity com.sec.android.app.popupcalculator/.Calculator com.samsung.android.calendar/com.samsung.android.app.calendar.activity.MainActivity"
dumpsys window 2>/dev/null | grep -q isKeyguardShowing=false || { echo LOCKED; exit 1; }
open(){ am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -f 0x10200000 -n $1 > /dev/null 2>&1; }
home(){ input swipe 540 2392 540 1500 70; }
round(){ for k in 1 2 3; do for a in $AP; do open $a; sleep $1; home; sleep $1; done; done; }
P=$(pidof com.android.systemui); round 0.3
st(){ dumpsys gfxinfo $1 | awk '/^Total frames rendered/{t=$4} /^Janky frames:/{j=$3} /^(95|99)th perc/{p=p" "$3} END{printf "%s/%s p95/99%s",j,t,p}'; }
for i in 1 2 3 4; do T=$(date '+%m-%d %H:%M:%S.000'); for q in com.sec.android.app.launcher com.android.systemui; do dumpsys gfxinfo $q reset > /dev/null; done
c0=$(awk '{print $14+$15}' /proc/$(pidof system_server)/stat); round 0.12; round 0.3; c1=$(awk '{print $14+$15}' /proc/$(pidof system_server)/stat); sleep 1
logcat -d -v time --pid=$P -T "$T" | grep 'Slow dispatch took.*wmshell.main' | sed 's/.*took \([0-9]*\)ms.*/\1/' | awk '{n++;s+=$1;if($1>m)m=$1} END{printf "slow shell tasks %d total %d ms max %d ms",n,s,m}'
echo " | system_server cpu $(( (c1-c0)*10 )) ms | launcher $(st com.sec.android.app.launcher) | systemui $(st com.android.systemui)"; done; input keyevent HOME
cat /sys/class/thermal/thermal_zone0/temp; dumpsys meminfo system_server 2>/dev/null | grep -E 'TOTAL PSS|\.oat mmap|\.dex mmap|Dalvik Other'
