#!/system/bin/sh
# p3s test builds only: lay changed system files over the read-only partitions at every start.
# Never start "boot" from a KernelSU process: the kernel hides mounts made there from ordinary apps, which then read the old files.
# Files live in an ext4 image on /data: overlayfs refuses f2fs with casefold, and /data is nosuid, which blocks SELinux domains.
D=/data/local/live IMG=/data/local/live/live.img MNT=/mnt/p3s-live R=/mnt/p3s-live/root FLAG=/metadata/p3s/live-starting
say() { echo "p3s-live: $*"; echo "p3s-live: $*" > /dev/kmsg; }
die() { say "ERROR $*"; exit 1; }
# always work in the namespace that every app gets its mounts from
[ "$(readlink /proc/$$/ns/mnt)" = "$(readlink /proc/1/ns/mnt)" ] || exec nsenter -t 1 -m -- /system/bin/sh "$0" "$@"

umask 022
build() { cat /system/etc/p3s-build 2>/dev/null || getprop ro.build.date.utc; }
mounted() { grep -q " $1 " /proc/mounts; }
open_img() {
    mounted $MNT && return 0
    [ -f $IMG ] || return 1
    chmod 600 $IMG && chcon u:object_r:vold_data_file:s0 $IMG && mkdir -p $MNT || return 1
    # Do NOT use `mount -o loop`: at post-fs-data its auto-allocated device can be the one zram is taking
    # for its backing (seen as loop36 -> EXT4 "unable to read superblock"), so the mount dies before any
    # bind and no live files apply. Allocate an explicit free loop device and let `mount` itself be the
    # readability test; a device that fails (the colliding one) is left attached so the next `losetup -f`
    # skips it, and we try the next. losetup -j below detaches all of them (parked ones included) on failure.
    parked= n=0
    while [ $n -lt 8 ]; do
        n=$((n + 1)); dev=$(losetup -f 2>/dev/null) || break
        losetup "$dev" "$IMG" 2>/dev/null || { parked="$parked $dev"; continue; }
        if mount -t ext4 -o noatime "$dev" $MNT 2>/dev/null; then
            for p in $parked; do losetup -d "$p" 2>/dev/null; done; return 0
        fi
        parked="$parked $dev"
    done
    losetup -j $IMG | while IFS=: read -r l x; do losetup -d "$l"; done; return 1
}
# making the single files read-only makes the whole image read-only until the next start
writable() { open_img && mount -o remount,rw $MNT; }
create_img() {
    mkdir -p $D; chmod 700 $D; [ -f $IMG ] && return 0
    truncate -s 6G $IMG.new && mke2fs -q -t ext4 -m 0 $IMG.new > /dev/null && mv $IMG.new $IMG || die "cannot create $IMG"
    open_img && mkdir $R && chmod 700 $MNT && build > $MNT/build
}
like() { chown "$(stat -c %u:%g "$1")" "$2" && chmod "$(stat -c %a "$1")" "$2" && chcon "$(stat -c %C "$1")" "$2"; }
# Android remembers what it read from each app; make it read again when the set of files changed
refresh_cache() {
    [ "$(cat $D/applied 2>/dev/null)" = "$1" ] && return
    rm -rf /data/system/package_cache/*; echo "$1" > $D/applied
}
bind_one() {
    while mounted "$1"; do umount -l "$1" || return 1; done
    # read-only like the ROM: next to a writable APK Android wants to write its compiled code, and fails
    mount --bind "$R$1" "$1" && mount -o remount,bind,ro "$1"
}
apply() {
    n=0 bad=0; find $R -type f > $D/list
    # new files need an overlay on the nearest folder that exists; do those before the single files
    while read -r f; do f=${f#$R}; [ -e "$f" ] && continue
        d=${f%/*}; while [ ! -d "$d" ]; do d=${d%/*}; done
        if [ -z "$d" ] || mounted "$d" || ! mount -t overlay -o "ro,lowerdir=$R$d:$d" overlay "$d"; then say "cannot add $f"; bad=$((bad+1)); fi
    done < $D/list
    while read -r f; do f=${f#$R}
        [ -f "$f" ] && bind_one "$f" && n=$((n+1)) || { say "skipped $f"; bad=$((bad+1)); }
    done < $D/list
    say "$n files active, $bad problems"
}
# Android compiles its own jars before the live files are in place and then refuses the result, because the jars differ: everything in
# system_server would run uncompiled. So keep a second set, made from the live jars after a start and used from the next start on.
A=/data/misc/apexdata/com.android.art F=speed # like dalvik.vm.systemservercompilerfilter in the build (series 35)
art_key() { find $R/system/framework $R/system_ext/framework -name '*.jar' -exec sha256sum {} + 2>/dev/null | sort > $D/jars
    [ -s $D/jars ] && { cat $D/jars; echo $F; build; grep -F com.android.art /apex/apex-info-list.xml; } | sha256sum | cut -c1-64; }
art_use() { k=$(art_key); [ -n "$k" ] && [ "$(cat $A/p3s-live/key 2>/dev/null)" = "$k" ] && mount --bind $A/p3s-live $A/dalvik-cache && say "compiled code of the live files is used"; }
art_make() { k=$(art_key); [ -n "$k" ] || { rm -rf $A/p3s-live; return; }; [ "$(cat $A/p3s-live/key 2>/dev/null)" = "$k" ] && return
    mounted $A/dalvik-cache && umount -l $A/dalvik-cache; rm -rf $A/p3s-live; export $(tr '\0' '\n' < /proc/$(pidof zygote64)/environ | grep CLASSPATH= )
    /apex/com.android.art/bin/odrefresh --dalvik-cache=p3s-live --system-server-compiler-filter=$F --force-compile > /dev/null 2>&1; rc=$?
    [ $rc = 80 ] && [ -s $A/p3s-live/arm64/boot.oat ] && echo "$k" > $A/p3s-live/key || { rm -rf $A/p3s-live; say "ERROR compiling the live jars: $rc"; return; }
    say "live jars compiled, used from the next start"; }

case $1 in
boot)
    [ -f $IMG ] && ! mounted $MNT || exit 0
    if [ -e $FLAG ]; then echo "a start did not finish" > $D/off; rm $FLAG; say "the last start did not finish: live files are now off"; fi
    if [ -e $D/off ]; then refresh_cache off; say "off, using the files of the ROM"; exit 0; fi
    open_img || die "cannot open $IMG"
    if [ "$(cat $MNT/build)" != "$(build)" ]; then echo "other build" > $D/off; refresh_cache off; say "made for another build: off"; exit 0; fi
    mkdir -p /metadata/p3s; echo 1 > $FLAG; sync
    apply; art_use; refresh_cache "$(find $R -type f -exec stat -c '%n %s %Y' {} + | sort | sha256sum)" ;;
done) # the start succeeded
    [ -e $FLAG ] || exit 0; sleep "${P3S_WAIT:-30}"; rm -f $FLAG; sync; say "start finished, live files stay on"; art_make ;;
art) art_make ;; # compile the live system jars now
add) # add FILE TARGET [CONTEXT]; active after the next start, or at once with "now"
    i=$2 t=$3 n=$MNT/new; [ -f "$i" ] || die "no file $i"; case $t in /system/*|/system_ext/*|/product/*|/vendor/*|/odm/*) ;; *) die "not a system path: $t";; esac
    p=${t%/*}; q=$p; while [ ! -d "$q" ]; do q=${q%/*}; done
    [ "$(readlink -f "$q")" = "$q" ] || die "use the real path: $(readlink -f "$q")${p#$q}/${t##*/}"
    [ ! -L "$t" ] || die "use the real path: $(readlink -f "$t")"
    create_img; writable || die "cannot open $IMG"
    [ "$(cat $MNT/build)" = "$(build)" ] || die "the stored files are for another build: clear first"
    # same owner, mode and label as the folders and the file it replaces
    c=; IFS=/; for x in ${p#/}; do c=$c/$x; [ -d "$R$c" ] || mkdir "$R$c"; [ -d "$c" ] && l=$c; like "$l" "$R$c" || die "attributes of $c"; done; unset IFS
    cat "$i" > $n || die "write failed"
    if [ -f "$t" ]; then like "$t" $n; else chown 0:0 $n && chmod 644 $n && chcon "${4:-$(stat -c %C "$q")}" $n; fi || die "attributes"
    mv $n "$R$t"; sync; sha256sum < "$R$t" | cut -c1-64 ;;
now) open_img || die "nothing stored"; [ -f "$R$2" ] && [ -f "$2" ] || die "only a file that exists can be active at once"; bind_one "$2" && say "active: $2" ;;
rm) writable; [ -f "$R$2" ] || die "not stored: $2"; rm "$R$2"; sync; say "removed $2, active until the next start" ;;
on) rm -f $D/off $FLAG; say "on from the next start" ;;
off) mkdir -p $D; echo asked > $D/off; say "off from the next start" ;;
clear) writable && rm -rf "${R:?}" && mkdir $R && build > $MNT/build; rm -f $D/off $FLAG; sync; say "all stored files removed, active until the next start" ;;
list) [ -e $D/off ] && echo "OFF: $(cat $D/off)"; open_img || { echo "nothing stored"; exit 0; }
    find $R -type f | while read -r f; do f=${f#$R}; [ "$(stat -c %d:%i "$f" 2>/dev/null)" = "$(stat -c %d:%i "$R$f")" ] && s=active || s=waiting; echo "$s $f"; done ;;
*) echo "usage: p3s-live.sh boot|done|add|now|rm|on|off|clear|list|art"; exit 2 ;;
esac
