# UN1CA migration matrix for p3s / One UI 9

Order: hardware description first, then hardware blobs, then code patches, then features. Each patch is one file in
`scripts/p3s/series/` and is selected with `P3S_SERIES`. "Tested" means seen working on the phone.
PENDING = not evaluated on this donor yet; nothing is claimed about it.

| Patch | Original implementation | Android 17 status | One UI 9 status | p3s adaptation | Result |
|---|---|---|---|---|---|
| vndk | VNDK 30 from an A73 | ADAPTED | ADAPTED | own VNDK 30, in the barebones build | boots |
| vintf | complete replacement matrix (A16) | REPLACED | REPLACED | donor matrix plus vendor policy 30.0 | dialog gone |
| selinux | removes unsupported entries | ADAPTED | ADAPTED | mapping work in the barebones build | boots enforcing |
| dvfs | smali and asset replacement, written for another app version | ADAPTED | ADAPTED | plain S21 thermal policy (barebones); series 07 selects Samsung's own Exynos 2100 touch policy, still present in the donor app | crash fixed; series 07 runs in build 11 without a crash, effect not measured |
| tweaks: dex2oat64 property | vendor property | DIRECT | DIRECT | vendor default.prop | compilation works |
| __floating_feature | target features over donor features | ADAPTED | ADAPTED | series 01; 51 new features decided one by one | 120 Hz tested live |
| stock_blobs: feature files | match `com.sec.feature.*` | DIRECT | DIRECT | series 02 | see below |
| spen | S22 Ultra apps, S22 libandroid_runtime | INCOMPATIBLE (library) | ADAPTED | series 02; own S21 apps | pen sounds left out: no program or library in system or vendor refers to them; apps not searched; pen itself not tested |
| product_feature: fingerprint | ultrasonic to optical only | REIMPLEMENTED | REIMPLEMENTED | series 06: framework, services, SystemUI, BiometricSetting back to ultrasonic | `dumpsys fingerprint`: type 2 (ultrasonic, under display); enrolling a finger NOT TESTED |
| product_feature: resolution | Android 16 surfaceflinger and bootanimation, framework, gamemanager, Settings and SystemUI smali | REPLACED | REIMPLEMENTED | series 05: three switches of the donor's own multi resolution code, selector restored in Settings, zoom follows the resolution | live: panel 1440x3200/1080x2400/720x1600, 600/450/300 dpi, zoom 680/510/340 |
| product_feature: display | constants in framework, services, gamemanager, Settings, SettingsProvider, SystemUI | ADAPTED | ADAPTED | series 10: mDNIe functions 65303, refresh rate type 3, rates 60/48/96/120, limits 41 and 40; all read from stock HZC2. secinputdev-service no longer uses the constant | PASS build 13: switches to 60 Hz at brightness 68, stays at 120 Hz at 40 (limit 41 active); three resolutions, 0 display errors, 0 crashes. dumpsys has separate fixed texts, corrected in build 14: all ten values equal stock |
| product_feature: Wi-Fi | thresholds, 6 GHz, back-off | ADAPTED | ADAPTED | series 13: thresholds 150/100/50 and no 6 GHz hotspot, as in stock HZC2; 6 GHz client and back-off already equal stock | build 14: Wi-Fi on, 18 networks found, Wi-Fi and hotspot pages open, 0 crashes; speed and connecting NOT TESTED |
| product_feature: SIM tray | TelephonyFeatures.isOneTray | ADAPTED | ADAPTED | series 13: tray for two SIM cards, as in stock | build 14 boots, phone service runs; NOT TESTED with a SIM card |
| product_feature: RIL_FEATURES | embms_expway, satellite_carrier | REPLACED | REPLACED | not needed: no Android 17 telephony code found that asks for these names | SIM not tested |
| product_feature: audio | recordalive, ACH ringtone, virtual vibration | ADAPTED | ADAPTED | series 19: recordalive version of stock, virtual vibration sound hidden; ACH already equals stock | Sound page opens in build 19; sound quality not tested |
| product_feature: API level | shipping level checks | ADAPTED | ADAPTED | series 19: services and esecomm use this vendor's level 30 | tested: log shows level 30, RealTimeTokenService skipped |
| camera (target, platform, blobs) | hex-patched S21 libraries, complete Android 16 camera-feature.xml, model name edits in vendor libraries | ADAPTED | ADAPTED | series 03: 11 own libraries added, 16 replaced, 3 donor blur libraries moved out so the vendor's own one is used, own portrait models, merged option file, codec node v2; the vendor edits are not needed (`ro.boot.em.model`) | saved on the phone: 0.6x/1x/3x/10x, front, 108 MP (12000x9000), Pro, night, food, rear and front portrait, video, slow motion, portrait video, Single Take. Video files checked for size and rate: 720p30, 1080p30, 1080p60, 2160p30, 2160p60, 4320p24; hyperlapse and super slow-mo saved. NOT TESTED: blur on a real subject, panorama, recording in Pro video and Director's View, picture quality |
| stock_blobs: audio effects | target libraries | DIRECT | DIRECT | series 12: SoundBooster 1050 and SoundAlive 500, matching the vendor's SoundBoosterParam.txt | live: video plays with sound output running, no crash; how it sounds NOT JUDGED |
| stock_blobs: boot logo, SohService, DK and UCM libraries, GPU driver apps, Hotword, permissions | target files | ADAPTED | ADAPTED | series 18; alsa.conf left out: nothing in system or vendor refers to it | build 19: battery service runs without a crash; boot logo and key attestation not checked |
| saiv | photo and vision models | ADAPTED | ADAPTED | series 17: IQA, FiQA and moire detection for MIDAS, two Photo Editor eraser models; old tagger model V701 removed; FACERESTORATION taken out of the feature list (no model for this chip). Donor /system/saiv kept. The donor's ENNC/NNC models are for its own NPU and are not used | build 18: files, labels and rights right; editor, reflection removal, camera and gallery work, no crash. NOT SEEN IN USE: the new models themselves (the object eraser is behind Photo assist, which asks the user to accept the Galaxy AI terms). KNOWN LIMIT: pet detection in the editor finds no model (one "Open Failed" in the log, no crash); document scan clean-up models are for the donor's chip too, not tested |
| rro | complete copy of the target's overlay | ADAPTED | ADAPTED | series 09: 48 values from this phone's own product image (3 no longer exist in Android 17), 2 donor software values kept, donor panel values dropped; SystemUI overlay too | PASS build 13: values active (maximum 561, corners 38 dp), equal to stock |
| platform chiclet kernel | downloads another kernel | INCOMPATIBLE | INCOMPATIBLE | project uses the Floppy kernel | not used |
| target raw_camera | two byte changes in the camera library | DIRECT | DIRECT | series 18, own HZC2 library | RAW sizes listed on cameras 20, 21, 23, 3 and 4 too, but the RAW capability flag of those cameras did not change; photo works; no RAW photo taken |
| platform edge_lighting, stock_props | two properties | DIRECT | DIRECT | series 21; ro.factory.model is the real model | build 21: both set, starts, no crash; photo and video work; the edge lighting effect itself not checked |
| platform singlesim; target variants | SIM slot patch; SM-G998N files | INCOMPATIBLE | INCOMPATIBLE | not for this phone: SM-G998B with two SIM slots | |
| signature | public AOSP platform key accepted through smali | REPLACED (certificate step moved) | REIMPLEMENTED | series 04: one call after `collectCertificatesLI`; private key made on the build PC, never committed | live: re-signed Settings and SystemUI keep the system uid |
| nfc, ese, uwb | S21 libraries and configs, or smali to switch parts off | not needed | not needed | none: donor services speak to this vendor | NFC on, secure element eSE1 connected, UWB feature present; payments and tags NOT TESTED |
| _debloat: apps | removes apps, reports and installers | ADAPTED | ADAPTED | series 15: 1.8 GB less. No app installs itself after the first Wi-Fi connection any more: OMCAgent5, PlayAutoInstallConfig, MAPSAgent, AppUpdateCenter and Meta's installer are gone. Kept on purpose: see the file | build 17: 28 apps gone, main apps and Settings open, no crash. NOT TESTED: a first Wi-Fi connection after a clean installation; apps on the phone's own /prism partition (SwiftKey) are not part of this ROM |
| nfc | chip configuration, antenna position | ADAPTED | ADAPTED | series 16: stock libnfc-nci.conf (the donor's is for another chip), antenna position 1 and its picture in Settings | build 17: the NFC page crashed before and opens now; NFC goes off and on. NOT TESTED: reading a tag, paying |
| _debloat: dexpreopt | removes all precompiled code and the boot profile | ADAPTED | ADAPTED | with series 06; the boot profile is kept, only its dex checksums change | |
| (not in UN1CA) 32-bit libbinder | UN1CA donors still ship 32-bit libraries | needed | needed | series 08: 13 service manager command numbers follow Android 17; read from both libraries at build time | live: camera locked up after every recording, now 3 of 3 recordings without a bad frame |
| __props | build fingerprint and version | ADAPTED | ADAPTED | series 19: `ro.unica.*`; the donor identity is not hidden | tested: Android notices each new build |
| legacy | old vendor radio level | REPLACED | REPLACED | not needed: Android 17 handles radio level 30 itself | two SIM slots seen, SIM not tested |
| adb | root ADB | REPLACED | REPLACED | test builds only, not for a release | works |
| fmradio | FM chip support | INCOMPATIBLE | INCOMPATIBLE | this phone has no supported FM chip | |
| bluetooth | SBM switch in the Bluetooth module | ADAPTED | ADAPTED | series 22: stock has it on, the donor off; one constant in Bluetooth.apk, module rebuilt. The other three switches already match | build 22: Bluetooth on, right SELinux domain, no crash, the vendor's HIDL audio service is registered and the module still contains its client. Sound to a headset NOT tested |
| miscs | CoreRune and freezing model checks, RescueParty off, OEM unlock hidden | ADAPTED | ADAPTED | series 11: freezing rules use the real model (calm mode for SM-G99x), OEM unlock switch hidden. Not needed: RescueParty (factory reset already off in this Android 17), CoreRune (only looks for SM-A07 and SM-S91) | build 13 boots, ro.oem_unlock_supported=0; calm mode and the hidden switch not checked separately |
| fs | rewrites fstab file system types | not needed | not needed | the build already uses the kernel's own fstab | boots |
| proca | hides PROCA in Samsung's kernel | not needed | not needed | the Floppy kernel image has no PROCA header offset and no `proca_config` | checked in the image |
| mods: multiuser, csc, power-off lock, 4-digit PIN, outdoor mode, fonts, network speed, Smart View tile, media wave, Dual Messenger, boot and call sounds, battery information | smali and files for One UI 8 | ADAPTED | ADAPTED | series 20 | tested in build 20: 8 users and guest shown, outdoor mode, network speed switch, Smart View tile, Dual Messenger lists a normal app, model SM-G998B, boot sound started, compaction off. Not tested: PIN and power-off lock (need a screen lock), fonts, media wave, call recording and call sounds (need a SIM); battery information page not compared with UN1CA |
| mods: setupwizard | navigation bar step | ADAPTED | ADAPTED | series 22: both tests in the wizard changed. UN1CA's disclaimer page is left out; the recommended apps step does nothing without OMCAgent | the page itself opens; the step inside the wizard needs a new clean install and is NOT tested |
| mods: bootanim, choidujour, haptics tweak, Secure Folder key | | INCOMPATIBLE | INCOMPATIBLE | no 1440x3200 animation in UN1CA; updater is for official builds; other vibration motor; obsolete in Android 17 | |
| mods: deknox, paradigm, wallpaper | binaries of other phones | INCOMPATIBLE | PENDING | deknox binaries are for Android 16; the other two need S25 Ultra firmware | |
| mods: preload | downloads apps | ADAPTED | ADAPTED | series 22: Clock 12.6.06.2, Calculator 12.6.00.35 and Calendar 12.8.01.0 from the Galaxy Store as system apps, fixed SHA-256, files not in the repository. Samsung Internet (UN1CA's choice) not added | build 22: all three open, no crash |
| mods: pif, keybox, prophide, hma, gamesprops, knoxpatch | report another device or state | left out | left out | conflicts with the project rule against misleading identities | |

## Reported problems, in progress

| Problem | Known so far | Next check on the phone |
|---|---|---|
| Flicker when the adaptive refresh rate changes | Series 14. The panel has two 60 Hz modes: 60HS on the 120 Hz clock and 60NS on its own clock. The display library asked FloppyKernel for a kind of 60 Hz mode that does not exist and got 60NS; below QHD every frame also repeated the resolution, which led back to 60NS. Two instructions of `libexynosdisplay.so` are changed | measured in HD, FHD and QHD: only 120HS and 60HS, no refused frame, no display error, also after screen off and on. Whether the eye still sees anything is for the owner to say |
| Resolution selector, DPI, quality, flicker | Solved live, series 05. The donor compiled the selector out; its density formula needs the 1440 pixel density | 120 Hz while scrolling and no display driver errors in all three modes; no refresh rate change in 22 s on a still screen; flicker by eye at low brightness is for the user to judge |
| Full camera | Series 03 and 08. Rear portrait aborted in the donor's blur library; every video recording was followed by "Camera failed" because `media.codec` (32-bit) waited 5 s for a service while holding the frame lock | blur on a person, quality in daylight; Single Take's service crashes only when the camera app is force-stopped while it is connected (donor behaviour) |
| NPU wakelock | The leak could NOT be reproduced. `npu_run_wlock` is held only while the camera is open and released 5 to 7 s later, also after crashes. The wrong chip models that crashed AI services are replaced (series 03). No kernel change | a night on battery without USB: USB itself keeps the phone awake |

Build 09 (series 01 and 02): image checks 0 failures. First installation was incomplete: piece 20 of 106 failed its checksum and was
not written, and the phone was restarted anyway because a pipe hid the error. `push_image.sh` now retries and the caller stops on failure.

Build 10 (series 01 to 06): image checks 0 failures, first boot 68 s including recompilation of the system code. Testing it found the rear
portrait crash and the camera lock-up after recording.

Build 11 (series 01 to 08): image checks 0 failures, first boot 62 s, SELinux enforcing, no temporary mounts. Two damaged pieces were caught and sent
again. Retested: two recordings in a row, rear portrait, photo, WQHD and FHD. Screen off for 45 s: processors at 400 to 1170 MHz, NPU suspended,
no app wakelock. Series 07 causes no crash; that the new touch policy is really read has not been shown separately.

Build 15 (series 01 to 14): image checks 0 failures. Only the vendor image differs in purpose from build 14; its patched library was tested on the phone
after a normal start. Restarting the composer by hand leaves the library with the old resolution and gives false errors; and Android counts
every restart of the interface as a crash (`rescueparty_warm_reboot`), so tests of this library need a real start. The mounted vendor partition has
no free space: write a whole image, never copy a file over an existing one.

Build 16 (series 01 to 15): image checks 0 failures, never installed. The first build 17 failed its check because the disk was full; it was thrown away.
Build 17 (series 01 to 16): image checks 0 failures, installed, started in 47 s, SELinux enforcing, no crash. Only 120HS and 60HS in the refresh rate test.
Build 18 (series 01 to 17): image checks 0 failures, installed, started in 46 s, SELinux enforcing, no crash. The gallery analysis holds a wakelock only while charging and lets go when unplugged.
Build 19 (series 01 to 19): image checks 0 failures, installed, started in 84 s (first start of a new build). Three added apps were skipped by an Android 17 allow list; corrected in series 18.
Build 20 (01 to 20): two builds stopped first, because the framework edit renumbered the dex file and the boot profile could not be kept; the edit was rewritten. Then 0 failures, started in 84 s.
Build 21 (01 to 21): 0 failures, started in 43 s, SELinux enforcing, main apps open, no crash.
Known: a phone set up with an early test build keeps "Galaxy S24 FE" as product name, because Android stores it once and protects it. A clean install reads "Galaxy S21 Ultra 5G" (tested with build 21).
Clean install of build 21 (data formatted): first start in 132 s, SELinux enforcing, no crash, setup wizard opens up to the licence page. The wizard was completed without Wi-Fi, accounts or screen lock; the home screen, eight main apps, a rear photo, a selfie and a video work, no crash, still the same number of packages (456). The Wi-Fi step lists networks and offers a QR scanner; connecting has not been tested.
Known: Clock, Calculator and Calendar are missing after a clean install. Samsung ships them in the userdata image (`system/etc/userdata_apks_count_list.txt` lists them under `/data/app`, with Notes, Voice Recorder and others), which this port does not contain. Fixed in build 22 (series 22) for these three; Notes and Voice Recorder are still left to the Galaxy Store.
Build 22 (01 to 22): 0 failures, started in 44 s, SELinux enforcing, eleven main apps open, photo and video saved, no crash. A first image lacked the Calendar libraries (script error, found before installation) and was thrown away. Night mode photos take about 10 s to save.
