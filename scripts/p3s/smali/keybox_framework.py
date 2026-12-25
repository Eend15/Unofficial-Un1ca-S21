# UN1CA mods/keybox: spoof hardware attestation (TrickyStore-equivalent in framework.jar). Adds ~17 UN1CA
# classes (KeyboxImitationHooks, KeyboxUtils, KeyboxDbHelper, KeyboxChainGenerator, KeyboxOperationUtils,
# KeyProviderManager, IKeyboxProvider) and hooks the keystore path (KeyStore2, the two Keystore AIDL proxies,
# EC$Mappings) so an imported Google-signed keybox answers key-attestation requests. The keybox XML is
# supplied by the user at runtime (Import keybox XML); nothing is shipped or embedded here.
import os, tempfile
# DEX "all": the hooked keystore classes are spread across several dexes and their numbering in this port's
# framework.jar is not known statically. "all" decompiles the whole jar (slower) but is correct; new classes
# land in the highest dex. Narrow this once the dexes are confirmed. s.patch aborts loudly on any mismatch.
DEX = "all"
SP = os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + '/patches/spoof/'
FRAMEWORK = SP + 'keybox-framework.patch'
MGF = SP + 'keybox-mgf.patch'

def _mods_only(patch):
    t = open(patch, encoding='utf-8').read(); head, *secs = t.split('\ndiff --git ')
    keep = [x for x in secs if '\n--- /dev/null\n' not in ('\n' + x)]
    body = ('\ndiff --git '.join([''] + keep)).lstrip('\n')
    fd, p = tempfile.mkstemp(suffix='.patch', dir=os.environ.get('P3S_TMP')); os.close(fd)
    open(p, 'w', encoding='utf-8').write(body + '\n'); return p

def edit(s):
    s.new_classes(FRAMEWORK)          # KeyboxImitationHooks + helpers
    s.patch(_mods_only(FRAMEWORK))    # KeyStore2 / IKeystore*Proxy / EC$Mappings hooks
    s.patch(_mods_only(MGF))          # disable MGF digest param omit (attestation chain fix)
