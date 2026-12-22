#!/usr/bin/env python3
"""UN1CA's __floating_feature module for the staged p3s build.

usage: floating_features.py MODULE_CUSTOMIZE_SH SOURCE.xml TARGET.xml OUT.xml KEEP.txt [SFF.sh...]
Same rules and the same lists (read from the module): hardware features come from the target, blacklisted ones
stay as in the source, deprecated ones are not added. The lists predate Android 17, so a source feature that would
be deleted without being named in KEEP.txt ("NAME keep|delete reason") is an error.
"""
import re, sys, xml.etree.ElementTree as E
module, src, tgt, out, keepfile, *custom = sys.argv[1:]
sh = open(module, encoding='utf-8').read()
def names(var): return [l for m in re.findall(rf'^{var}\+?="\n(.*?)^"', sh, re.S | re.M) for l in m.split('\n') if l and not l.startswith('#')]
deprecated, blacklist = set(names('DEPRECATED')), set(names('BLACKLIST'))
fallback = dict(l.split('=', 1) for l in names('FALLBACK'))
fallback = {k: re.sub(r'\$\{\w+:-(\w+)\}', '120', v) for k, v in fallback.items()}   # TARGET_LCD_CONFIG_HFR_DEFAULT_REFRESH_RATE
assert len(deprecated) > 20 and len(blacklist) > 60 and len(fallback) > 10
load = lambda p: {e.tag: (e.text or '') for e in E.parse(p).getroot()}
s, t = load(src), load(tgt)
keep = {}
for l in open(keepfile, encoding='utf-8'):
    if l.strip() and not l.startswith('#'): n, what, *_ = l.split(); keep['SEC_FLOATING_FEATURE_' + n] = what
r, unknown, log = dict(s), [], []
for k in s:
    if k in blacklist: continue
    v = t.get(k) or fallback.get(k)
    if v: r[k] = v
    elif keep.get(k) == 'delete': del r[k]
    elif keep.get(k) != 'keep': unknown.append(k)
for k, v in t.items():
    if v and k not in s and k not in blacklist | deprecated: r[k] = v
for f in custom:
    for l in open(f, encoding='utf-8'):
        l = l.strip()
        if not l or l.startswith('#'): continue
        k, v = l.split('=', 1); assert k.startswith('SEC_FLOATING_FEATURE_')
        if v: r[k] = v
        else: r.pop(k, None)
for k in sorted(set(s) | set(r)):
    if s.get(k) != r.get(k): log.append(f'  {k[21:]}: {s.get(k, "-")} -> {r.get(k, "removed")}')
print('\n'.join(log)); print(f'{len(log)} changes')
if unknown: sys.exit('not decided: ' + ' '.join(k[21:] for k in unknown))
esc = lambda v: v.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<SecFloatingFeatureSet>\n' + ''.join(f'    <{k}>{esc(v)}</{k}>\n' for k, v in r.items()) + '</SecFloatingFeatureSet>\n')
assert load(out) == r
