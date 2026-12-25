# UN1CA mods/pif: Play Integrity Fix, framework part. Classes are UN1CA's own (PlayIntegrityHooks);
# Instrumentation.newApplication calls setProps, so Build fields are spoofed for GMS before it starts.
# Co-operates with spoof_framework.py (same Instrumentation anchor): this runs after 31-spoof, inserting
# the PIF call just before the single remaining `return-object pN`, i.e. after the games-hooks block.
# When keybox is NOT enabled (RESTORE_KEYBOX unset), key attestation is blocked (fall back to Basic);
# with keybox enabled, real attestation flows through the imitation keybox.
import os, re, tempfile
# "all": AndroidKeyStoreSpi and Instrumentation live in different dexes of this port's framework.jar, so open
# the whole jar (the combined framework edit is already "all" because keybox_framework uses it). new classes
# land in the highest dex; s.patch/new_classes abort loudly if anything does not resolve.
DEX = "all"
PATCH = os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + '/patches/spoof/pif-framework.patch'

def _mods_only(patch):
    """Write a temp patch holding only the sections that modify an existing file (--- not /dev/null),
    because smali_jar.s.patch cannot consume create-hunks (s.new_classes handles those)."""
    t = open(patch, encoding='utf-8').read()
    head, *secs = t.split('\ndiff --git ')
    keep = [s for s in secs if '\n--- /dev/null\n' not in ('\n' + s)]
    body = ('\ndiff --git '.join([''] + keep)).lstrip('\n')
    fd, p = tempfile.mkstemp(suffix='.patch', dir=os.environ.get('P3S_TMP')); os.close(fd)
    open(p, 'w', encoding='utf-8').write(body + '\n')
    return p

def edit(s):
    I = 'io/mesalabs/unica/'
    s.new_classes(PATCH)                 # PlayIntegrityHooks (+ $1, lambda)
    s.patch(_mods_only(PATCH))           # AndroidKeyStoreSpi.engineGetCertificateChain hook
    # Spoof Build for GMS at process start, at both Instrumentation.newApplication overloads.
    n = 'android/app/Instrumentation'
    for sig, ctx in (('newApplication(Ljava/lang/Class;Landroid/content/Context;)Landroid/app/Application;', 'p1'),
                     ('newApplication(Ljava/lang/ClassLoader;Ljava/lang/String;Landroid/content/Context;)Landroid/app/Application;', 'p3')):
        s.inside(n, sig, 'return-object p0',
                 'invoke-static {%s}, L%sPlayIntegrityHooks;->setProps(Landroid/content/Context;)V\n    return-object p0' % (ctx, I),
                 locals=2)
    # shouldBlockKeyAttestation()'s real body references the keybox classes (KeyProviderManager etc.). When
    # keybox is not applied, replace it with `return true` (block key attestation -> Basic-integrity fallback),
    # which also drops that dangling reference. Matches UN1CA's customize.sh. When 45-keybox.sh is enabled, keep
    # the real body so attestation flows through the imitation keybox.
    if not os.environ.get('RESTORE_KEYBOX'):
        s.stub(I + 'PlayIntegrityHooks', 'shouldBlockKeyAttestation()Z', 1)
