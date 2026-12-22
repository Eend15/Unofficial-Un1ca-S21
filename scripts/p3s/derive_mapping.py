#!/usr/bin/env python3
"""Carry public type splits made after the vendor's API level into its mapping.

usage: derive_mapping.py STOCK_31 DONOR_31 STOCK_30 OUTPUT
Every member the donor added to X_31_0 is added to X_30_0. Nothing is removed.
"""
import re, sys
stock31, donor31, stock30, out = sys.argv[1:]
def sets(p, v):
    return {m[1]: m[2].split() for m in re.finditer(rf'^\(typeattributeset (\S+)_{v}_0 \(([^()]*)\)\)', open(p).read(), re.M)}
a, b = sets(stock31, 31), sets(donor31, 31)
extra = {k: [t for t in b[k] if t not in a[k]] for k in a.keys() & b.keys()}
n = 0
def fix(m):
    global n
    add = [t for t in extra.get(m[1], []) if t not in m[2].split()]
    if not add: return m[0]
    n += 1
    print(f'  {m[1]}_30_0 += {" ".join(add)}')
    return f'(typeattributeset {m[1]}_30_0 ({m[2]} {" ".join(add)}))'
text = re.sub(r'^\(typeattributeset (\S+)_30_0 \(([^()]*)\)\)', fix, open(stock30).read(), flags=re.M)
open(out, 'w', newline='\n').write(text)
print(f'{out.split("/")[-1]}: {n} sets extended')
