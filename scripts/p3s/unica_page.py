#!/usr/bin/env python3
"""Put UN1CA's own settings page (unica/mods/settings/SecSettings.apk) into Samsung's Settings app.
usage: unica_page.py IN.apk OUT.apk MOD_DIR NL_STRINGS FRAMEWORK_APKS(comma) WORK KEYPREFIX      env: APKTOOL, BUILD_TOOLS
Left out: the spoofing page (keybox, Play Integrity, hidden apps, hidden developer status), Google Photos and games: they report another device or state.
Samsung's code (dex files) is copied unchanged; UN1CA's code goes into a new dex file."""
import glob, os, re, shutil, subprocess, sys
src, out, mod, nl, fws, w, key = sys.argv[1:]; bt = os.environ['BUILD_TOOLS']; A = ['java', '-Xmx6g', '-jar', os.environ['APKTOOL']]
def run(*c):
    r = subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode: sys.exit('FAILED %s\n%s' % (' '.join(c[:8]), r.stdout[-4000:]))
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, t): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)
fw, t = w + '/fw', w + '/t'; os.makedirs(fw)
for f in fws.split(','): run(*A, 'if', '-p', fw, f)
run(*A, 'd', '-s', '-f', '-p', fw, '-j', '8', '-o', t, src)
drop = re.compile(r'unica_(keybox|pif|hma|hide_dev|gphotos|games|spoof)|settings_ic_spoof|ic_unica_settings_spoof')
# code
n = len(glob.glob(t + '/classes*.dex')); s5 = '%s/smali_classes%d' % (t, n + 1); c = mod + '/smali_classes4'; skip = re.compile(r'/(hma|keybox|pif|spoof|search)/|/(GamesProps|GooglePhotos)|Settings\$Unica(Spoof|HideDev|HMA)')
k = 0
for b, _, fs in os.walk(c):
    for f in fs:
        p = os.path.join(b, f)
        if skip.search(p): continue
        q = rd(p); bad = re.search(r'Lio/mesalabs/unica/settings/(hma|keybox|pif|spoof)/', q); assert not bad, p
        # two options only show when UN1CA's framework class exists; here that code is inside an existing class (options_framework.py)
        q = q.replace('"io.mesalabs.unica.FloatingFeatureHooks"', '"com.samsung.android.feature.SemFloatingFeature"')
        # in this app these four return nothing (UN1CA's code never uses the result)
        q = re.sub(r'(AlertDialog\$Builder;->set(?:Title|Message|PositiveButton|NegativeButton)\([^)]*\))Landroidx/appcompat/app/AlertDialog\$Builder;(?!\s*move-result)', r'\1V', q)
        if f == 'UnicaSettingsFragment$1.smali':      # the menu callback has to answer whether it handled the click
            assert q.count('onMenuItemClick(Landroid/view/MenuItem;)V') == 1; q = q.replace('onMenuItemClick(Landroid/view/MenuItem;)V', 'onMenuItemClick(Landroid/view/MenuItem;)Z')
            h, r_ = q.split('onMenuItemClick(', 1); assert r_.count('return-void') == 1; q = h + 'onMenuItemClick(' + r_.replace('return-void', 'const/4 p0, 0x1\n\n    return p0')
        wr(s5 + '/' + os.path.relpath(p, c), q); k += 1
# texts, colours, ids: in files of their own
for f in glob.glob(mod + '/res/values*/*.xml'):
    d = os.path.basename(os.path.dirname(f)); keep = [m.group(0) for m in re.finditer(r'<(string|color|id) name="[^"]+"(?:\s*/>|>.*?</\1>)', rd(f), re.S) if not drop.search(m.group(0).split('>')[0])]
    if keep: wr('%s/res/%s/unica_%s' % (t, d, os.path.basename(f)), '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    ' + '\n    '.join(keep) + '\n</resources>\n')
wr(t + '/res/values-nl/unica_strings.xml', rd(nl))
# pictures and pages
for f in glob.glob(mod + '/res/*/*'):
    r = os.path.relpath(f, mod); d = t + '/' + r
    if '/values' in r or drop.search(r): continue
    if os.path.exists(d):       # first line: sed address with the place, rest: text to add
        a, body = rd(f).split('\n', 1); key_ = re.fullmatch(r'/(\w+)/a', a).group(1); L = rd(d).split('\n'); at = [i for i, x in enumerate(L) if key_ in x]; assert len(at) == 1, (r, a, at)
        L.insert(at[0] + 1, body.rstrip('\n')); wr(d, '\n'.join(L)); print('changed', r)
    elif r.endswith('.xml'):
        q = '\n'.join(x for x in rd(f).split('\n') if not (drop.search(x) and 'android:key=' in x)); assert not drop.search(q), r
        q = re.sub(r'(\s*<com\.samsung\.android\.settings\.widget\.SecInsetCategoryPreference />)+(\s*</PreferenceScreen>)', r'\2', q)
        # the search of this app only lists a page by its own name when the screen has a key
        if '<PreferenceScreen ' in q and 'android:key=' not in re.search(r'<PreferenceScreen [^>]*>', q).group(0): q = q.replace('<PreferenceScreen ', '<PreferenceScreen android:key="%s_screen" ' % os.path.basename(f)[:-4], 1); print('screen key', r)
        wr(d, q)
    else: os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(f, d)
# manifest
m = rd(mod + '/AndroidManifest.xml'); acts = [x for x in re.findall(r'<activity\b.*?</activity>', m, re.S) if not re.search(r'Unica(Spoof|HideDev|HMA)', x)]; print(len(acts), 'activities:', re.findall(r'Settings\$Unica\w+', ' '.join(acts)))
p = t + '/AndroidManifest.xml'; q = rd(p); assert q.count('</application>') == 1 and acts; wr(p, q.replace('</application>', '\n'.join(acts) + '\n    </application>'))
run(*A, 'b', '-p', fw, '-j', '8', '-o', w + '/b.apk', t)
run(bt + '/zipalign', '-f', '-p', '4', w + '/b.apk', w + '/a.apk')
run(bt + '/apksigner', 'sign', '--key', key + '.pk8', '--cert', key + '.x509.pem', '--v1-signing-enabled', 'false', '--v2-signing-enabled', 'false', '--v3-signing-enabled', 'true', '--v4-signing-enabled', 'false', '--min-sdk-version', '35', '--alignment-preserved', 'true', w + '/a.apk')
shutil.copyfile(w + '/a.apk', out); print(k, 'classes added; wrote', out, os.path.getsize(out))
