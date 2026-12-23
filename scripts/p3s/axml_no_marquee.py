#!/usr/bin/env python3
"""In a compiled layout file: android:ellipsize="marquee" becomes "end". usage: axml_no_marquee.py FILE (changed in place)"""
import struct, sys
d = bytearray(open(sys.argv[1], 'rb').read()); p, ids, n = 8, [], 0
assert struct.unpack_from('<HHI', d)[0] == 3
while p < len(d):
    t, h, size = struct.unpack_from('<HHI', d, p)
    if t == 0x180: ids = struct.unpack_from('<%dI' % ((size - h) // 4), d, p + h)
    if t == 0x102:
        start, asize, count = struct.unpack_from('<HHH', d, p + 16 + 8)
        for i in range(count):
            a = p + 16 + start + i * asize; name, = struct.unpack_from('<I', d, a + 4)
            if name < len(ids) and ids[name] == 0x010100ab and struct.unpack_from('<I', d, a + 16)[0] == 4:
                struct.pack_into('<I', d, a + 16, 3); n += 1
    p += size
assert n, 'no marquee text in ' + sys.argv[1]
open(sys.argv[1], 'wb').write(d); print(sys.argv[1].split('/')[-1], n, 'changed')
