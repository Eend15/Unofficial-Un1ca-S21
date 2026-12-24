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
    # the kernel reads a loop image itself; the policy allows that for the label vold uses for its images
    chmod 600 $IMG && chcon u:object_r:vold_data_file:s0 $IMG && mkdir -p $MNT && mount -t ext4 -o loop,noatime $IMG $MNT && return 0
    losetup -j $IMG | while IFS=: read -r l x; do losetup -d "$l"; done; return 1
}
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
    mount --bind "$R$1" "$1"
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
case $1 in
boot)
    [ -f $IMG ] && ! mounted $MNT || exit 0
    if [ -e $FLAG ]; then echo "a start did not finish" > $D/off; rm $FLAG; say "the last start did not finish: live files are now off"; fi
    if [ -e $D/off ]; then refresh_cache off; say "off, using the files of the ROM"; exit 0; fi
    open_img || die "cannot open $IMG"
    if [ "$(cat $MNT/build)" != "$(build)" ]; then echo "other build" > $D/off; refresh_cache off; say "made for another build: off"; exit 0; fi
    mkdir -p /metadata/p3s; echo 1 > $FLAG; sync
    apply; refresh_cache "$(find $R -type f -exec stat -c '%n %s %Y' {} + | sort | sha256sum)" ;;
done) # the start succeeded
    [ -e $FLAG ] || exit 0; sleep "${P3S_WAIT:-30}"; rm -f $FLAG; sync; say "start finished, live files stay on" ;;
add) # add FILE TARGET [CONTEXT]; active after the next start, or at once with "now"
    i=$2 t=$3 n=$MNT/new; [ -f "$i" ] || die "no file $i"; case $t in /system/*|/system_ext/*|/product/*|/vendor/*|/odm/*) ;; *) die "not a system path: $t";; esac
    p=${t%/*}; q=$p; while [ ! -d "$q" ]; do q=${q%/*}; done
    [ "$(readlink -f "$q")" = "$q" ] || die "use the real path: $(readlink -f "$q")${p#$q}/${t##*/}"
    [ ! -L "$t" ] || die "use the real path: $(readlink -f "$t")"
    create_img; open_img || die "cannot open $IMG"
    [ "$(cat $MNT/build)" = "$(build)" ] || die "the stored files are for another build: clear first"
    # same owner, mode and label as the folders and the file it replaces
    c=; IFS=/; for x in ${p#/}; do c=$c/$x; [ -d "$R$c" ] || mkdir "$R$c"; [ -d "$c" ] && l=$c; like "$l" "$R$c" || die "attributes of $c"; done; unset IFS
    cat "$i" > $n || die "write failed"
    if [ -f "$t" ]; then like "$t" $n; else chown 0:0 $n && chmod 644 $n && chcon "${4:-$(stat -c %C "$q")}" $n; fi || die "attributes"
    mv $n "$R$t"; sync; sha256sum < "$R$t" | cut -c1-64 ;;
now) open_img || die "nothing stored"; [ -f "$R$2" ] && [ -f "$2" ] || die "only a file that exists can be active at once"; bind_one "$2" && say "active: $2" ;;
rm) open_img; [ -f "$R$2" ] || die "not stored: $2"; rm "$R$2"; sync; say "removed $2, active until the next start" ;;
on) rm -f $D/off $FLAG; say "on from the next start" ;;
off) mkdir -p $D; echo asked > $D/off; say "off from the next start" ;;
clear) open_img && rm -rf "${R:?}" && mkdir $R && build > $MNT/build; rm -f $D/off $FLAG; sync; say "all stored files removed, active until the next start" ;;
list) [ -e $D/off ] && echo "OFF: $(cat $D/off)"; open_img || { echo "nothing stored"; exit 0; }
    find $R -type f | while read -r f; do f=${f#$R}; [ "$(stat -c %d:%i "$f" 2>/dev/null)" = "$(stat -c %d:%i "$R$f")" ] && s=active || s=waiting; echo "$s $f"; done ;;
*) echo "usage: p3s-live.sh boot|done|add|now|rm|on|off|clear|list"; exit 2 ;;
esac
