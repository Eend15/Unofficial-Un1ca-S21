#!/usr/bin/env python3
"""Check that vendor ELF files resolve their libraries and strong symbols.

usage: check_elf.py BITS VENDOR SYSTEM_LIB VNDK_LIB RUNTIME_LIB [EXTRA_LIB...]
Only DT_NEEDED links are followed; dlopen() targets are covered because every
vendor library is also checked as a starting point.
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

bits, vendor, syslib, vndk, runtime, *extra = sys.argv[1:]
cls, lib = (2, 'lib64') if bits == '64' else (1, 'lib')
vdirs = [f'{vendor}/{lib}', f'{vendor}/{lib}/hw', f'{vendor}/{lib}/egl']
sdirs = [runtime + '/bionic', runtime, syslib, *extra]

def is_elf(p):
    if os.path.islink(p) or not os.path.isfile(p):
        return False
    with open(p, 'rb') as f:
        h = f.read(5)
    return h[:4] == b'\x7fELF' and h[4] == cls

def info(p):
    o = subprocess.run(['readelf', '-W', '-d', '--dyn-syms', p], capture_output=True, text=True, errors='replace').stdout
    need = re.findall(r'\(NEEDED\).*\[(.+?)\]', o)
    und, dfn = set(), set()
    for l in o.splitlines():
        w = l.replace('<OS specific>: 10', 'IFUNC').split()
        if len(w) >= 8 and w[0].endswith(':') and w[0][:-1].isdigit():
            n = w[7].split('@')[0]
            if w[6] == 'UND':
                if w[4] == 'GLOBAL': und.add(n)
            else: dfn.add(n)
    return need, und, dfn

def find(n, frm):
    order = [('system', d) for d in sdirs] if frm == 'system' else \
            [('vendor', d) for d in vdirs] + [('vndk', vndk)] + [('system', d) for d in sdirs]
    for k, d in order:
        p = f'{d}/{n}'
        if os.path.islink(p) and os.readlink(p).startswith('/vendor/'):
            p = vendor + os.readlink(p)[7:]
        if os.path.isfile(p): return k, p
    return None, None

files = [os.path.join(b, f) for b, _, fs in os.walk(vendor) for f in fs if is_elf(os.path.join(b, f))]
libs = [os.path.join(b, f) for d in [vndk, *sdirs] for b, _, fs in os.walk(d) for f in fs if is_elf(os.path.join(b, f))]
with ThreadPoolExecutor(12) as ex:
    I = dict(zip(files + libs, ex.map(info, files + libs)))
bad_lib, bad_sym, bins = {}, {}, 0
for f in files:
    seen, q, defs, miss = {f}, [(f, 'vendor')], set(), set()
    while q:
        p, k = q.pop()
        need, _, d = I.get(p) or I.setdefault(p, info(p))
        defs |= d
        for n in need:
            kk, x = find(n, k)
            if not x: miss.add(f'{n} (needed by {os.path.basename(p)})')
            elif x not in seen: seen.add(x); q.append((x, kk))
    if miss: bad_lib[f] = miss
    else:
        u = {s for s in I[f][1] if s not in defs}
        if u: bad_sym[f] = u
print(f'{bits}-bit: {len(files)} vendor files checked, {len(bad_lib)} with missing libraries, {len(bad_sym)} with missing symbols')
for t, b in (('LIB', bad_lib), ('SYM', bad_sym)):
    for f, s in sorted(b.items()):
        print(f'{t} {f[len(vendor):]}: {", ".join(sorted(s)[:5])}{" ..." if len(s) > 5 else ""}')
