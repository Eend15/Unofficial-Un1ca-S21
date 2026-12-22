#!/usr/bin/env python3
"""Change smali code inside a jar or apk and leave everything else byte for byte as it was.
usage: smali_jar.py IN OUT EDITS.py [--key KEYPREFIX]     (KEYPREFIX.pk8 + KEYPREFIX.x509.pem, needed for apks)
EDITS.py (more than one: separated by commas) defines DEX (the dex files to open) and edit(smali), where smali has:
  smali.replace(class, old, new)            old must occur exactly once (line numbers and blank lines are ignored)
  smali.method(class, 'name(args)ret', body) replaces a whole method body   smali.append(class, text)
Env: APKTOOL (jar), BUILD_TOOLS (dir with zipalign, apksigner), P3S_TMP (work folder)."""
import importlib.util, os, re, shutil, subprocess, sys, tempfile, zipfile
sys.dont_write_bytecode = True
src, dst, script = sys.argv[1:4]
key = sys.argv[sys.argv.index('--key') + 1] if '--key' in sys.argv else None
apktool, bt = os.environ['APKTOOL'], os.environ['BUILD_TOOLS']
assert not src.endswith('.apk') or key, 'an apk needs --key'
mods = []
for p in script.split(","):
    spec = importlib.util.spec_from_file_location("edits", p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); mods.append(m)
DEX = "all" if any(m.DEX == "all" for m in mods) else sorted({n for m in mods for n in m.DEX})
tmp = tempfile.mkdtemp(dir=os.environ.get('P3S_TMP'))
def run(*a):
    r = subprocess.run(a, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode: sys.exit('FAILED: %s\n%s' % (' '.join(a[:6]), r.stdout[-3000:]))
norm = lambda t: '\n'.join(l.strip() for l in t.split('\n') if l.strip() and not l.strip().startswith('.line'))
class Smali:
    changed = 0
    def path(self, c):
        hits = [os.path.join(tmp, 'd', s, c + '.smali') for s in os.listdir(tmp + '/d') if s.startswith('smali')]
        hits = [h for h in hits if os.path.exists(h)]
        assert len(hits) == 1, (c, hits); return hits[0]
    def read(self, c): return norm(open(self.path(c), encoding='utf-8').read())
    def write(self, c, t): open(self.path(c), 'w', encoding='utf-8').write(t + '\n'); self.changed += 1
    def replace(self, c, old, new):
        t, o = self.read(c), norm(old); n = ('\n' + t + '\n').count('\n' + o + '\n')
        assert n == 1, '%s: anchor found %d times: %s' % (c, n, o[:120])
        self.write(c, ('\n' + t + '\n').replace('\n' + o + '\n', '\n' + norm(new) + '\n').strip('\n')); print('edited', c)
    def method(self, c, sig, body):
        t = self.read(c); m = re.findall(r'(?ms)^(\.method[^\n]* %s)\n.*?^\.end method' % re.escape(sig), t)
        assert len(m) == 1, (c, sig, len(m))
        t = re.sub(r'(?ms)^(\.method[^\n]* %s)\n.*?^\.end method' % re.escape(sig), lambda k: k.group(1) + '\n' + norm(body) + '\n.end method', t)
        self.write(c, t); print('method', c, sig)
    def append(self, c, text): self.write(c, self.read(c) + '\n' + norm(text)); print('added to', c)
with zipfile.ZipFile(src) as z:
    alldex = [i.filename for i in z.infolist() if re.fullmatch(r'classes\d*\.dex', i.filename)]
    use = alldex if DEX == "all" else [n for n in alldex if n in DEX]
    ver = {n: z.open(n).read(7)[4:] for n in use}
    with zipfile.ZipFile(tmp + '/in.jar', 'w') as w:       # apktool numbers dex files itself: give it only those to change
        for k, n in enumerate(use): w.writestr('classes%s.dex' % (k + 1 if k else ''), z.read(n))
run('java', '-Xmx3g', '-jar', apktool, 'd', '-r', '-f', '-j', '8', '-o', tmp + '/d', tmp + '/in.jar')
s = Smali()
for m in mods: m.edit(s)
assert s.changed, 'nothing changed'
y = open(tmp + '/d/apktool.yml').read(); sdk = 35 if b'041' in ver.values() else 29      # same dex format as before
y = re.sub(r'(?m)^sdkInfo:\n(  .*\n)*', '', y) + '\nsdkInfo:\n  minSdkVersion: %d\n' % sdk
open(tmp + '/d/apktool.yml', 'w').write(y)
run('java', '-Xmx3g', '-jar', apktool, 'b', '-j', '8', '-o', tmp + '/out.jar', tmp + '/d')
with zipfile.ZipFile(tmp + '/out.jar') as o:
    built = sorted((n for n in o.namelist() if re.fullmatch(r'classes\d*\.dex', n)), key=lambda n: int(re.sub(r'\D', '', n) or 1))
    new = {n: o.read(n) for n in built}
if b'041' in ver.values():                                 # one container held all of them: write them as separate files
    assert use == alldex == ['classes.dex']; names = dict(zip(built, built))
else:
    assert len(built) == len(use), (built, use); names = dict(zip(built, use))
final = {names[b]: new[b] for b in built}; print('dex', {n: (d[4:7].decode(), len(d)) for n, d in final.items()})
with zipfile.ZipFile(src) as z, zipfile.ZipFile(tmp + '/z.zip', 'w') as w:
    done = set()
    def put(i, data):
        n = zipfile.ZipInfo(i.filename, i.date_time); n.compress_type = i.compress_type; n.external_attr = i.external_attr; w.writestr(n, data)
    for i in z.infolist():
        if i.filename in final:
            put(i, final[i.filename]); done.add(i.filename)
            if i.filename == alldex[-1]:
                for n in final:
                    if n not in done and n not in alldex:
                        j = zipfile.ZipInfo(n, i.date_time); j.compress_type = i.compress_type; j.external_attr = i.external_attr; put(j, final[n]); done.add(n)
        else: put(i, z.read(i))
    assert done == set(final), (done, final.keys())
run(bt + '/zipalign', '-f', '-p', '4', tmp + '/z.zip', tmp + '/a.zip')
if key: run(bt + '/apksigner', 'sign', '--key', key + '.pk8', '--cert', key + '.x509.pem', '--v1-signing-enabled', 'false', '--v2-signing-enabled', 'false', '--v3-signing-enabled', 'true', '--v4-signing-enabled', 'false', '--min-sdk-version', '35', '--alignment-preserved', 'true', tmp + '/a.zip')
shutil.copyfile(tmp + '/a.zip', dst); shutil.rmtree(tmp); print('wrote', dst, os.path.getsize(dst))
