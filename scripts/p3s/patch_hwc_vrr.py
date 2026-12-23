#!/usr/bin/env python3
"""Make the display driver library use the seamless 60 Hz mode.  usage: patch_hwc_vrr.py IN OUT     (libexynosdisplay.so of the S21 Ultra)
This panel has two 60 Hz modes: 60HS shares the 120 Hz panel clock, 60NS has its own clock and gamma. A change between 120HS and 60NS is
visible as a flicker. FloppyKernel calls the 60 and 48 Hz modes that share the clock "passive". Two things made it use 60NS all the time:
1. With the adaptive refresh rate the library asks for "HS" (0x20001). There is no 60 Hz mode of that kind, the kernel fell back to 60NS.
   Now it asks for "passive" (0x20002); 120 and 96 Hz have no passive mode and stay HS. The 60 Hz only setting (0x20000) does not change.
2. Below 1440x3200 every frame repeated the resolution (state 0x10000) without a kind of refresh rate, and the kernel went back to 60NS.
   The mode change itself already has the resolution, so the repeated request is left out (state 0)."""
import sys
b = open(sys.argv[1], 'rb').read(); n = len(b)
def sub(old, new, what):
    global b
    old, new = bytes.fromhex(old), bytes.fromhex(new); assert len(old) == len(new) and b.count(old) == 1, '%s: found %d times' % (what, b.count(old))
    print(what, hex(b.index(old))); b = b.replace(old, new)
# setActiveConfigState: mov w8,#1 -> #2 ; movk w8,#2,lsl#16 ; b ; cmp w21,#3
sub('28008052' '4800a072' '08000014' 'bf0e0071', '48008052' '4800a072' '08000014' 'bf0e0071', 'refresh rate kind')
# prepareDDIScaler: mov w10,#3 ; mov w9,#0x10000 -> #0 ; movk w10,#1,lsl#16 ; cmp w8,#3
sub('6a008052' '2900a052' '2a00a072' '1f0d0071', '6a008052' '09008052' '2a00a072' '1f0d0071', 'repeated resolution')
assert len(b) == n; open(sys.argv[2], 'wb').write(b)
