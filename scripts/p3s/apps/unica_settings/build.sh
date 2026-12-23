#!/usr/bin/env bash
# usage: build.sh UNICA_SETTINGS_RES OUT.apk WORK   (env: BUILD_TOOLS, ANDROID_JAR, P3S_KEY)
# The texts that UN1CA already has, translations included, come from unica/mods/settings.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); src=$1 out=$2 w=$3; mkdir -p "$w/res/drawable" "$w/cls" "$w/stub"; cp -r "$here/res/." "$w/res/"; cp "$src/drawable/sec_ic_settings_unica.xml" "$w/res/drawable/ic_unica.xml"
python3 -I - "$here" "$src" "$w/res" <<'PY'
import glob, os, re, sys
here, src, res = sys.argv[1:]
need = set(re.findall(r'\bunica_\w+', ' '.join(re.findall(r'R\.string\.\w+', open(here + '/MainActivity.java').read())) + open(here + '/AndroidManifest.xml').read().replace('unica_settings"', '"')))
need = {n for n in need if not n.startswith('ic_')} | {'unica_settings_title'}
base = None
for f in sorted(glob.glob(src + '/values*/strings.xml')):
    d = os.path.basename(os.path.dirname(f)); t = open(f, encoding='utf-8').read()
    have = {m.group(1): m.group(0) for m in re.finditer(r'<string name="(\w+)">.*?</string>', t, re.S)}
    keep = [have[n] for n in sorted(need) if n in have]
    if d == 'values': assert len(keep) == len(need), need - set(have)
    if keep and d != 'values-nl':
        os.makedirs(f'{res}/{d}', exist_ok=True); open(f'{res}/{d}/unica.xml', 'w', encoding='utf-8').write('<resources>\n' + '\n'.join(keep) + '\n</resources>\n')
PY
# colours the icon refers to
if grep -q '@color/' "$w/res/drawable/ic_unica.xml"; then cp "$src/values/colors.xml" "$w/res/values/colors.xml"; fi
"$BUILD_TOOLS/aapt2" compile --dir "$w/res" -o "$w/res.zip"
"$BUILD_TOOLS/aapt2" link -I "$ANDROID_JAR" --manifest "$here/AndroidManifest.xml" --min-sdk-version 35 --target-sdk-version 34 --version-code 1 --version-name 1.0 --java "$w/gen" -o "$w/a.apk" "$w/res.zip"
javac -nowarn --release 17 -cp "$ANDROID_JAR" -d "$w/stub" "$here/SystemProperties.java"
javac -nowarn --release 17 -cp "$w/stub:$ANDROID_JAR" -d "$w/cls" "$here/MainActivity.java" $(find "$w/gen" -name R.java)
"$BUILD_TOOLS/d8" --release --min-api 35 --lib "$ANDROID_JAR" --classpath "$w/stub" --output "$w" $(find "$w/cls" -name '*.class')
(cd "$w" && python3 -I -c "import zipfile; z=zipfile.ZipFile('a.apk','a',zipfile.ZIP_DEFLATED); z.write('classes.dex')")
"$BUILD_TOOLS/zipalign" -f -p 4 "$w/a.apk" "$w/b.apk"
"$BUILD_TOOLS/apksigner" sign --key "$P3S_KEY.pk8" --cert "$P3S_KEY.x509.pem" --v1-signing-enabled false --v2-signing-enabled false --v3-signing-enabled true --v4-signing-enabled false --min-sdk-version 35 --alignment-preserved true "$w/b.apk"
cp "$w/b.apk" "$out"
