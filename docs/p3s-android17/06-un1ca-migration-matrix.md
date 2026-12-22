# UN1CA migration matrix for p3s / One UI 9

Order: hardware description first, then hardware blobs, then code patches, then features. Each patch is one file in
`scripts/p3s/series/` and is selected with `P3S_SERIES`. "Tested" means seen working on the phone.
PENDING = not evaluated on this donor yet; nothing is claimed about it.

| Patch | Original implementation | Android 17 status | One UI 9 status | p3s adaptation | Result |
|---|---|---|---|---|---|
| vndk | VNDK 30 from an A73 | ADAPTED | ADAPTED | own VNDK 30, in the barebones build | boots |
| vintf | complete replacement matrix (A16) | REPLACED | REPLACED | donor matrix plus vendor policy 30.0 | dialog gone |
| selinux | removes unsupported entries | ADAPTED | ADAPTED | mapping work in the barebones build | boots enforcing |
| dvfs | smali and asset replacement, written for another app version | ADAPTED | ADAPTED | plain S21 policy checked against the app; no smali | crash fixed; CPU policy name in ssrm.jar PENDING |
| tweaks: dex2oat64 property | vendor property | DIRECT | DIRECT | vendor default.prop | compilation works |
| __floating_feature | target features over donor features | ADAPTED | ADAPTED | series 01; 51 new features decided one by one | 120 Hz tested live |
| stock_blobs: feature files | match `com.sec.feature.*` | DIRECT | DIRECT | series 02 | see below |
| spen | S22 Ultra apps, S22 libandroid_runtime | INCOMPATIBLE (library) | ADAPTED | series 02; own S21 apps | pen sounds PENDING |
| product_feature: fingerprint | ultrasonic to optical only | PENDING | PENDING | opposite direction must be written | reader detected, still handled as optical |
| product_feature: display, resolution, audio, Wi-Fi, RIL | 60 smali patches | PENDING | PENDING | | |
| stock_blobs: audio effects, boot logo; camera, saiv, platform blobs | target libraries | PENDING | PENDING | | |
| platform chiclet kernel | downloads another kernel | INCOMPATIBLE | INCOMPATIBLE | project uses the Floppy kernel | not used |
| platform singlesim, edge_lighting, stock_props; target camera, raw_camera, variants | hex patches and properties | PENDING | PENDING | | |
| __props, _debloat, adb, bluetooth, ese, fmradio, fs, legacy, miscs, nfc, proca, rro, signature, uwb | see `unica/patches` | PENDING | PENDING | | |
| all 24 modules in `unica/mods` | see `unica/mods` | PENDING | PENDING | | |

## Reported problems, in progress

| Problem | Known so far | Next check on the phone |
|---|---|---|
| Resolution selector, DPI, quality, flicker | Donor `CoreRune` has every resolution switch off. UN1CA turns on two of them and also installs an Android 16 surfaceflinger, which cannot be used here. Stock density is 600 at WQHD | composer display modes; `wm size` and density with the donor surfaceflinger; screenshots and frame statistics |
| Full camera | 22 S21 camera-related libraries are absent from the donor; donor `portrait_data` models are for the Exynos 2400 NPU | test every lens and mode, read the errors, overlay libraries one group at a time |
| NPU wakelock | Driver takes one wakelock when the NPU powers up and releases it only when it is closed. Which process keeps it open is not known yet | `/sys/class/wakeup`, open files on the NPU device, screen-off test |

Build 09 (series 01 and 02): image checks 0 failures. First installation was incomplete: piece 20 of 106 failed its checksum and was
not written, and the phone was restarted anyway because a pipe hid the error. `push_image.sh` now retries and the caller stops on failure.
