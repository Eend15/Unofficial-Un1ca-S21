# notification panel and quick settings, without unlocking
P=com.android.systemui
dumpsys power | grep -q 'mWakefulness=Awake' || input keyevent WAKEUP; sleep 3
one(){ cmd statusbar expand-notifications; sleep 1.2; cmd statusbar expand-settings; sleep 1.2; cmd statusbar collapse; sleep 1.2; }
one; for r in 1 2 3; do dumpsys gfxinfo $P reset > /dev/null; for i in 1 2 3 4; do one; done
dumpsys gfxinfo $P | grep -E "Total frames|Janky frames:|^(50|90|95|99)th percentile|Number Slow UI|deadline missed:" | sort -u | tr '\n' ';'; echo; done
dumpsys power | grep -m1 mWakefulness=; cat /sys/class/thermal/thermal_zone0/temp
dumpsys meminfo $P | grep -E 'TOTAL PSS|Dalvik Heap|\.dex mmap|\.oat mmap|Dalvik Other|Native Heap'
