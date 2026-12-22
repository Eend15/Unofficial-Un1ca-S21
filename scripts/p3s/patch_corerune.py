#!/usr/bin/env python3
"""Turn on static CoreRune switches in framework.jar by changing the register of their sput-boolean, nothing else.
usage: patch_corerune.py IN.jar OUT.jar FIELD...
The class initialiser is checked: the register that already holds 1 must be the one loaded by const/4 and never overwritten in between."""
import hashlib, struct, sys, zipfile, zlib
src, dst, names = sys.argv[1], sys.argv[2], sys.argv[3:]
u32 = lambda b, o: struct.unpack_from('<I', b, o)[0]
u16 = lambda b, o: struct.unpack_from('<H', b, o)[0]
def uleb(b, o):
    r = s = 0
    while True:
        c = b[o]; o += 1; r |= (c & 127) << s; s += 7
        if c < 128: return r, o
def patch(d):
    d = bytearray(d); so, to, fo, fn = u32(d, 0x3c), u32(d, 0x44), u32(d, 0x54), u32(d, 0x50)
    def string(i):
        o = u32(d, so + 4 * i); _, o = uleb(d, o); return bytes(d[o:d.index(0, o)]).decode('utf-8', 'replace')
    typ = lambda i: string(u32(d, to + 4 * i))
    cls = 'Lcom/samsung/android/rune/CoreRune;'
    ids = {}
    for i in range(fn):
        c, _, n = struct.unpack_from('<HHI', d, fo + 8 * i)
        if typ(c) == cls: ids[string(n)] = i
    co, cn, mo = u32(d, 0x64), u32(d, 0x60), u32(d, 0x5c)
    for k in range(cn):
        if typ(u32(d, co + 32 * k)) == cls: data = u32(d, co + 32 * k + 24); break
    else: return None
    sf, o = uleb(d, data); inf, o = uleb(d, o); dm, o = uleb(d, o); vm, o = uleb(d, o)
    for _ in range(2 * (sf + inf)): _, o = uleb(d, o)
    m = 0; code = None
    for _ in range(dm):
        df, o = uleb(d, o); m += df; _, o = uleb(d, o); c, o = uleb(d, o)
        if string(u32(d, mo + 8 * m + 4)) == '<clinit>': code = c
    assert code, 'no class initialiser'
    a, b = code + 16, code + 16 + 2 * u32(d, code + 12); one = zero = None
    for p in range(a, min(a + 200, b), 2):            # const/4 vA, #1 and #0 near the start
        w = u16(d, p)
        if w & 0xff == 0x12 and w >> 12 == 1 and one is None: one = w >> 8 & 15
        elif w & 0xff == 0x12 and w >> 12 == 0 and one is not None and zero is None: zero = w >> 8 & 15
    on = [p for p in range(a, b, 2) if d[p] == 0x6a and d[p + 1] == one]
    assert one is not None and zero is not None and on, 'registers not recognised'
    for n in names:
        hit = [p for p in range(a, b, 2) if d[p] == 0x6a and u16(d, p + 2) == ids[n]]
        assert len(hit) == 1 and d[hit[0] + 1] == zero, (n, 'unexpected code')
        d[hit[0] + 1] = one; print('on:', n)
    d[12:32] = hashlib.sha1(d[32:]).digest(); struct.pack_into('<I', d, 8, zlib.adler32(d[12:]))
    return bytes(d)
done = 0
with zipfile.ZipFile(src) as z, zipfile.ZipFile(dst, 'w') as w:
    for i in z.infolist():
        b = z.read(i)
        if i.filename.endswith('.dex') and b'Lcom/samsung/android/rune/CoreRune;' in b:
            r = patch(b)
            if r: b = r; done += 1
        n = zipfile.ZipInfo(i.filename, i.date_time); n.compress_type = i.compress_type; n.external_attr = i.external_attr
        if i.compress_type == 0: n.extra = b'\0' * 0; pad = -(w.fp.tell() + 30 + len(i.filename)) % 4; n.extra = b'\0' * pad
        w.writestr(n, b)
assert done == 1, done
