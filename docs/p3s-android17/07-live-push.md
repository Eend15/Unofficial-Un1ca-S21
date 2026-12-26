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

## After a framework change: compile the apps again

A changed `framework.jar` makes all compiled app code invalid (`dumpsys package dexopt`: status=verify, reason=vdex). Android repairs that only while charging and idle. On 2026-12-26 that job got one minute before the cable was pulled: 44 apps compiled, SystemUI and the keyboard not. After the restart run `cmd package compile -r bg-dexopt com.android.systemui`, then `cmd package compile -r bg-dexopt -a` (about 10 minutes at most, 90 MB), and restart once more so running apps load it. New builds do this at the first start (series 35).

Measured before and after, 1080p 120 Hz, three runs each (`scripts/p3s/tests`):

| | before | after |
|---|---|---|
| notification panel, late frames | 220 of 1843 (11.9 %) | 173 of 1852 (9.3 %) |
| fast app switching, SystemUI late frames | 48 of 4515 (1.1 %) | 35 of 4896 (0.7 %) |
| fast app switching, launcher late frames | 169 of 4541 (3.7 %) | 169 of 4609 (3.7 %), was compiled already |
| SystemUI own (private dirty) memory | 195 MB | 174 MB, but 98 MB more shared, reclaimable code pages |

Tried and rejected: a higher minimum processor load for the app in front (`top-app/cpu.uclamp.min` 0, 30, 50, three alternating runs each). Launcher late frames 2.7 %, 3.8 %, 5.1 %; the panel did not improve.

## The whole system service compiled (2026-12-26)

Samsung ships `services.jar` as speed-profile: 3.5 MB of code, without `startNewTransition` and `finishAllTransitions`. Those ran interpreted while holding the window manager lock, and SystemUI's animation thread waited for it 30 to 40 ms. Now compiled with `speed` (98 MB): live through `p3s-live.sh`, in builds through `dalvik.vm.systemservercompilerfilter` (series 35, not tried in a build yet). `tests/window_animations.sh`, four rounds each:

| | before | after |
|---|---|---|
| processor time of system_server per round | 10.3 s | 9.4 s |
| launcher late frames | 85 of 5508 (1.5 %) | 63 of 5405 (1.2 %) |
| SystemUI late frames | 50 of 8400 (0.6 %) | 34 of 8123 (0.4 %) |
| animation thread stuck 30 ms or longer | 6 times | 3 times |
| system_server memory (PSS) | 383 MB | 418 MB, the extra is reclaimable code |

The notification panel did not change (9.2 %). Frames of 65 to 400 ms in SystemUI come from switching the screen off and on again within a second: it then builds the always-on display and the lock screen at the same time (reproduced 3 of 3). Not caused by app switching, not solved.
