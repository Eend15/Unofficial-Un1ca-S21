#!/usr/bin/env python3
"""Write only the changed 1 MiB blocks between two images, for a fast fix over USB.

usage: make_delta.py OLD NEW OUTDIR NAME
Creates NAME.delta (blocks back to back) and NAME.apply.sh, which checks the
partition's current content before writing and the result after.
"""
import hashlib, os, sys
old, new, out, name = sys.argv[1:]
B = 1 << 20
size = os.path.getsize(new)
if size % 4096: sys.exit('image size is not a multiple of 4096')
ho, hn, runs, n = hashlib.sha256(), hashlib.sha256(), [], 0
with open(old, 'rb') as o, open(new, 'rb') as w, open(f'{out}/{name}.delta', 'wb') as d:
    osize = os.path.getsize(old); i = 0
    while i * B < max(size, osize):
        a, b = o.read(B), w.read(B); ho.update(a); hn.update(b)
        if b and a != b:
            b = b.ljust(B, b'\0') if i * B + B <= size else b
            d.write(b)
            if runs and runs[-1][0] + runs[-1][1] == i: runs[-1][1] += 1
            else: runs.append([i, 1])
            n += 1
        i += 1
def whole(s): return f'$(( ({s} + {B - 1}) / {B} ))'
with open(f'{out}/{name}.apply.sh', 'w', newline='\n') as f:
    f.write(f'''#!/sbin/sh
# usage: sh {name}.apply.sh TARGET DELTA
T=$1 D=$2
part() {{ dd if=$T bs=4096 count=$1 2>/dev/null | sha256sum | cut -d' ' -f1; }}
if [ -b $T ]; then blockdev --setrw $T; [ $(blockdev --getsize64 $T) -ge {size} ] || {{ echo "TOO SMALL"; exit 1; }}; fi
[ "$(part {osize // 4096})" = {ho.hexdigest()} ] || {{ echo "UNEXPECTED CONTENT, nothing written"; exit 1; }}
''')
    pos = 0
    for start, count in runs:
        f.write(f'dd if=$D of=$T bs={B} skip={pos} seek={start} count={count} conv=notrunc 2>/dev/null || {{ echo "WRITE FAILED"; exit 1; }}\n'); pos += count
    f.write(f'sync; [ "$(part {size // 4096})" = {hn.hexdigest()} ] && echo APPLIED || {{ echo "VERIFY FAILED"; exit 1; }}\n')
print(f'{name}: {n} changed MiB of {size // B}, {len(runs)} runs')
