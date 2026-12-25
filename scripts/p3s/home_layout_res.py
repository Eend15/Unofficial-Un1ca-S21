#!/usr/bin/env python3
"""Put the owner's home screen layout into Samsung's launcher as the default. Only that one compiled file changes in the APK.
usage: home_layout_res.py LAUNCHER.apk OUT.apk LAYOUT.xml FRAMEWORK_APK WORK      env: APKTOOL, BUILD_TOOLS. OUT is not signed: edit_code does that next."""
import os, re, subprocess, sys, zipfile
src, out, layout, fwapk, w = sys.argv[1:]; A = ['java', '-Xmx6g', '-jar', os.environ['APKTOOL']]
def run(*c):
    r = subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode: sys.exit('FAILED %s\n%s' % (' '.join(c[:8]), r.stdout[-4000:]))
    return r.stdout
NAME = 'xml/default_workspace'
def path(apk):
    t = run(os.environ['BUILD_TOOLS'] + '/aapt2', 'dump', 'resources', apk)
    m = re.search(r'resource 0x[0-9a-f]+ ' + NAME + r'(?: PUBLIC)?\n((?:\s+\([^\n]*\n)+)', t); assert m, 'no ' + NAME
    p = re.findall(r'\(file\) (\S+)', m.group(1)); assert len(p) == 1, p
    return p[0]
fw, a, b = w + '/fw', w + '/home', w + '/home.apk'; os.makedirs(fw, exist_ok=True)
run(*A, 'if', '-p', fw, fwapk); run(*A, 'd', '-s', '-f', '-p', fw, '-o', a, src)
open(a + '/res/' + NAME + '.xml', 'w').write(open(layout).read()); run(*A, 'b', '-p', fw, '-o', b, a)
new = zipfile.ZipFile(b).read(path(b)); old = path(src); n = 0
with zipfile.ZipFile(src) as i, zipfile.ZipFile(out, 'w') as o:
    for e in i.infolist():
        d = i.read(e)
        if e.filename == old: d = new; n += 1
        o.writestr(e, d, compress_type=e.compress_type)
assert n == 1; print('default home screen:', old, len(new), 'bytes')
