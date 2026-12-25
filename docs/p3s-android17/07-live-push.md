# Testing changes without a build (test builds only)

Part of `--bootwatch`; leave it out of a release build.

    ADB=/path/to/adb scripts/p3s/live/live_push.sh push FILE /system/priv-app/X/X.apk   # active after a restart
    ... now FILE PATH    # active at once, for apps; Android itself needs a restart
    ... list | on | off | clear | rm PATH

## How it works

- Files go to an ext4 image, `/data/local/live/live.img` (6 GB, takes only the space used).
- `p3s-live.sh boot` runs in post-fs-data: existing files get a read-only bind mount (next to a writable APK Android wants to write
  compiled code, and fails), new files an overlay on their folder. Owner, mode and SELinux label are copied from the file replaced.
- The image has the label `vold_data_file`, which the policy already lets the kernel read. The script runs in the
  permissive test domain `p3s_bootwatch`; all other domains stay enforcing.
- The marker `/metadata/p3s/live-starting` is removed 30 s after a finished start. If it is still there at the next start,
  the live files are turned off (`on` turns them on again). A restart by hand within those 30 s does the same.
- Files are tied to `/system/etc/p3s-build`: after another build is installed they are off until `clear`.

## Not possible

boot, kernel, dtbo, init `.rc` files, SELinux policy, `build.prop`, APEX files and everything read before post-fs-data;
removing a file; new files directly in `/system` or in a folder that already has a mount. These still need a build.

## Tested on the phone, build 27, 2026-12-24

Started through a temporary KernelSU hook, not yet through init.rc: overlay APK, new file, `services.jar` (same content) and a
daemon (`wificond`, own domain kept) active after a restart, enforcing; a marker left behind turned everything off.
NOT TESTED: start from init.rc, a really broken file, a changed boot class path jar.

## Hidden mounts

The kernel hides mounts made by a process in KernelSU's domain (mount ids from 2000000000) from ordinary apps, uid 10000 and up; they then read the
original files while root and system processes see the new ones. On build 27 the script was started that way. It must be started in another domain:
`runcon u:r:su:s0 /system/bin/sh -c '... p3s-live.sh boot'`. From build 28 on init starts it itself, so this does not apply there.

Android remembers the processor type (ABI) of a package. Replacing a package without native libraries by one with them leaves it empty, and the libraries
are not found. Start once without the package and once with it.

## Compiled code of the system jars

Android (`odsign`, `odrefresh`) checks and compiles framework and `services.jar` BEFORE the live files are in place. Its result then does not match the live jars:
zygote says "dex file checksum ... does not match" and Android runs without compiled system code, slow and without any other sign. `p3s-live.sh done`
therefore compiles a second set after a start (`odrefresh --dalvik-cache=p3s-live`, 17 s) and `boot` uses it from the next start on, as long as its key (live
jars, build, ART version) is right. `p3s-live.sh art` does it at once. Check: `/proc/$(pidof system_server)/maps` must list `services.jar@classes.odex`.

The KernelSU app replaces `/data/adb/ksud` when it is opened, so nothing of ours may live there. The test phone starts the live files from `/data/adb/post-fs-data.d/p3s-live.sh`, with `/system/bin/runcon` (full path: scripts there run in KernelSU's busybox, whose own `runcon` swallows `-c`; that cost one start without live files, 2026-12-25).
