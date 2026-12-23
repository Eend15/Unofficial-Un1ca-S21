import os,re,sys,glob
"""Check smali that is added to an app: every class, method and field it uses must exist there, and every abstract method must be filled in.
usage: check_refs.py ADDED_SMALI_DIR DECODED_APP"""
U, T = sys.argv[1:]
idx={}
for d in glob.glob(T+'/smali*'):
    for b,_,fs in os.walk(d):
        for f in fs:
            if f.endswith('.smali'): idx['L'+os.path.relpath(os.path.join(b,f),d)[:-6]+';']=os.path.join(b,f)
cache={}
def info(c):
    if c not in cache:
        t=open(idx[c],encoding='utf-8').read(); s=re.search(r'^\.super (\S+)',t,re.M).group(1)
        cache[c]=(s,re.findall(r'^\.implements (\S+)',t,re.M),set(re.findall(r'^\.method .*?(\S+\(\S*\)\S+)$',t,re.M)),set(m.split(' = ')[0] for m in re.findall(r'^\.field .*?(\S+:\S+)',t,re.M)),re.search(r'^\.class (.*)',t,re.M).group(1))
    return cache[c]
def has(c,m,k):
    if c not in idx: return None if c.startswith('Landroid/') else False
    s,i,ms,fs,_=info(c)
    if m in (ms if k else fs): return True
    r=[has(x,m,k) for x in [s]+i]
    return True if True in r else (None if None in r else False)
bad={}
own=set()
for b,_,fs in os.walk(U):
    for f in fs: own.add('L'+os.path.relpath(os.path.join(b,f),U)[:-6]+';')
for b,_,fs in os.walk(U):
    for f in fs:
        t=open(os.path.join(b,f),encoding='utf-8').read(); me=os.path.relpath(os.path.join(b,f),U)
        for x in re.findall(r'^\.(?:super|implements) (\S+)',t,re.M):
            if x not in own and re.match(r'L(com|androidx)/',x) and x not in idx: bad.setdefault('CLASS '+x,set()).add(me)
        for c,m in re.findall(r'(L[\w/$]+;)->(\S+)',t):
            if c in own or not re.match(r'L(com/(android/settings|samsung/android/settings|google)|androidx)',c): continue
            m=m.rstrip(','); r=has(c,m,'(' in m)
            if c not in idx: bad.setdefault('CLASS '+c,set()).add(me)
            elif r is not True: m = m if r is False else m + '  (framework parent, check)'; bad.setdefault(c+'->'+m,set()).add(me)
# abstract methods of the app's interfaces and parents that the added classes do not fill in
def abstracts(c, seen):
    if c in seen or c not in idx and c not in mine: return set(), set()
    seen.add(c); x = open(idx.get(c) or mine[c], encoding='utf-8').read(); A = set(); D = set()
    for m in re.finditer(r'^\.method (.*?)(\S+\(\S*\)\S+)$', x, re.M): (A if ' abstract ' in ' ' + m.group(1) else D).add(m.group(2))
    for p in re.findall(r'^\.(?:super|implements) (\S+)', x, re.M): a, d = abstracts(p, seen); A |= a; D |= d
    return A, D
mine = {'L' + os.path.relpath(os.path.join(b, f), U)[:-6] + ';': os.path.join(b, f) for b, _, fs in os.walk(U) for f in fs}
for c, p in mine.items():
    if re.search(r'^\.class .*\b(abstract|interface)\b', open(p, encoding='utf-8').read(), re.M): continue
    a, d = abstracts(c, set())
    for m in a - d: bad.setdefault('NOT FILLED IN ' + m, set()).add(p)
for k in sorted(bad): print(k,'  <-',', '.join(sorted(os.path.basename(x) for x in bad[k]))[:170])
print(len(bad),'problems'); sys.exit(1 if bad else 0)
