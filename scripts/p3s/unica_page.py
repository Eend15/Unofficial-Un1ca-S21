#!/usr/bin/env python3
"""Put UN1CA's own settings page (unica/mods/settings/SecSettings.apk) into Samsung's Settings app.
usage: unica_page.py IN.apk OUT.apk MOD_DIR NL_STRINGS FRAMEWORK_APKS(comma) WORK KEYPREFIX      env: APKTOOL, BUILD_TOOLS
Left out: keybox, Play Integrity and Google Photos, which hand forged proof about the phone to a service. The rest of the spoof page is in.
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
drop = re.compile(r'unica_(keybox|pif|gphotos)')
# code
n = len(glob.glob(t + '/classes*.dex')); s5 = '%s/smali_classes%d' % (t, n + 1); c = mod + '/smali_classes4'; skip = re.compile(r'/(keybox|pif|search)/|/GooglePhotos')
# these start switched off (the framework side has the same default: spoof_framework.py)
SWITCH = '''invoke-virtual {p0}, Landroidx/fragment/app/Fragment;->getLayoutInflater()Landroid/view/LayoutInflater;
    move-result-object p1
    const-string p2, "layout"
    const-string v0, "camera_flash_notification_app_picker_header"
    invoke-static {p2, v0}, Lio/mesalabs/unica/utils/Utils;->getResourceId(Ljava/lang/String;Ljava/lang/String;)I
    move-result p2
    const/4 v0, 0x0
    const/4 v1, 0x0
    invoke-virtual {p1, p2, v0, v1}, Landroid/view/LayoutInflater;->inflate(ILandroid/view/ViewGroup;Z)Landroid/view/View;
    move-result-object p1
    iget-object p2, p0, PAGE->mAppPickerView:Landroidx/picker/widget/SeslAppPickerListView;
    invoke-virtual {p2, p1}, Landroidx/picker/widget/SeslAppPickerView;->addHeader(Landroid/view/View;)V
    const-string p2, "id"
    const-string v0, "main_switch_bar"
    invoke-static {p2, v0}, Lio/mesalabs/unica/utils/Utils;->getResourceId(Ljava/lang/String;Ljava/lang/String;)I
    move-result p2
    invoke-virtual {p1, p2}, Landroid/view/View;->requireViewById(I)Landroid/view/View;
    move-result-object p1
    check-cast p1, Lcom/android/settings/widget/SettingsMainSwitchBar;
'''
OFF = {'HideMyApplistFragment.smali': [(r'(const-string(?:/jumbo)? v\d, "unica_hma"\s+const/4 v\d, )0x1', 1)],
       'HideMyApplistPreferenceController.smali': [(r'(const-string(?:/jumbo)? v\d, "unica_hma"\s+const/4 v\d, )0x1', 3)],
       'GamesPropsPreferenceController.smali': [(r'(const-string(?:/jumbo)? \w+, "persist\.sys\.unica\.gamehooks"\s+const/4 \w+, )0x1', 1)]}
k = 0
for b, _, fs in os.walk(c):
    for f in fs:
        p = os.path.join(b, f)
        if skip.search(p): continue
        q = rd(p)
        if f == 'SpoofSettingsFragment.smali':        # the two controllers it makes itself belong to parts that are left out
            q, z = re.subn(r'(?s)new-instance v1, Lio/mesalabs/unica/settings/(?:keybox|pif)/.*?invoke-virtual \{v0, v1\}, Ljava/util/ArrayList;->add\(Ljava/lang/Object;\)Z\n', '', q); assert z == 2, z
        if f in ('HideMyApplistFragment$$ExternalSyntheticLambda0.smali', 'HideDeveloperStatusFragment$$ExternalSyntheticLambda0.smali'):
            u = re.findall(r'(?m)^ *iget (v\d+), v\d+, Landroid/content/pm/ApplicationInfo;->uid:I$', q); assert len(u) == 1, (f, u)   # Android 17 wants the user, not the app
            a = re.search(r'(?m)^ *iget %s, v\d+, Landroid/content/pm/ApplicationInfo;->uid:I\n' % u[0], q); q = q[:a.end()] + '\n    invoke-static {%s}, Landroid/os/UserHandle;->getUserId(I)I\n\n    move-result %s\n' % (u[0], u[0]) + q[a.end():]
        if f in ('HideMyApplistFragment.smali', 'HideDeveloperStatusFragment.smali'):      # the switch above the list is no longer part of the activity: put it on top of the list, as Samsung does
            q, z = re.subn(r'invoke-virtual \{p0\}, Landroidx/fragment/app/Fragment;->getActivity\(\)[^\n]*\s+move-result-object p1\s+check-cast p1, Lcom/android/settings/SettingsActivity;\s+iget-object p1, p1, Lcom/android/settings/SettingsActivity;->mMainSwitch:[^\n]*\n',
                lambda m: SWITCH.replace('PAGE', re.search(r'(?m)^\.class .*(L\S+;)$', q).group(1)), q); assert z == 1, (f, z)
        for o, z in OFF.get(f, ()): assert len(re.findall(o, q)) == z, (f, o); q = re.sub(o, r'\g<1>0x0', q)
        bad = re.search(r'Lio/mesalabs/unica/settings/(keybox|pif)/', q); assert not bad, p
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
wr(t + '/res/values-nl/unica_strings.xml', rd(nl)); wr(t + '/res/values/unica_own_strings.xml', rd(os.path.dirname(os.path.abspath(nl)) + '/strings.xml'))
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
# our own line on the first page: battery health, opens Samsung's battery page
me = os.path.dirname(os.path.abspath(nl)); shutil.copyfile(me + '/BatteryHealthPreferenceController.smali', s5 + '/io/mesalabs/unica/settings/BatteryHealthPreferenceController.smali')
p = t + '/res/xml/unica_top_settings.xml'; q = rd(p); a = re.search(r'\n[^\n]*android:key="unica_device_name"[^\n]*', q).group(0); wr(p, q.replace(a, a + '\n    <Preference android:title="@string/unica_battery_health_title" android:key="unica_battery_health" android:summary="@string/summary_placeholder" android:fragment="com.samsung.android.settings.deviceinfo.batteryinfo.SecBatteryInfoFragment" settings:controller="io.mesalabs.unica.settings.BatteryHealthPreferenceController" />', 1))
# manifest
m = rd(mod + '/AndroidManifest.xml'); acts = [x for x in re.findall(r'<activity\b.*?</activity>', m, re.S) ]; print(len(acts), 'activities:', re.findall(r'Settings\$Unica\w+', ' '.join(acts)))
p = t + '/AndroidManifest.xml'; q = rd(p); assert q.count('</application>') == 1 and acts; wr(p, q.replace('</application>', '\n'.join(acts) + '\n    </application>'))
run(*A, 'b', '-p', fw, '-j', '8', '-o', w + '/b.apk', t)
run(bt + '/zipalign', '-f', '-p', '4', w + '/b.apk', w + '/a.apk')
run(bt + '/apksigner', 'sign', '--key', key + '.pk8', '--cert', key + '.x509.pem', '--v1-signing-enabled', 'false', '--v2-signing-enabled', 'false', '--v3-signing-enabled', 'true', '--v4-signing-enabled', 'false', '--min-sdk-version', '35', '--alignment-preserved', 'true', w + '/a.apk')
shutil.copyfile(w + '/a.apk', out); print(k, 'classes added; wrote', out, os.path.getsize(out))
