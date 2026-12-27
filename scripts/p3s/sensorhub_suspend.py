#!/usr/bin/env python3
"""Give the Floppy kernel's Broadcom sensor hub module Samsung's suspend behaviour back.

usage: sensorhub_suspend.py IN_VENDOR_BOOT OUT_VENDOR_BOOT

Floppy switches the chip's wake interrupt off in suspend (commit dbf6bbd12a52, reworked in 69fcf54089dd) and never
on again, and drops the "AP goes to sleep" pulse (c854fd031383). The chip then cannot hand over its data, asserts in
patch_transport_mgr.cpp and is loaded again. Both are undone in the module itself; every byte that is replaced is
checked first, so another build of the kernel stops here instead of getting a wrong patch.

The modules are signed, although /proc/config.gz says CONFIG_MODULE_SIG is not set (it shows a stock configuration).
A module with a wrong signature is refused without a message and init then panics: a boot loop (2026-12-26 first try).
Floppy 20261226 (820a163c6d9a) has both changes itself: its image is then copied as it is, with its own signatures.
This kernel does accept a module without a signature (CONFIG_MODULE_SIG_PROTECT, both symbol lists empty), so it is cut off.
"""
import gzip, hashlib, struct, sys

NAME = b'lib/modules/broadcom-sensorhub.ko'
R_NONE, R_CALL26 = 0, 283
NOP = 0xd503201f


