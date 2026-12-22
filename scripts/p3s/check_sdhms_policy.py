#!/usr/bin/env python3
"""Adapt or check a thermal policy for the health service in this firmware.

usage: check_sdhms_policy.py APK POLICY.xml [ADAPTED_OUT.xml]
The app converts three kinds of names with Enum.valueOf and crashes on unknown ones:
overheat rules, temperature sensors and components. The accepted names are read from the APK's dex.
With ADAPTED_OUT, rules and sensor declarations with unknown names are removed (and printed);
an unknown name anywhere else is always an error.
"""
import re, struct, sys, xml.etree.ElementTree as E, zipfile
apk, path, *out = sys.argv[1:]
d = zipfile.ZipFile(apk).read('classes.dex')
u4 = lambda o: struct.unpack_from('<I', d, o)[0]
u2 = lambda o: struct.unpack_from('<H', d, o)[0]
def leb(o):
    r = s = 0
    while True:
        b = d[o]; o += 1; r |= (b & 127) << s; s += 7
        if b < 128: return r, o
def string(i):
    o = u4(u4(0x3c) + 4 * i); _, o = leb(o); return d[o:d.index(b'\0', o)].decode('utf-8', 'replace')
types = [string(u4(u4(0x44) + 4 * i)) for i in range(u4(0x40))]
def constants(cls):
    """Strings loaded in the class initialiser of an enum (const-string, 0x1a)."""
    for i in range(u4(0x60)):
        c = u4(0x64) + 32 * i
        if types[u4(c)] != cls: continue
        o = u4(c + 24); n = []
        for _ in range(4): v, o = leb(o); n.append(v)
        for _ in range(n[0] + n[1]): _, o = leb(o); _, o = leb(o)
        m = 0
        for _ in range(n[2]):
            a, o = leb(o); _, o = leb(o); code, o = leb(o); m += a
            if string(u4(u4(0x5c) + 8 * m + 4)) == '<clinit>':
                k = u4(code + 12); ins = [u2(code + 16 + 2 * j) for j in range(k)]
                return {string(ins[j + 1]) for j in range(k - 1) if ins[j] & 255 == 0x1a and ins[j + 1] < u4(0x38)}
    sys.exit(f'{cls} not found')
P = 'Lcom/sec/android/sdhms/thermal/'
rules = constants(P + 'overheatcontrol/overheatcomplex/OverheatComplexType;')
temps = constants(P + 'siop/Temperature;'); comps = constants(P + 'siop/ComponentInfo;')
text = open(path, encoding='utf-8').read(); root = E.fromstring(text); drop = []; bad = []
tokens = lambda v: re.findall(r'[A-Za-z_]\w*', v)
for c in root.iterfind('overheatcontrol/complex'):
    for e in c:
        if e.tag not in rules: drop.append((e.tag, rf'[ \t]*<{e.tag}\b[^>]*/>[ \t]*\r?\n'))
        else: bad += [f'{e.tag} formula {t}' for t in tokens(e.get('formula', '')) if t not in temps]
for e in root.iterfind('modelsettings/temperatures/temp'):
    t = e.get('type')
    if t not in temps: drop.append((t, rf'[ \t]*<temp\s+type="{re.escape(t)}"[^>]*/>[ \t]*\r?\n'))
gone = {n for n, _ in drop}
for e in root.iter():
    for t in tokens(e.get('tempType', '')) + (tokens(e.get('type', '')) if e.tag == 'Skin' else []):
        if t not in temps: bad.append(f'{e.tag} uses sensor {t}')
for e in root.iterfind('components/component'):
    bad += [f'component {t}' for t in e.get('name', '').split('+') if t not in comps and e.get('name') not in comps]
if out and not bad:
    for n, rx in drop:
        text, k = re.subn(rx, '', text)
        if k != 1: sys.exit(f'{n}: expected one line, found {k}')
        print(f'  removed {n}')
    E.fromstring(text); open(out[0], 'w', encoding='utf-8', newline='').write(text); drop = []
print(f'{path}: ' + (f'NOT accepted: {bad + [n for n, _ in drop]}' if bad or drop else 'accepted'))
sys.exit(bool(bad or drop))
