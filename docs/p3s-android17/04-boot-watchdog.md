# Boot log collector and automatic return to recovery (test builds only)

Enabled with `build_barebones.sh ... --bootwatch`. It is debug tooling, not a UN1CA patch,
and must be left out of a release build.

## What it does

- `p3s-bootwatch.sh` starts in `early-init`, before the APEXes, through the bootstrap linker.
- It writes the kernel log to `/metadata/p3s` until `/cache` is mounted, then writes logcat,
  kernel log, properties, processes, mounts and tombstones to `/cache/p3s/boot-N`.
  At most 16 MB of logcat per boot; three boots are kept.
- It reboots to recovery when zygote has started 5 times, surfaceflinger 6 times, or
  Android has not finished booting after 600 seconds.
- If a boot ends without a verdict (kernel panic, watchdog reset), the next start sees the marker
  in `/metadata/p3s/attempt` and goes to recovery.
- `reboot_on_failure` actions in init.rc, apexd, netbpfload, netd and vold go to recovery, and
  `androidboot.init_fatal_reboot_target=recovery` does the same for fatal init errors.

## Security impact

One SELinux domain, `p3s_bootwatch`, is permissive. All other domains stay enforcing.
Logs can contain personal data; they stay on the phone until collected over USB.

## Other changes made at the same time

- vendor fstab: a second `/cache` entry for f2fs, because the test phone's cache is f2fs.
- boot image: Samsung's stock `androidboot.selinux=permissive` argument removed.
- package: 512 MiB spare room in system and 64 MiB in vendor for later live fixes.

## What it cannot catch

- A failure before `early-init`: bootloader refusal, kernel panic before init, first-stage mount or
  SELinux policy load failure. Init's own fatal handler covers some of these; otherwise the phone
  needs the key combination (Volume Up + Side key with USB connected).
- A kernel hang that no watchdog resets.

## Tools

- `collect_boot_logs.sh`: waits for recovery over adb and copies the logs to the PC. Reads only.
- `make_delta.py OLD NEW OUT NAME`: writes only changed blocks to a partition, refuses when the
  partition's current content is not OLD, and checks the result.

## Tested so far

Only a simulation with stubbed Android tools: normal boot, boot after recovery, dead previous boot,
zygote loop, hang, and hang without /cache. Not yet run on the phone.
