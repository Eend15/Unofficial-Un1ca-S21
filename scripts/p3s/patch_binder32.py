#!/usr/bin/env python3
"""Teach the 32-bit Android 15 libbinder the command numbers of Android 17's service manager.

usage: patch_binder32.py OLD32.so NEW64.so OUT.so
The donor has no 32-bit libraries, so 32-bit vendor programs (the video encoder, media.codec) use this phone's own libbinder.
Android 16/17 added getService2 and checkService2, which moved every later command. Without this change each lookup by
media.codec fails after 5 seconds while it holds the lock for camera frames, and the camera stops after every recording.
Both number tables are read from the libraries themselves; anything unexpected stops the build."""
import re, subprocess, sys

def table(path, thumb):
    out = subprocess.run(['readelf', '-Ws', '--dyn-syms', path], capture_output=True, text=True, check=True).stdout
    found = {}
    for l in out.splitlines():
        p = l.split()
        m = len(p) > 7 and p[3] == 'FUNC' and p[6] != 'UND' and re.match(r'_ZN7android2os16BpServiceManager\d+([a-z]\w*?)E(.*)', p[7])
        if not m: continue
        a, n = int(p[1], 16) & ~1, int(p[2], 0)
        d = subprocess.run(['llvm-objdump', '-d', '--no-show-raw-insn', f'--start-address={a}', f'--stop-address={a + n}'] +
                           (['--triple=thumbv7a-linux-gnueabi'] if thumb else []) + [path], capture_output=True, text=True, check=True).stdout
        d = [x.replace('\t', ' ') for x in d.splitlines()]; hits = []
        for i, x in enumerate(d):
            if re.search(r' blx +r\d' if thumb else r' blr +x', x):
                for y in reversed(d[max(0, i - 14):i]):
                    g = re.match(r' *([0-9a-f]+): +movs? +[rw]1, *#(0x[0-9a-f]+)', y)
                    if g: hits.append((int(g[1], 16), int(g[2], 16))); break
        assert len(hits) == 1, (path, m[1], hits)
        # std::string, sp<> and ConnectionInfo are written the same in both; compare the arguments too.
        found[m[1]] = (hits[0], m[2])
    return found

old, new, out = sys.argv[1:4]
o, n = table(old, True), table(new, False)
assert len(o) == 14 and not set(o) - set(n), sorted(o)
data = bytearray(open(old, 'rb').read())
seg = [l.split() for l in subprocess.run(['readelf', '-lW', old], capture_output=True, text=True, check=True).stdout.splitlines() if l.strip().startswith('LOAD')]
def off(v):
    r = [int(s[1], 16) + v - int(s[2], 16) for s in seg if int(s[2], 16) <= v < int(s[2], 16) + int(s[4], 16)]
    assert len(r) == 1; return r[0]
changed = 0
for name, (((va, code), args)) in sorted(o.items(), key=lambda x: x[1][0][1]):
    (_, want), args2 = n[name]
    assert args == args2, (name, args, args2)
    f = off(va); assert data[f:f + 2] == bytes([code, 0x21]), (name, data[f:f + 2].hex())   # movs r1, #code
    data[f] = want; changed += code != want; print(f'  {name}: {code} -> {want}')
assert changed == 13, changed
open(out, 'wb').write(data)
