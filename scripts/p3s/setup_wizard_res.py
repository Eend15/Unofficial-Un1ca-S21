#!/usr/bin/env python3
"""Texts, pictures and layouts of UN1CA's page in Samsung's setup wizard; code (dex files) is copied unchanged.
usage: setup_wizard_res.py IN.apk OUT.apk MOD_RES_DIR FRAMEWORK.apk WORK KEYPREFIX      env: APKTOOL, BUILD_TOOLS
The ids are fixed because disclaimer-page.patch uses them; this stops when they are not free."""
import glob, os, re, shutil, subprocess, sys
src, out, mod, fwa, w, key = sys.argv[1:]; bt = os.environ['BUILD_TOOLS']; A = ['java', '-Xmx6g', '-jar', os.environ['APKTOOL']]
def run(*c):
    r = subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode: sys.exit('FAILED %s\n%s' % (' '.join(c[:8]), r.stdout[-4000:]))
    return r.stdout
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, t): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)
fw, t = w + '/fw', w + '/t'; os.makedirs(fw); run(*A, 'if', '-p', fw, fwa); run(*A, 'd', '-s', '-f', '-p', fw, '-j', '8', '-o', t, src)
IDS = (('drawable', 'suw_ic_unica', '0x7f0802d3'), ('string', 'disclaimer_unica_description', '0x7f1202cd'))
p = t + '/res/values/public.xml'; q = rd(p); assert q.count('</resources>') == 1
for ty, n, i in IDS: assert i not in q and '"%s"' % n not in q, (n, i); q = q.replace('</resources>', '    <public type="%s" name="%s" id="%s" />\n</resources>' % (ty, n, i))
wr(p, q); k = 0
for f in sorted(glob.glob(mod + '/values*/strings.xml')):
    m = re.findall(r'(?s)<string name="disclaimer_unica_description"[^>]*>.*?</string>', rd(f)); assert len(m) == 1, f
    d = '%s/res/%s/unica_strings.xml' % (t, os.path.basename(os.path.dirname(f))); assert not os.path.exists(d)
    wr(d, '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    %s\n</resources>\n' % m[0]); k += 1
os.makedirs(t + '/res/drawable-xxhdpi', exist_ok=True)
for n in ('suw_ic_unica.webp', 'suw_img_tips.webp'): shutil.copyfile(mod + '/drawable-xxhdpi/' + n, t + '/res/drawable-xxhdpi/' + n)
# picture on the last page
pic = '<ImageView android:layout_gravity="center_horizontal" android:layout_width="match_parent" android:layout_height="wrap_content" android:adjustViewBounds="true" android:src="@drawable/suw_img_tips" android:contentDescription="@null" android:importantForAccessibility="no" />'
for d in ('layout', 'layout-sw600dp'):
    p = '%s/res/%s/outro_activity.xml' % (t, d); q = rd(p); m = re.findall(r'<LinearLayout [^>]*ssw_outro_galaxy_story_margin_top[^>]*>\s*(?=<ScrollView )', q); assert len(m) == 1, (p, len(m)); wr(p, q.replace(m[0], m[0] + pic))
# the "recommended apps" step needs OMCAgent, which this ROM does not have
n = 0
for p in glob.glob(t + '/res/values*/arrays.xml'):
    q, c = re.subn(r'\s*<item>@string/sequenceitem_omcagent_setup(?:_for_fota)?</item>', '', rd(p)); n += c
    if c: wr(p, q)
assert n
run(*A, 'b', '-p', fw, '-j', '8', '-o', w + '/b.apk', t); run(bt + '/zipalign', '-f', '-p', '4', w + '/b.apk', w + '/a.apk')
run(bt + '/apksigner', 'sign', '--key', key + '.pk8', '--cert', key + '.x509.pem', '--v1-signing-enabled', 'false', '--v2-signing-enabled', 'false', '--v3-signing-enabled', 'true', '--v4-signing-enabled', 'false', '--min-sdk-version', '35', '--alignment-preserved', 'true', w + '/a.apk')
r = run(bt + '/aapt2', 'dump', 'resources', w + '/a.apk')
for ty, name, i in IDS: assert re.search(r'resource %s %s/%s\b' % (i, ty, name), r), name
shutil.copyfile(w + '/a.apk', out); print(k, 'languages,', n, 'recommended apps steps removed; wrote', out, os.path.getsize(out))
