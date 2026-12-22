#!/usr/bin/env python3
"""Check SELinux context files for duplicates and unknown types, and prepare the
policy for an older host secilc (drops only netlink_xperm and nlmsg xperm rules).

usage: check_contexts.py SYSTEM PRODUCT VENDOR ODM OUTDIR
"""
import collections, os, re, sys
system, product, vendor, odm, out = sys.argv[1:]
dirs = [('plat', system), ('system_ext', system + '/system_ext'), ('product', product), ('vendor', vendor), ('odm', odm)]
dirs = [(n, d + '/etc/selinux') for n, d in dirs]
S, E, N = dirs[0][1], dirs[1][1], dirs[3][1]
types = set()
for f in (S + '/plat_sepolicy.cil', S + '/mapping/30.0.cil', E + '/system_ext_sepolicy.cil', E + '/mapping/30.0.cil',
          dirs[2][1] + '/product_sepolicy.cil', N + '/plat_pub_versioned.cil', N + '/vendor_sepolicy.cil', dirs[4][1] + '/odm_sepolicy.cil'):
    if os.path.exists(f): types |= set(re.findall(r'^\((?:type|typealias) ([\w.-]+)\)', open(f, errors='replace').read(), re.M))
fail = 0
for kind in ('property', 'file', 'service', 'hwservice', 'keystore2_key', 'seapp'):
    seen, unknown = collections.defaultdict(list), set()
    for n, d in dirs:
        f = f'{d}/{n}_{kind}_contexts'
        if not os.path.exists(f): continue
        for l in open(f, errors='replace'):
            w = l.split('#')[0].split()
            if not w: continue
            if kind == 'seapp':
                key = ' '.join(sorted(x for x in w if x.split('=')[0] not in ('domain', 'type', 'levelFrom', 'level')))
                ts = [x.split('=')[1] for x in w if x.split('=')[0] in ('domain', 'type')]
            else:
                key = (w[0], 'exact' in w[2:]) if kind == 'property' else (w[0], w[1] if len(w) == 3 else '')
                ts = re.findall(r'u:object_r:([\w.-]+):', l)
            seen[key].append((n, ' '.join(ts))); unknown |= {t for t in ts if t not in types}
    dup = {k: v for k, v in seen.items() if len(v) > 1}
    fatal = unknown or (dup and kind in ('property', 'seapp'))
    fail |= bool(fatal)
    print(f'{kind}: {len(seen)} entries, {len(dup)} duplicates, unknown types: {sorted(unknown) or "none"}')
    for k, v in dup.items(): print('   ', k, v)
os.makedirs(out, exist_ok=True)
for f in (S + '/plat_sepolicy.cil', E + '/system_ext_sepolicy.cil'):
    with open(f'{out}/{os.path.basename(f)}', 'w') as o:
        for l in open(f):
            if not re.match(r'\s*\((policycap netlink_xperm\)|(allowx|neverallowx|auditallowx|dontauditx) .*\(nlmsg )', l): o.write(l)
sys.exit(fail)
