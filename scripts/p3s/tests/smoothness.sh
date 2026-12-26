# TikTok style smoothness test: open, go home and swipe between apps, each step before the last animation has ended
L=com.sec.android.app.launcher; U=com.android.systemui
AP="com.android.settings/.Settings com.sec.android.app.clockpackage/.ClockPackage com.sec.android.gallery3d/com.samsung.android.gallery.app.activity.GalleryActivity com.sec.android.app.popupcalculator/.Calculator com.samsung.android.calendar/com.samsung.android.app.calendar.activity.MainActivity"
dumpsys window | grep -q isKeyguardShowing=false || { echo LOCKED; exit 1; }
open(){ am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -f 0x10200000 -n $1 > /dev/null 2>&1; }
home(){ input swipe 540 2392 540 1500 70; }
left(){ input swipe 250 2392 950 2392 80; }
right(){ input swipe 950 2392 250 2392 80; }
recents(){ input motionevent DOWN 540 2392; input motionevent MOVE 540 2100; input motionevent MOVE 540 1700; sleep 0.35; input motionevent UP 540 1700; }
rep(){ dumpsys gfxinfo $1 | awk -v n=$1 '/^Total frames rendered/{t=$4} /^Janky frames:/{j=$3" "$4} /^(50|90|95|99)th perc/{p=p" "$3} /^Number Missed Vsync/{v=$4} /^Number Slow UI/{s=$5} END{if(t)printf "%-34s frames %5s late %-14s p50/90/95/99%s missedvsync %s slowui %s\n",n,t,j,p,v,s}'; }
input keyevent HOME; sleep 1; for a in $AP; do open $a; sleep 1.5; done; input keyevent HOME; sleep 2     # everything in memory first
for r in 1 2 3; do
  for p in $L $U ${AP}; do dumpsys gfxinfo ${p%%/*} reset > /dev/null; done
  dumpsys SurfaceFlinger --timestats -clear -enable > /dev/null; t0=$(cut -d' ' -f1 /proc/uptime)
  for k in 1 2 3; do for a in $AP; do open $a; sleep 0.12; home; sleep 0.12; done
    left; sleep 0.1; left; sleep 0.1; right; sleep 0.1; left; sleep 0.1; home; sleep 0.1; recents; sleep 0.3; home; sleep 0.3; done
  sleep 1; echo "-- run $r, $(cut -d' ' -f1 /proc/uptime | awk -v a=$t0 '{print $1-a}') s"
  dumpsys SurfaceFlinger --timestats -dump > /data/local/tmp/ts.txt; dumpsys SurfaceFlinger --timestats -disable > /dev/null
  grep -m5 -E '^(totalFrames|missedFrames|clientCompositionFrames|displayOnTime) ' /data/local/tmp/ts.txt | tr '\n' ' '; echo
  for p in $L $U $AP; do rep ${p%%/*}; done
done; input keyevent HOME; rm -f /data/local/tmp/ts.txt; dumpsys window | grep mCurrentFocus; logcat -d -b crash -t 5 | cut -c1-120
