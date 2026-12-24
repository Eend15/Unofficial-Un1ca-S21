#!/usr/bin/env python3
"""Add "Battery health" to the battery page of Samsung's Device care app; it opens Samsung's own page with health, charge cycles and dates.
usage: battery_page_res.py DEVICE_CARE.apk OUT.apk SETTINGS.apk FRAMEWORK_APK WORK      env: APKTOOL. OUT is not signed: edit_code does that next.
The word comes from Samsung's Settings app, in every language that both apps have."""
import glob, os, re, subprocess, sys
src, out, settings, fwapk, w = sys.argv[1:]; A = ['java', '-Xmx6g', '-jar', os.environ['APKTOOL']]
def run(*c):
    r = subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode: sys.exit('FAILED %s\n%s' % (' '.join(c[:8]), r.stdout[-4000:]))
fw, a, b = w + '/fw', w + '/care', w + '/settings'; os.makedirs(fw, exist_ok=True)
run(*A, 'if', '-p', fw, fwapk); run(*A, 'd', '-s', '-f', '-p', fw, '-o', a, src); run(*A, 'd', '-s', '-f', '-p', fw, '-o', b, settings)
n = 0
for f in glob.glob(b + '/res/values*/strings.xml'):
    d = a + '/res/' + os.path.basename(os.path.dirname(f)); m = re.search(r'<string name="device_info_battery_health">(.*?)</string>', open(f, encoding='utf-8').read())
    if m and os.path.isdir(d): open(d + '/unica_strings.xml', 'w', encoding='utf-8').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <string name="unica_battery_health">%s</string>\n</resources>\n' % m.group(1)); n += 1
assert os.path.exists(a + '/res/values/unica_strings.xml')
p = a + '/res/xml/preference_battery_settings.xml'; q = open(p, encoding='utf-8').read()
x = re.search(r'\n[^\n]*android:key="@string/key_battery_main_charging_settings"[^\n]*/>', q); assert x
q = q[:x.end()] + '''
        <androidx.preference.PreferenceScreen android:persistent="false" android:title="@string/unica_battery_health" android:key="unica_battery_health">
            <intent android:action="com.samsung.settings.BATTERY_INFORMATION" android:targetPackage="com.android.settings" android:targetClass="com.android.settings.Settings$BatteryInfoActivity" />
        </androidx.preference.PreferenceScreen>''' + q[x.end():]
open(p, 'w', encoding='utf-8').write(q); run(*A, 'b', '-p', fw, '-o', out, a); print('battery health in', n, 'languages')
