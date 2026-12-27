# Barebones build 02 (2026-12-22)

**Status: built and checked offline. Never flashed, never booted.** No boot tag exists yet.

## Inputs

- Donor software: SM-S721B `S721BXXSGEZK1` (Android 17, One UI 9)
- Hardware side: SM-G998B `G998BXXSJHZC2` (vendor, odm, boot ramdisk, 32-bit libraries, VNDK 30)
- Kernel: FlopKernel 5.10.275, commit `28caa52b2976`, from the author's zip; Image, vendor_boot and dtbo unmodified.
  That kernel includes KernelSU Next and SUSFS.

## Build

    scripts/p3s/build_barebones.sh WORKSPACE STOCK_IMAGES KERNEL_DIR STOCK_BOOT OUTPUT
    scripts/p3s/verify_images.sh   WORKSPACE OUTPUT STOCK_IMAGES KERNEL_DIR
    scripts/p3s/verify_labels.sh   WORKSPACE OUTPUT
    scripts/p3s/package_barebones.sh WORKSPACE OUTPUT LABEL

The UN1CA series to apply come from the `P3S_SERIES` environment variable (space-separated numbers, no default,
no auto-glob). Use the canonical full set in `06-un1ca-migration-matrix.md` — `P3S_SERIES="01 02 ... 45"` — which
includes the Spoof backing 44/45. A number left out is silently absent; renaming a series file does not change this.

Inputs are only read. No UN1CA or MonsterROM patch, debloat or tweak is applied. UN1CA's updater binary, tools and
AOSP test keys are used for packaging and signing.

## Every change

| Where | Change | Reason |
|---|---|---|
| system, system_ext | Stock 30.0 SELinux mapping; 8 type sets extended from the donor's 31.0 mapping | Donor starts at 31.0 |
| system_ext | VNDK 34 APEX replaced by the S21 Ultra's VNDK 30; manifest version 30 | Vendor needs VNDK 30 |
| system | VINTF matrices 5 and 6 | Vendor targets level 5 |
| system | Stock 32-bit libraries and linker | Donor has none |
| system | 32-bit bionic, linker and crash_dump added to the runtime APEX; test keys | Same |
| system/build.prop | 64-bit app ABI list | Vendor would advertise 32-bit apps |
| vendor | `ro.zygote=zygote64` | Donor has no 32-bit app runtime |
| vendor | Copy of `ueventd.rc` in `/vendor/etc` | Newer path |
| vendor | `/dev/ion` label | Missing in donor and vendor policy |
| vendor | Duplicate `init.svc.vendor.wvkprov_server_hal` commented out | Duplicates can break property loading |
| vendor, boot ramdisk | fstab logical partitions follow FlopKernel's fstab | EROFS system; stock table expects verified ext4 |

/data encryption settings in the vendor fstab are unchanged. SELinux is not made permissive.

## Results

- All checks in `verify_images.sh` passed. Every retained donor file has its original label, owner and mode.
- Images use 10324725760 of 11739856896 bytes in super.
- Runtime APEX: signature and hash tree verify; all donor 64-bit files are identical.

## Not covered by the checks

- The host SELinux compiler cannot read `nlmsg` rules or `netlink_xperm`; both were left out of the test only.
  Neverallow rules and runtime denials are not checked.
- `gpsd` needs a library from the tethering APEX, and `taadaemon` lacks one OpenSSL symbol. Neither was compared
  with stock 64-bit libraries.
- Four 32-bit camera and face libraries need 32-bit ICU, which is not included.
- Donor overlays and feature settings still describe the S24 FE. Expect wrong display, camera, fingerprint
  and sound behaviour.
- Whether the bootloader, apexd, keymaster and Mali driver accept this combination is only known after a boot.

## Installing (needs the owner's decision)

Requires an unlocked SM-G998B on bootloader `G998BXXSJHZC2` and a working p3s custom recovery. The zip refuses any
other model or bootloader. It replaces system, vendor, product, odm, boot, vendor_boot and dtbo.

1. Back up all personal data and, in recovery, EFS, boot, vendor_boot and dtbo. Keep the backup off the phone.
2. Have the full HZC2 Odin firmware ready on the PC.
3. Install the zip, then format data. **This erases everything on the phone's internal storage.**
4. Reboot and wait up to 15 minutes.

## If it does not boot

1. Return to recovery and save `/sys/fs/pstore/*`, `/proc/last_kmsg` (if present) and `/data/tombstones` (if readable)
   before trying again. Note where it stopped: Samsung logo, boot animation or reboot loop.
2. To go back, restore the backup or flash the full HZC2 firmware with Odin. Stock firmware also replaces the
   custom recovery.
