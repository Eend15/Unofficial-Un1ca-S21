#!/usr/bin/env python3
"""Make a helper of the phone's own Android 16 suspend service that only offers android.system.suspend@1.0 (HIDL).
usage: patch_suspend_hidl.py IN OUT
Android 17 offers this service over AIDL only, but the Android 11 vendor (modem, GPS, sensors, engineering mode) asks for it over HIDL:
without it those services cannot keep the phone awake. The Android 17 service stays as it is and keeps control over suspend.
The whole old service cannot come back instead: Android 17 renumbered its control interface.
Changes: three registrations report success without registering, and wake locks go to the kernel (/sys/power/wake_lock)
and not to the internal counter of this process, which nothing would look at."""
import hashlib, struct, sys
d = bytearray(open(sys.argv[1], 'rb').read())
assert hashlib.sha256(d).hexdigest() == 'd55a4fbcd6adf9dbb183a7fe60c92216cb7934dfbd0fe0f6c01783a373683e21', 'other version of the service'
MOV_W0_0 = 0x52800000
for off, old, new, what in ((0x1e4e0, 0xd63f0100, MOV_W0_0, 'addService(suspend_control)'),
                            (0x1e60c, 0xd63f0100, MOV_W0_0, 'addService(suspend_control_internal)'),
                            (0x1ebb0, 0x940022b8, MOV_W0_0, 'AServiceManager_addService(ISystemSuspend/default)'),
                            (0x13408, 0x390b2278, 0x390b227f, 'mUseSuspendCounter = false')):
    have = struct.unpack_from('<I', d, off)[0]; assert have == old, (hex(off), hex(have))
    struct.pack_into('<I', d, off, new); print('  %s: %s' % (hex(off), what))
open(sys.argv[2], 'wb').write(d)