class Ko:
    def __init__(s, d):
        s.d = d
        assert d[:4] == b'\x7fELF'
        off, = struct.unpack_from('<Q', d, 0x28)
        n, stri = struct.unpack_from('<HH', d, 0x3c)
        s.sec = [struct.unpack_from('<IIQQQQIIQQ', d, off + 64 * i) for i in range(n)]
        base = s.sec[stri][4]
        s.names = [s.cstr(base + x[0]) for x in s.sec]
        s.text, s.rela, s.sym = (s.sec[s.names.index(x)] for x in ('.text', '.rela.text', '.symtab'))
        s.strs = s.sec[s.sym[6]][4]
        s.syms = {}
        for i in range(s.sym[5] // 24):
            nm, info, oth, shn, val, size = struct.unpack_from('<IBBHQQ', d, s.sym[4] + 24 * i)
            s.syms.setdefault(s.cstr(s.strs + nm), (i, val, size))

    def cstr(s, o):
        return bytes(s.d[o:s.d.index(b'\0', o)]).decode()

    def word(s, a, old, new):
        o = s.text[4] + a
        got, = struct.unpack_from('<I', s.d, o)
        assert got == old, f'{a:#x}: {got:#010x}, expected {old:#010x}'
        struct.pack_into('<I', s.d, o, new)

    def reloc(s, a, old, new):
        """Point the call at a to another symbol, or drop the relocation (new is None)."""
        for o in range(s.rela[4], s.rela[4] + s.rela[5], 24):
            off, info, add = struct.unpack_from('<QQq', s.d, o)
            if off == a:
                break
        else:
            raise AssertionError(f'no relocation at {a:#x}')
        if old:
            assert (info >> 32, info & 0xffffffff) == (s.syms[old][0], R_CALL26), f'{a:#x}: not a call to {old}'
        if new:
            struct.pack_into('<QQq', s.d, o, off, s.syms[new][0] << 32 | R_CALL26, 0)
        else:
            struct.pack_into('<QQq', s.d, o, off, R_NONE, 0)


def patch(d):
    k = Ko(d)
    f = k.syms['bcm_spi_suspend'][1]
    # if (priv->irq_wakeup_enabled) disable_irq_wake(): jump over it always
    k.reloc(f + 0x8c, 'irq_set_irq_wake', 'irq_set_irq_wake')
    k.word(f + 0x80, 0x340000a8, 0x14000005)
    f = k.syms['ssp_suspend'][1]
    # pr_err(gpio_get_value(ap_sleep)) becomes gpio_set_value(ap_sleep, 0); setting it to 1 follows already
    k.reloc(f + 0x34, 'gpiod_get_raw_value', None)
    k.word(f + 0x34, 0x94000000, 0x2a1f03e1)            # mov w1, wzr
    k.reloc(f + 0x44, 'printk', 'gpiod_set_raw_value')   # the call stays where it was
    k.word(f + 0x38, 0x2a0003e1, NOP)
    k.reloc(f + 0x3c, None, None); k.word(f + 0x3c, 0x90000000, NOP)
    k.reloc(f + 0x40, None, None); k.word(f + 0x40, 0x91000000, NOP)


def fixed(d):
    """True when the kernel's own code has both changes: no wake switch in suspend, and AP sleep set to 0 first, then to 1."""
    k = Ko(d); names = {v[0]: n for n, v in k.syms.items()}
    def calls(fn):
        _, a, size = k.syms[fn]
        r = [struct.unpack_from('<QQq', d, o) for o in range(k.rela[4], k.rela[4] + k.rela[5], 24)]
        return [(x[0], names.get(x[1] >> 32)) for x in sorted(r) if a <= x[0] < a + size and x[1] & 0xffffffff == R_CALL26]
    if any(n == 'irq_set_irq_wake' for _, n in calls('bcm_spi_suspend')):
        return False
    sets = [struct.unpack_from('<I', d, k.text[4] + a - 4)[0] for a, n in calls('ssp_suspend') if n == 'gpiod_set_raw_value']
    w = [struct.unpack_from('<I', d, k.text[4] + a - 8)[0] for a, n in calls('ssp_suspend') if n == 'gpiod_set_raw_value']
    # mov w1, wzr right before the first call; mov w1, #1 at most two before the second
    return len(sets) == 2 and sets[0] == 0x2a1f03e1 and 0x52800021 in (sets[1], w[1])


def unsign(d):
    m = b'~Module signature appended~\n'
    assert d.endswith(m), 'module is not signed'
    e = len(d) - len(m) - 12 - struct.unpack('>I', d[-len(m) - 4:-len(m)])[0]
    assert e >= struct.unpack_from('<Q', d, 0x28)[0] + 64 * struct.unpack_from('<H', d, 0x3c)[0]
    return d[:e]


def main(src, dst):
    img = bytearray(open(src, 'rb').read())
    magic, ver, page, kaddr, raddr, rsize = struct.unpack_from('<8sIIIII', img, 0)
    assert magic == b'VNDRBOOT' and ver == 3
    up = lambda n: (n + page - 1) // page * page
    hsize, dsize = struct.unpack_from('<II', img, 28 + 2048 + 4 + 16)
    r0 = up(hsize); d0 = r0 + up(rsize)
    dtb = img[d0:d0 + dsize]
    assert dtb[:4] == b'\xd0\x0d\xfe\xed' or dtb[:4] == b'\xd7\xb7\xab\x1e', 'dtb not found'
    tail = bytes(img[d0 + up(dsize):])
    assert not tail.strip(b'\0'), f'{len(tail)} unknown bytes after the dtb'
    rd = bytearray(gzip.decompress(img[r0:r0 + rsize]))
    o = 0; hit = 0
    while True:
        assert rd[o:o + 6] == b'070701'
        fs, ns = int(rd[o + 54:o + 62], 16), int(rd[o + 94:o + 102], 16)
        name = bytes(rd[o + 110:o + 110 + ns - 1]); data = (o + 110 + ns + 3) & ~3
        if name == NAME:
            ko = rd[data:data + fs]
            if fixed(ko):
                open(dst, 'wb').write(open(src, 'rb').read()); print('the kernel has the fix itself, image unchanged'); return
            patch(ko); ko = unsign(ko); hit += 1
            end = (data + fs + 3) & ~3; fs = len(ko)
            rd[data:end] = ko + b'\0' * (-(data + fs) % 4); rd[o + 54:o + 62] = b'%08X' % fs
            print('module sha256', hashlib.sha256(ko).hexdigest())
        if name == b'TRAILER!!!':
            break
        o = (data + fs + 3) & ~3
    assert hit == 1
    z = gzip.compress(bytes(rd), 9, mtime=0)
    struct.pack_into('<I', img, 24, len(z))
    pad = lambda b: bytes(b) + b'\0' * (up(len(b)) - len(b))
    out = bytes(img[:r0]) + pad(z) + pad(dtb)
    out += b'\0' * max(0, len(img) - len(out))
    assert len(out) <= 67108864
    open(dst, 'wb').write(out)
    print('image sha256', hashlib.sha256(out).hexdigest(), len(out))


main(*sys.argv[1:])
