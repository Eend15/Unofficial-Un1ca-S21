#!/usr/bin/env python3
"""build_rro.py DONOR_DIR STOCK_DIR OUT_DIR [NAMES]
Make the source of a device overlay from two apktool folders: this phone's own values, plus the
software values of the newer donor named in KEEP. Anything in the donor that is not decided here stops the build."""
import glob, os, shutil, sys
import xml.etree.ElementTree as E
donor, stock, out = sys.argv[1:4]
known = set(open(sys.argv[4]).read().split()) if len(sys.argv) > 4 else None   # names that exist in the target package
# Software choices of Android 17 / One UI 9 that have nothing to do with the screen or modem of the donor.
KEEP = {'bool/config_showNavigationBar', 'string/config_defaultWearableSensingService'}
# Donor hardware or region: not present on this phone's own firmware.
DROP = {'array/config_sdrHdrMapHdrNits', 'array/config_sdrHdrMapSdrNits',          # made for a 1700 nit panel
        'bool/config_fillMainBuiltInDisplayCutout', 'dimen/rounded_corner_radius',  # fixed pixels, wrong cutout shape
        'dimen/cover_clear_view_rounded_corner', 'bool/config_cbrs_supported',      # US band
        'array/config_mobile_hotspot_provision_app', 'string/config_mobile_hotspot_provision_app_no_ui',
        'string/config_mobile_hotspot_provision_response',
        'bool/config_enableDisplayCutoutProtection', 'bool/config_enableRoundedCorner', 'dimen/camera_protection_stroke_width'}
def load(d):
    r = {}
    for f in sorted(glob.glob(d + '/res/values/*.xml')):
        if os.path.basename(f) == 'public.xml': continue
        for e in E.parse(f).getroot(): r[(e.get('type') or e.tag).replace('string-array', 'array').replace('integer-array', 'array') + '/' + e.get('name')] = (os.path.basename(f), e)
    return r
d, s = load(donor), load(stock)
unknown = sorted(set(d) - set(s) - KEEP - DROP)
if unknown: sys.exit('not decided: ' + ', '.join(unknown))
gone = sorted(k for k in s if known is not None and k not in known)
for k in gone: del s[k]
if gone: print('  no longer in Android 17: ' + ', '.join(gone))
os.makedirs(out + '/res/values')
for f in ('AndroidManifest.xml', 'apktool.yml'): shutil.copy(f'{donor}/{f}', out)
yml = open(out + '/apktool.yml').read().replace('r12sxxx', 'p3sxxx'); open(out + '/apktool.yml', 'w').write(yml)
if os.path.isdir(stock + '/res/drawable'): shutil.copytree(stock + '/res/drawable', out + '/res/drawable')
files, kept = {}, sorted(k for k in d if k in KEEP and k not in s)
for src in (s, {k: d[k] for k in kept}):
    for f, e in src.values(): files.setdefault(f, []).append(e)
for f, es in files.items():
    root = E.Element('resources'); root.extend(es); E.ElementTree(root).write(f'{out}/res/values/{f}', encoding='utf-8', xml_declaration=True)
print(f'  {os.path.basename(donor)}: {len(s)} own values, {len(kept)} kept from the donor, {len(set(d)-set(s)-set(kept))} dropped')
