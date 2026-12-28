#!/usr/bin/env python3
"""Let the Wi-Fi chip of the S21 Ultra (BCM4389) always go back to power save after it re-associates.

usage: wifi_powersave.py IN_VENDOR_BOOT OUT_VENDOR_BOOT

After every (re)association the driver sets PM 0 and plans PM 2 for 10 s later. The wake lock that has to keep the phone
awake until then also ends after 10 s, so the phone can go to sleep first. The work then finds the bus suspended, gets
-ENODEV and is not tried again: the receiver stays on until something else sets PM 2, for instance the next DHCP renewal.
The lock now lasts 20 s. That costs nothing: the work itself drops it when it is done.
One instruction, found by its context and not by its address; anything unexpected stops here. The signature no longer
fits then, and this kernel refuses a wrong one but accepts none (see sensorhub_suspend.py), so it is cut off.
"""
import gzip, hashlib, struct, sys

NAME = b'lib/modules/dhd_bcm4389.ko'
OLD, NEW = 0x5284e201, 0x5289c401        # mov w1, #10000 / #20000
WORK = 0x52813883                        # mov w3, #2500: the delay of the work in jiffies, 250 a second


def patch(d):
    off, = struct.unpack_from('<Q', d, 0x28); n, si = struct.unpack_from('<HH', d, 0x3c)
    S = [struct.unpack_from('<IIQQQQIIQQ', d, off + 64 * i) for i in range(n)]
    cs = lambda o: bytes(d[o:d.index(b'\0', o)]).decode()
    nm = [cs(S[si][4] + x[0]) for x in S]
    text, rela, sym = (S[nm.index(x)] for x in ('.text', '.rela.text', '.symtab')); st = S[sym[6]][4]
    names, fn = {}, None
    for i in range(sym[5] // 24):
        a, info, oth, shn, val, size = struct.unpack_from('<IBBHQQ', d, sym[4] + 24 * i); names[i] = cs(st + a)
        if names[i] == 'wl_notifier_change_state': assert fn is None; fn = (val, val + size)
    call = {}
    for o in range(rela[4], rela[4] + rela[5], 24):
        a, info, add = struct.unpack_from('<QQq', d, o)
        if fn[0] <= a < fn[1] and info & 0xffffffff == 283: call[a] = names[info >> 32]
    at = [a for a, x in call.items() if x == 'dhd_pm_wake_lock_timeout']; assert len(at) == 1, at
    w = lambda a: struct.unpack_from('<I', d, text[4] + a)[0]
    work = [a for a, x in call.items() if x == 'queue_delayed_work_on' and at[0] - 32 < a < at[0]]
    assert len(work) == 1 and w(work[0] - 4) == WORK, 'the 10 s work is not right before the lock'
    if w(at[0] - 4) == NEW: return False
    assert w(at[0] - 4) == OLD, hex(w(at[0] - 4))
    struct.pack_into('<I', d, text[4] + at[0] - 4, NEW); print(f'wake lock 10 s -> 20 s at {at[0] - 4:#x}')
    return True


def unsign(d):
    m = b'~Module signature appended~\n'
    if not d.endswith(m): return d
    e = len(d) - len(m) - 12 - struct.unpack('>I', d[-len(m) - 4:-len(m)])[0]
    assert e >= struct.unpack_from('<Q', d, 0x28)[0] + 64 * struct.unpack_from('<H', d, 0x3c)[0]
    return d[:e]


def main(src, dst):
    img = bytearray(open(src, 'rb').read())
    magic, ver, page, kaddr, raddr, rsize = struct.unpack_from('<8sIIIII', img, 0); assert magic == b'VNDRBOOT' and ver == 3
    up = lambda n: (n + page - 1) // page * page
    hsize, dsize = struct.unpack_from('<II', img, 28 + 2048 + 4 + 16); r0 = up(hsize); d0 = r0 + up(rsize); dtb = img[d0:d0 + dsize]
    assert dtb[:4] in (b'\xd0\x0d\xfe\xed', b'\xd7\xb7\xab\x1e'), 'dtb not found'
    assert not bytes(img[d0 + up(dsize):]).strip(b'\0'), 'unknown bytes after the dtb'
    rd = bytearray(gzip.decompress(img[r0:r0 + rsize])); o = hit = 0
    while True:
        assert rd[o:o + 6] == b'070701'
        fs, ns = int(rd[o + 54:o + 62], 16), int(rd[o + 94:o + 102], 16)
        name = bytes(rd[o + 110:o + 110 + ns - 1]); data = (o + 110 + ns + 3) & ~3
        if name == b'TRAILER!!!': break
        if name == NAME:
            ko = rd[data:data + fs]
            if not patch(ko): open(dst, 'wb').write(open(src, 'rb').read()); print('already 20 s, image unchanged'); return
            ko = unsign(ko); hit += 1; end = (data + fs + 3) & ~3; fs = len(ko)
            rd[data:end] = ko + b'\0' * (-(data + fs) % 4); rd[o + 54:o + 62] = b'%08X' % fs
            print('module sha256', hashlib.sha256(ko).hexdigest())
        o = (data + fs + 3) & ~3
    assert hit == 1
    z = gzip.compress(bytes(rd), 9, mtime=0); struct.pack_into('<I', img, 24, len(z))
    pad = lambda b: bytes(b) + b'\0' * (up(len(b)) - len(b))
    out = bytes(img[:r0]) + pad(z) + pad(dtb); out += b'\0' * max(0, len(img) - len(out)); assert len(out) <= 67108864
    open(dst, 'wb').write(out); print('image sha256', hashlib.sha256(out).hexdigest(), len(out))


main(*sys.argv[1:])
