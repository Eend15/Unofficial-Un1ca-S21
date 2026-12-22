# First boot and known-good baseline (barebones 08, 2026-12-22)

Tag: `p3s-oneui9-barebones-boot`. No UN1CA or MonsterROM patch is included. Tested on one SM-G998B over USB.

| Item | Value |
|---|---|
| Donor | SM-S721B EUX, S721BXXSGEZK1, One UI 9.0, Android 17 |
| Vendor and stock parts | SM-G998B HZC2 |
| Kernel | flop_exynos2100_kernel-5.10 `28caa52b29768ee1e6eb058f4fb91af0e076898a`, unchanged |
| SELinux | enforcing |

## Changes since build 04, each found on the phone

| Symptom | Cause | Change |
|---|---|---|
| Health service crash loop, Android restarts | S24 FE thermal policy limits an NPU clock that is absent here | S21 Ultra policy, reduced to names this app version accepts; the app's own decoded defaults. `check_sdhms_policy.py` stops the build on an unknown name |
| Setup video freezes | Android 11 seccomp rules kill the software codec | Android 17 rules for the same service |
| "Internal problem with your device" | Android 17's matrix no longer lists vendor policy 30.0 | 30.0 listed; the matching mapping was already included |
| Apps never compiled | vendor image does not set `dalvik.vm.dex2oat64.enabled`; the donor has no `dex2oat32` | property set in the vendor image |
| Bluetooth does not turn on | VaultKeeper client only knows AIDL, vendor has HIDL 2.0; every key read waits until time-out | stock VaultKeeper and engmode clients; two links added to the Bluetooth APEX. Keys stay in VaultKeeper |

The Bluetooth and runtime APEXes are re-signed with the public test key.

## Test results

Checked by command: boot (43 s), no app crash or ANR in the first minute after boot, setup welcome screen (build 06), Wi-Fi scan,
Bluetooth on, app compilation, root ADB.
Present but not used in a real test: NFC, 4 cameras, 39 sensors, audio outputs, GNSS service, UWB, vibration.
**Not tested:** completing setup, camera pictures, sound, calls and mobile data (no SIM), fingerprint, S Pen, GPS fix, Bluetooth pairing,
video playback, sleep and battery use, 120 Hz, long-term stability.

Still missing in the Android 11 vendor (logged, no visible effect yet): AIDL rtts, hermes, sysinput, khdm, Bluetooth audio and
channel sounding services.

## Test-only parts, never for a release

Boot log collector and its permissive domain, `/adb_keys`, `ro.debuggable=1`, reboot targets changed to recovery.

## Updating the phone

`push_image.sh` sends only the 64 MiB pieces that differ and verifies the partition. Do not stream with `adb exec-in`: it lost the
last part of a 7 GB image (caught by the check before Android was started).
The boot watchdog now returns to recovery after two unfinished starts in a row, or at once on a crash loop.
