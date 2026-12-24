# UN1CA mods/deknox for Android 17: the Knox SDK, also built into several apps, answers "not supported" for DualDAR, HDM, BLDP and mPOS
import os, re, sys
FILE = os.path.basename(sys.argv[1]); DEX = {'SecSettings.apk': ['classes3.dex'], 'SecSettingsIntelligence.apk': ['classes2.dex']}.get(FILE, 'all')
KEEP = FILE == 'knoxsdk.jar'        # in the boot profile: method numbers must not change
K = 'com/samsung/android/knox/'
def edit(s):
    h = K + 'hdm/HdmManager'
    M = [m.group(1) for m in re.finditer(r'(?m)^\.method (?:(?!constructor|abstract)\S+ )*(\S+\(\S*\)\S+)$', s.read(h)) if '<' not in m.group(1)]; assert len(M) >= 17, M
    for m in M: r = m.split(')')[1]; s.stub(h, m, None if r[0] in 'LV[' else 0 if r == 'Z' else -1, KEEP)
    s.stub(K + 'container/KnoxContainerManager', 'getDualDARPolicy()Lcom/samsung/android/knox/ddar/DualDARPolicy;', None, KEEP)
    s.stub(K + 'ddar/DualDARPolicy', 'getDualDARVersion()Ljava/lang/String;', None, KEEP); s.stub(K + 'ddar/DualDARPolicy', 'isDualDarSupportedForManagedDevice()Z', 0, KEEP)
    for m in ('isBldpEventSupported()Z', 'isMposSupported()Z'): s.stub(K + 'integrity/EnhancedAttestationPolicy', m, 0, KEEP)
