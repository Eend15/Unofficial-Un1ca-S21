#!/usr/bin/env python3
"""Keep an ART profile valid after a jar was edited: remap_profile.py PROFILE OUT OLD.jar NEW.jar
Profiles name classes and methods by number. If those numbers did not change, only the dex checksums need updating.
Exit 3 = numbers changed, the profile cannot be kept."""
import re, struct, sys, zipfile, zlib
prof, out, old, new = sys.argv[1:5]
def ids(d):                                     # everything the profile's numbers point at
    u = lambda o: struct.unpack_from('<I', d, o)[0]
    def s(i):
        o = u(u(0x3c) + 4 * i)
        while d[o] & 128: o += 1
        return bytes(d[o + 1:d.index(0, o + 1)])
    t = [s(u(u(0x44) + 4 * i)) for i in range(u(0x40))]
    def params(o): return () if not o else tuple(t[struct.unpack_from('<H', d, o + 4 + 2 * k)[0]] for k in range(u(o)))
    p = [(t[u(u(0x4c) + 12 * i + 4)], params(u(u(0x4c) + 12 * i + 8))) for i in range(u(0x48))]
    m = [struct.unpack_from('<HHI', d, u(0x5c) + 8 * i) for i in range(u(0x58))]
    return t, [(t[c], p[q], s(n)) for c, q, n in m]
change = {}
with zipfile.ZipFile(old) as a, zipfile.ZipFile(new) as b:
    da, db = ([i for i in z.infolist() if re.fullmatch(r'classes\d*\.dex', i.filename)] for z in (a, b))
    if [i.filename for i in da] != [i.filename for i in db]: sys.exit(3)
    for i, j in zip(da, db):
        if i.CRC != j.CRC:
            if ids(a.read(i)) != ids(b.read(j)): print('numbers changed in', i.filename); sys.exit(3)
            change[struct.pack('<I', i.CRC)] = (struct.pack('<I', j.CRC), i.filename)
d = open(prof, 'rb').read(); assert d[:4] == b'pro\0', 'not a profile'
n = struct.unpack_from('<I', d, 8)[0]; sec = [list(struct.unpack_from('<IIII', d, 12 + 16 * k)) for k in range(n)]
body = []
for t, o, size, inflated in sec: body.append(zlib.decompress(d[o:o + size]) if inflated else d[o:o + size])
k = [i for i, s in enumerate(sec) if s[0] == 0][0]                # section 0: dex files
for o, (w, name) in change.items():
    c = body[k].count(o); assert c == 1, (name, 'checksum found', c, 'times')
    body[k] = body[k].replace(o, w); print('profile follows', name)
head, pos, blob = d[:12], 12 + 16 * n, b''
for s, b in zip(sec, body):
    z = zlib.compress(b, 9) if s[3] else b; head += struct.pack('<IIII', s[0], pos + len(blob), len(z), len(b) if s[3] else 0); blob += z
open(out, 'wb').write(head + blob)
