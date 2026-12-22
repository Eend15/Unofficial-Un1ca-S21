# How MonsterROM boots Android 17 on Exynos 2100

Source review, 2026-12-22. Branches: `seventeen` (9353588d, has a p3s target) and
`seventeenQPR2` (newer, S21+ `t2s` only). Nothing was built, flashed or booted for this report.

## Is it proven to boot?

- `seventeen`: no recorded device boot. Its README says source checks do not establish a bootable ROM.
- `seventeenQPR2`: no written boot confirmation either. Its commits do describe runtime failures on the
  S21+ (for example SurfaceFlinger aborting on a shader warm-up), which suggests it reached the graphics stage.
- Nothing found shows a p3s boot. Treat every fix as a candidate, not as proven.

## Boot chain

| Stage | MonsterROM | Our donor and vendor | Decision |
|---|---|---|---|
| Kernel | `seventeen`: Floppy 5.4 with its own modules and Mali r54p3. QPR2: S21+ specific image | FlopKernel 5.10.275 | Keep ours; never mix kernel and modules |
| netbpfload/netd | Reports 5.15.206 to the loader and backports netd/BPF features | Really 5.10, which meets the 25Q4 minimum; the backports are absent | Keep the spoof off |
| fstab | Sets filesystem and `ro`; removes /data encryption | Floppy fstab accepts erofs/ext4/f2fs | Reuse the filesystem step; keep encryption |
| ueventd | Moves `/vendor/ueventd.rc` to `/vendor/etc/` | Same problem (B4) | Reuse |
| SELinux | Stock 30.0 mapping; `seventeen` adds large vendor patches and permissive mode | See test below (B1) | Reuse stock mapping; stay enforcing |
| ION label | Both branches add `/dev/ion` as `ion_device` | New blocker B8: stock labels it in the system policy; donor and p3s vendor do not. FlopKernel has `CONFIG_ION=y` | Reuse |
| VNDK | Target's v30 APEX, manifest changed to 30 | v30 is in stock system_ext (B2) | Reuse |
| 32-bit | S21 FE libraries, linker, and 32-bit parts added to runtime and i18n APEXes | Own p3s Android 15 firmware has a 32-bit set | Reuse method; try own firmware first (B3) |
| VINTF | QPR2 adds stock matrices 5 and 6 | Donor starts at 7; stock has both (B5) | Reuse |
| Keymaster, gatekeeper, composer, gralloc | Retains the old vendor HALs | Donor ships the client libraries (B6) | No patch at first |
| Zygote | 64-bit only; capability shim for old kernels | FlopKernel has the capability | `zygote64` only; no shim |
| Perfetto | Turns off the vsock relay | Kernel has no VSOCKETS; relay property not found in the two build.prop files checked | Only if traced fails |
| Codec2 | Allows an extra `mremap` flag | p3s vendor has the same old rule | Hold; not needed for first boot |

## Tests on our files

SELinux, compiled with the options init uses (`-m -M true -G -N -c 30`):

| Mapping | Result |
|---|---|
| Emptied 30.0 mapping | compiles, 1449512 bytes |
| Stock p3s 30.0 mapping | compiles, 1616311 bytes |
| Stock mapping + three MonsterROM system patches | compiles, 1629883 bytes |

Limits: the host `secilc` is too old for `nlmsg` rules and the `netlink_xperm` capability, so those lines were
removed from a temporary copy. `-N` skips neverallow checks. A successful compile does not prove there are no
runtime denials: even the emptied mapping compiles, though vendor rules then lose their link to platform types.
All four MonsterROM vendor policy patches fail to apply to the p3s HZC2 vendor.

FlopKernel ignores unknown SELinux extended permissions with a warning (`security/selinux/ss/services.c:981`).

## Not adopted

- Permissive SELinux, removal of /data encryption, 5.15 version reporting.
- Changed build and One UI version labels (`90500`, SDK 37.2): they misstate the base.
- Kernel images, framework edits, debloat, signing changes and feature mods.

## Barebones change list

1. Stock 30.0 mapping in system and system_ext.
2. VNDK v30 APEX and manifest version.
3. VINTF matrices 5 and 6.
4. `ueventd.rc` path and label.
5. 32-bit linker, libraries, self-test and runtime/i18n APEX additions.
6. `zygote64` and 64-bit ABI properties.
7. fstab filesystem types matching the built images.
8. `/dev/ion` label in the vendor file contexts.

## Open risks

- Android 15 32-bit libraries in an Android 17 runtime are untested. Fallback: SM-G990E Android 16 firmware
  (not downloaded).
- Rebuilt APEXes need a new payload key and container signature; acceptance by apexd is untested.
- Vendor Mali r38p0 against the kernel default r38p1.
- Keymaster 4.0 through the compatibility layer, needed for /data encryption, is untested.
