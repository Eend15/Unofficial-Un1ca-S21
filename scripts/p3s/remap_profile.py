#!/usr/bin/env python3
"""Keep an ART profile valid after a jar was edited: remap_profile.py PROFILE OUT OLD.jar NEW.jar
Profiles name classes and methods by number. When an edit adds classes or calls, every number behind them moves: this gives each
entry its new number and each dex file its new checksum and size. Exit 3 = the profile cannot be kept."""
import re, struct, sys, zipfile, zlib
class Prof:
    """The five sections of a version 015 profile. dump() gives back the same bytes when nothing was changed."""
    def __init__(self, d):
        assert d[:4] == b'pro\0' and d[4:7] in (b'015', b'016'), ('not a profile this tool knows', d[:8])
        self.head = d[:8]; self.sec = []
        for k in range(struct.unpack_from('<I', d, 8)[0]):
            t, o, size, inflated = struct.unpack_from('<IIII', d, 12 + 16 * k); b = d[o:o + size]
            self.sec.append([t, zlib.decompress(b) if inflated else b, bool(inflated)])
        s = {t: b for t, b, _ in self.sec}; assert len(s) == len(self.sec) and 0 in s
        b, p = s[0], 2; self.dex = []
        for _ in range(struct.unpack_from('<H', b)[0]):
            crc, nt, nm, l = struct.unpack_from('<IIIH', b, p); self.dex.append([crc, nt, nm, b[p + 14:p + 14 + l]]); p += 14 + l
        assert p == len(b), 'dex section'
        self.classes, self.methods = [], []
        b, p = s.get(2, b''), 0
        while p < len(b): i, = struct.unpack_from('<H', b, p); v, p = self.set(b, p + 2); self.classes.append((i, v))
        b, p = s.get(3, b''), 0
        while p < len(b):
            i, n = struct.unpack_from('<HI', b, p); p += 6; e = p + n; fl, = struct.unpack_from('<H', b, p); p += 2; nm = self.dex[i][2]
            k = bin(fl & ~1).count('1'); l = (k * nm + 7) // 8; bits = int.from_bytes(b[p:p + l], 'little'); p += l; hot, m = [], 0
            while p < e:
                a, c = struct.unpack_from('<HH', b, p); p += 4; m += a; ic = []
                for _ in range(c):
                    pc, = struct.unpack_from('<H', b, p); p += 2
                    if b[p] in (6, 7): ic.append((pc, b[p])); p += 1
                    else: v, p = self.set(b, p, '<B'); ic.append((pc, v))
                hot.append((m, ic))
            assert p == e, ('methods', i, p, e); self.methods.append((i, fl, k, bits, hot))
    @staticmethod
    def set(b, p, f='<H'):
        n, = struct.unpack_from(f, b, p); p += struct.calcsize(f); v, t = [], 0
        for _ in range(n): t += struct.unpack_from('<H', b, p)[0]; v.append(t); p += 2
        return v, p
    @staticmethod
    def put(v, f='<H'): return struct.pack(f, len(v)) + b''.join(struct.pack('<H', a - z) for a, z in zip(v, [0] + v))
    def dump(self):
        s = {0: struct.pack('<H', len(self.dex)) + b''.join(struct.pack('<IIIH', c, t, m, len(k)) + k for c, t, m, k in self.dex),
             2: b''.join(struct.pack('<H', i) + self.put(v) for i, v in self.classes), 3: b''}
        for i, fl, k, bits, hot in self.methods:
            o = struct.pack('<H', fl) + bits.to_bytes((k * self.dex[i][2] + 7) // 8, 'little'); last = 0
            for m, ic in hot:
                o += struct.pack('<HH', m - last, len(ic)); last = m
                for pc, v in ic: o += struct.pack('<H', pc) + (bytes([v]) if isinstance(v, int) else self.put(v, '<B'))
            s[3] += struct.pack('<HI', i, len(o)) + o
        return [[t, s.get(t, b), z] for t, b, z in self.sec]
    def file(self):
        sec = self.dump(); pos = 12 + 16 * len(sec); head = self.head + struct.pack('<I', len(sec)); blob = b''
        for t, b, z in sec:
            c = zlib.compress(b, 9) if z else b; head += struct.pack('<IIII', t, pos + len(blob), len(c), len(b) if z else 0); blob += c
        return head + blob
def ids(d, h=0):                                # everything the profile's numbers point at
    u = lambda o: struct.unpack_from('<I', d, o)[0]
    def s(i):
        o = u(u(h + 0x3c) + 4 * i)
        while d[o] & 128: o += 1
        return bytes(d[o + 1:d.index(0, o + 1)])
    v = lambda o: u(h + o)
    t = [s(u(v(0x44) + 4 * i)) for i in range(v(0x40))]
    def params(o): return () if not o else tuple(t[struct.unpack_from('<H', d, o + 4 + 2 * k)[0]] for k in range(u(o)))
    p = [(t[u(v(0x4c) + 12 * i + 4)], params(u(v(0x4c) + 12 * i + 8))) for i in range(v(0x48))]
    m = [struct.unpack_from('<HHI', d, v(0x5c) + 8 * i) for i in range(v(0x58))]
    return t, [(t[c], p[q], s(n)) for c, q, n in m]
def parts(d):                                   # dex format 041 holds several dex files in one: where each of them starts
    o = [0]
    while d[4:7] == b'041' and o[-1] + struct.unpack_from('<I', d, o[-1] + 32)[0] < len(d): o.append(o[-1] + struct.unpack_from('<I', d, o[-1] + 32)[0])
    return o
def follow(P, i, a, b):                         # dex file number i of the profile: from the ids a to the ids b
    (ta, ma), (tb, mb) = a, b; ti = {x: k for k, x in enumerate(tb)}; mi = {x: k for k, x in enumerate(mb)}
    assert P.dex[i][1:3] == [len(ta), len(ma)], (P.dex[i], len(ta), len(ma)); lost = [0]
    def types(v):                               # numbers past the end point at the profile's own list of extra names
        o = [ti.get(ta[x]) if x < len(ta) else x - len(ta) + len(tb) for x in v]; lost[0] += o.count(None); return sorted(x for x in o if x is not None)
    P.dex[i][1:3] = [len(tb), len(mb)]; P.classes = [(j, types(v) if j == i else v) for j, v in P.classes]; out = []
    for j, fl, k, bits, hot in P.methods:
        if j == i:
            nb = 0
            while bits:
                low = bits & -bits; q = low.bit_length() - 1; bits ^= low; n = mi.get(ma[q % len(ma)])
                if n is None: lost[0] += 1
                else: nb |= 1 << (q // len(ma) * len(mb) + n)
            nh = []
            for m, ic in hot:
                if ma[m] in mi: nh.append((mi[ma[m]], [(pc, v if isinstance(v, int) else types(v)) for pc, v in ic]))
                else: lost[0] += 1
            bits, hot = nb, sorted(nh, key=lambda x: x[0])
        out.append((j, fl, k, bits, hot))
    P.methods = out; return lost[0]
def main(prof, out, old, new):
    d = open(prof, 'rb').read()
    try: P = Prof(d); assert P.dump() == P.sec, 'reading and writing gives something else'
    except (AssertionError, struct.error, IndexError, zlib.error) as e: print('unknown profile:', e); sys.exit(3)
    with zipfile.ZipFile(old) as a, zipfile.ZipFile(new) as b:
        da, db = ({i.filename: i for i in z.infolist() if re.fullmatch(r'classes\d*\.dex', i.filename)} for z in (a, b))
        if not set(da) <= set(db): sys.exit(3)
        for n, i in da.items():
            j = db[n]
            if i.CRC == j.CRC: continue
            hit = [k for k, x in enumerate(P.dex) if x[0] == i.CRC]; whole = a.read(i); at = parts(whole)
            if len(at) > 1 and len(da) == 1 and len(hit) == len(at) == len(db):      # one file became as many as it held: they get names of their own
                for k, h, m in zip(hit, at, sorted(db, key=lambda q: int(re.sub(r'\D', '', q) or 1))):
                    x, y = ids(whole, h), ids(b.read(db[m])); lost = follow(P, k, x, y); P.dex[k][0] = db[m].CRC
                    assert P.dex[k][3].endswith(b'!%d' % at.index(h)) or not h; P.dex[k][3] = P.dex[hit[0]][3] + (b'!' + m.encode() if h else b'')
                    print('profile follows part %d as' % at.index(h), m, '%d entries gone' % lost)
                continue
            if len(hit) != 1: 
                print(n, 'is', len(hit), 'times in the profile')
                if hit: sys.exit(3)
                continue
            x, y = ids(a.read(i)), ids(b.read(j)); lost = 0 if x == y else follow(P, hit[0], x, y); P.dex[hit[0]][0] = j.CRC
            print('profile follows', n, 'same numbers' if x == y else 'new numbers: %d -> %d types, %d -> %d methods, %d entries gone' % (len(x[0]), len(y[0]), len(x[1]), len(y[1]), lost))
    r = P.file(); Prof(r); open(out, 'wb').write(r)
if __name__ == '__main__': main(*sys.argv[1:5])
