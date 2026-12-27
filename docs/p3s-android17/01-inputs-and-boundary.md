# p3s / One UI 9: inputs and compatibility boundary

Status on 2026-12-22: **static analysis only. Nothing has been built, flashed or booted.**

## 1. Pinned inputs

| Input | Value | Check |
|---|---|---|
| Donor | SM-S721B/EUX `S721BXXSGEZK1`, `CP2A.260605.016`, SDK 37.0, One UI 9.0 (`90000`), patch 2026-11-05 | Extracted tree only; the Odin archives no longer exist locally. Backup compared file by file, 0 differences |
| Target | SM-G998B/AUT `G998BXXSJHZC2` (CP `HZA6`), Android 15, One UI 7.0, vendor SDK 30 | All 5 Odin files match their embedded MD5 |
| Kernel zip | `Floppy_v2.0.0-KSUNext-SUSFS-exynos2100-20261221-1348.zip` | MD5 `61cf4999b632284bf3452a45275bdf8b` matches the brief |
| Newer kernel zip | `Floppy_v2.0.0-KSUNext-SUSFS-exynos2100-20261222-1529.zip` | SHA-256 `8464f5a7faa503437840e7c466a1913394b5b3865e1b52e899e2fc24cb93b2a2`; used from 2026-12-25 |
| Kernel zip in use | `Floppy_v2.0.0-KSUNext-SUSFS-exynos2100-20261226-1953.zip` | SHA-256 `2dc3bd6dfbc4ba907f9b0a52a77921cfccd136e3fa3acddb571af96925482e18`; 5.10.276, commit 820a163c6d9a, KernelSU still 33767. In `kernel/floppy-20261226`, use that folder as KERNEL_DIR from 2026-12-27. dtbo, fstab and module list are the same as 20261222. The sensor hub suspend fix is in the kernel itself now, so vendor_boot is used unchanged. On the phone since 2026-12-27 (boot and vendor_boot flashed on build 29): starts in 85 s, Enforcing, no crashes, KernelSU 33767 accepts its app, Wi-Fi, Bluetooth, NFC, 4 cameras and 39 sensors present, camera opens. 8.5 minutes with the screen off: 94 % suspended, sensor chip not loaded again once. A whole night is not measured |
| Kernel source | `28caa52b29768ee1e6eb058f4fb91af0e076898a` | Checked out clean; `Image` reports 5.10.275, `g28caa52b2976`, clang 24.0.1 (17033917) |
| UN1CA | `sixteen` `0c2ea1d6` | No Android 17 branch upstream; already contains `target/p3s` and `platform/exynos2100` |
| MonsterROM | `seventeen` `9353588d` | SDK 37 on exynos2100, but with an SM-S942B (S26) donor and a 5.4 Floppy kernel |

**The donor is not shown to be QPR1.** Its build ID is the June `CP2A.260605.016` release and its SDK is 37.0.
A query for the newest S24 FE build returned nothing, so whether a QPR1 build exists is unknown.

Backup: `C:\Users\Admin\UN1CA-workspace\backup\p3s-port-inputs-20261222` (tar.zst, sha256 manifests, compare logs).

## 2. Boot blockers for the barebones build

Evidence is from the files. The predicted effect is inferred until it is tested on the phone.

| # | Finding | Predicted effect | Minimum adaptation |
|---|---|---|---|
| B1 | Vendor policy is version `30.0`. The donor ships mappings from `31.0` up only | init cannot combine platform and vendor policy | Port `30.0.cil` and compat files from HZC2 (`system` and `system_ext`), adapted to the Android 17 types. SELinux stays on |
| B2 | Vendor needs VNDK 30 (`ro.vndk.version=30`). The donor ships `vndk.v34` only | Vendor processes fail to link | Add `com.android.vndk.v30.apex` from HZC2 `system_ext` |
| B3 | Donor is 64-bit only: no 32-bit `linker`, no `app_process32`. Five vendor services are 32-bit: boringssl self-test, audio HAL, CAS, Widevine, OMX | Self-test can force a reboot; no audio, DRM or OMX | `ro.zygote=zygote64`, empty 32-bit ABI lists, and a private 32-bit runtime for the four HALs |
| B4 | Vendor has `/vendor/ueventd.rc`, not `/vendor/etc/ueventd.rc` | Wrong `/dev` permissions, so TEE and keymaster hang (seen on the 9810 port) | Install it at the new path with matching metadata |
| B5 | Vendor VINTF target level is 5. The donor's lowest framework matrix is 7 | VINTF check fails; HIDL HALs may be refused | Add a level 5 matrix. Do not raise the vendor's declared level |
| B6 | Vendor HALs are HIDL: keymaster 4.0, gatekeeper 1.0, composer 2.4, allocator/mapper 4.0, health 2.1, audio | Depends on what Android 17 still supports | Check each one; shim only where proven necessary |
| B7 | Stock Mali blob is `r38p0-01eac0`. The kernel image defaults to `mali.version=r38p1` | Possible GPU driver mismatch | Confirm FlopKernel's selection logic; use its `r38p0` module if required |

## 3. Kernel decisions

- **Keep `uname_bpf_spoof=0`.** The donor's `netd.o` has a bind program for 5.15+ that returns 3, and one for
  4.19 to 5.15 that returns 0 or 1. This commit has no bind-flag backport, so spoofing 5.15 would select the
  program its verifier should reject. The real 5.10 version selects the safe one.
- The donor's `netbpfload` contains "25Q4 requires 5.10" and "26Q3 requires 5.15". A later QPR donor may
  therefore need both the spoof and the backport. Recheck whenever the donor changes.
- MonsterROM's zygote capability shim is not needed: this kernel already defines `CAP_CHECKPOINT_RESTORE` (40).
- No kernel source change is justified so far.
- The Floppy fstab already accepts EROFS, ext4 and f2fs system images, without AVB. Its `/data` stays f2fs with FBE.
- `boot`, `vendor_boot`, DTBO and modules must always come from the same Floppy build.

## 4. MonsterROM changes relevant to first boot

| Change | Verdict |
|---|---|
| `ueventd.rc` relocation | Needed (B4) |
| 32-bit providers from SM-G990E | Candidate for B3; firmware is not available locally |
| Codec2 seccomp `mremap` rule | Candidate; add only if the codec service is seen crashing |
| netd bind-flag backport, 5.15 spoof | Not needed with this donor and the real 5.10 version |
| Zygote capability shim | Not needed on 5.10 |
| Unencrypted userdata | Rejected: weakens security and is not shown to be needed for boot |
| Always-permissive SELinux | Rejected as a fix; a permissive diagnostic boot would need separate approval |

## 5. Not done yet

- UN1CA patch migration matrix (deliberately after the barebones boot).
- The full MonsterROM comparison; only its exynos2100 work has been read.
- B1 to B7 implementation, the build, and all device tests.
