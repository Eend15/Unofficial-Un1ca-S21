# UN1CA mods/keybox: spoof hardware attestation (TrickyStore-equivalent in framework.jar). Adds ~17 UN1CA
# classes (KeyboxImitationHooks, KeyboxUtils, KeyboxDbHelper, KeyboxChainGenerator, KeyboxOperationUtils,
# KeyProviderManager, IKeyboxProvider) and hooks the keystore path (KeyStore2, the two Keystore AIDL proxies,
# EC$Mappings, KeymasterUtils) so an imported Google-signed keybox answers key-attestation requests. The
# keybox XML is supplied by the user at runtime (Import keybox XML); nothing is shipped or embedded here.
#
# UN1CA ships the code hooks as line-numbered diffs that also renumber a cascade of :cond_N labels and shuffle
# registers. Those renumber/shuffle hunks don't match this port's baksmali output (Samsung's different register
# allocation and lambda-wrapped KeyStore2). So here the new classes are added verbatim, and each code hook is
# applied as a method-scoped edit with a uniquely named label, which needs no renumbering. Enable flag:
# persist.sys.unica.keybox (off by default). s.inside / s.method abort loudly on any mismatch.
import os

DEX = "all"
SP = os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + '/patches/spoof/'
FRAMEWORK = SP + 'keybox-framework.patch'   # read only for its /dev/null create-sections (the 17 new classes)

H = 'Lio/mesalabs/unica/KeyboxImitationHooks;'
KD = 'Landroid/system/keystore2/KeyDescriptor;'
KP = '[Landroid/hardware/security/keymint/KeyParameter;'
SL = 'android/system/keystore2/IKeystoreSecurityLevel$Stub$Proxy'
SV = 'android/system/keystore2/IKeystoreService$Stub$Proxy'

# (class, method sig, static-call registers, hook name+sig+ret, how to consume a non-null result)
#   'void' -> return-void   'obj' -> return-object v0   'int' -> unwrap Integer and return int
HOOKS = [
    (SL, 'createOperation(%s%sZ)Landroid/system/keystore2/CreateOperationResponse;' % (KD, KP),
     '{p1, p2}', 'onCreateOperation(%s%s)Landroid/system/keystore2/CreateOperationResponse;' % (KD, KP), 'obj'),
    (SL, 'deleteKey(%s)V' % KD, '{p1}', 'onDeleteKey(%s)Z' % KD, 'void'),
    (SL, 'generateKey(%s%s%sI[B)Landroid/system/keystore2/KeyMetadata;' % (KD, KD, KP),
     '{p1, p2, p3}', 'onGenerateKey(%s%s%s)Landroid/system/keystore2/KeyMetadata;' % (KD, KD, KP), 'obj'),
    (SL, 'importKey(%s%s%sI[B)Landroid/system/keystore2/KeyMetadata;' % (KD, KD, KP),
     '{p1, p3, p5}', 'onImportKey(%s%s[B)Landroid/system/keystore2/KeyMetadata;' % (KD, KP), 'obj'),
    (SV, 'deleteKey(%s)V' % KD, '{p1}', 'onDeleteKey(%s)Z' % KD, 'void'),
    (SV, 'getKeyEntry(%s)Landroid/system/keystore2/KeyEntryResponse;' % KD,
     '{p1}', 'onGetKeyEntry(%s)Landroid/system/keystore2/KeyEntryResponse;' % KD, 'obj'),
    (SV, 'getNumberOfEntries(IJ)I', '{p1}', 'onGetNumberOfEntries(I)Ljava/lang/Integer;', 'int'),
    (SV, 'grant(%sII)%s' % (KD, KD), '{p1, p2, p3}', 'onGrant(%sII)%s' % (KD, KD), 'obj'),
    (SV, 'listEntries(IJ)[%s' % KD, '{p1}', 'onListEntries(I)[%s' % KD, 'obj'),
    (SV, 'listEntriesBatched(IJLjava/lang/String;)[%s' % KD,
     '{p1, p4}', 'onListEntriesBatched(ILjava/lang/String;)[%s' % KD, 'obj'),
    (SV, 'ungrant(%sI)V' % KD, '{p1, p2}', 'onUngrant(%sI)Z' % KD, 'void'),
    (SV, 'updateSubcomponent(%s[B[B)V' % KD, '{p1, p2, p3}', 'onUpdateSubcomponent(%s[B[B)Z' % KD, 'void'),
]

def _hook(args, call, kind, label):
    # Call KeyboxImitationHooks.onXxx with the key operation; if it returns a substitute, short-circuit the
    # binder transaction and return the spoofed result. Otherwise fall through to the real transaction.
    mv = 'move-result-object v0' if kind != 'void' else 'move-result v0'
    if kind == 'void':
        tail = 'return-void'
    elif kind == 'int':
        tail = ('invoke-virtual {v0}, Ljava/lang/Integer;->intValue()I\n'
                'move-result p0\n'
                'return p0')
    else:
        tail = 'return-object v0'
    return ('invoke-static %s, %s->%s\n'
            '%s\n'
            'if-eqz v0, :%s\n'
            '%s\n'
            ':%s' % (args, H, call, mv, label, tail, label))

# KeyStore2's security-level build is wrapped in a Samsung lambda. Capture the raw IKeystoreSecurityLevel in a
# fresh register (v1) so the int level (p0) survives for KeyboxImitationHooks.setSecurityLevel.
KS2_CLASS = 'android/security/KeyStore2'
KS2_SIG = 'lambda$getSecurityLevel$6(ILandroid/system/keystore2/IKeystoreService;)Landroid/security/KeyStoreSecurityLevel;'
KS2_BODY = (
    '.locals 2\n'
    '.annotation system Ldalvik/annotation/Throws;\n'
    '    value = {\n'
    '        Landroid/os/RemoteException;\n'
    '    }\n'
    '.end annotation\n'
    'new-instance v0, Landroid/security/KeyStoreSecurityLevel;\n'
    'invoke-interface {p1, p0}, Landroid/system/keystore2/IKeystoreService;->getSecurityLevel(I)Landroid/system/keystore2/IKeystoreSecurityLevel;\n'
    'move-result-object v1\n'
    'invoke-direct {v0, v1}, Landroid/security/KeyStoreSecurityLevel;-><init>(Landroid/system/keystore2/IKeystoreSecurityLevel;)V\n'
    'invoke-static {v1, p0}, %s->setSecurityLevel(Landroid/system/keystore2/IKeystoreSecurityLevel;I)V\n'
    'return-object v0' % H)

# One UI strips BouncyCastle's EC KeyPairGenerator registrations; the software attestation chain needs them.
EC_CLASS = 'com/android/internal/org/bouncycastle/jcajce/provider/asymmetric/EC$Mappings'
EC_SIG = 'configure(Lcom/android/internal/org/bouncycastle/jcajce/provider/config/ConfigurableProvider;)V'
EC_PKG = 'com.android.internal.org.bouncycastle.jcajce.provider.asymmetric.ec.KeyPairGeneratorSpi'
EC_IFACE = 'Lcom/android/internal/org/bouncycastle/jcajce/provider/config/ConfigurableProvider;'
EC_BODY = (
    '.locals 2\n'
    'const-string v0, "KeyPairGenerator.EC"\n'
    'const-string v1, "%s$EC"\n'
    'invoke-interface {p1, v0, v1}, %s->addAlgorithm(Ljava/lang/String;Ljava/lang/String;)V\n'
    'const-string v0, "KeyPairGenerator.ECDSA"\n'
    'const-string v1, "%s$ECDSA"\n'
    'invoke-interface {p1, v0, v1}, %s->addAlgorithm(Ljava/lang/String;Ljava/lang/String;)V\n'
    'return-void' % (EC_PKG, EC_IFACE, EC_PKG, EC_IFACE))

# KeymasterUtils.isKeyMintDevice: when a keybox is active, report a KeyMint device so attestation goes through
# the imitation path. Prepended with a unique label so the original body (and all its :cond_N) stays intact.
KM_CLASS = 'android/security/keystore2/KeymasterUtils'
KM_SIG = 'isKeyMintDevice(I)Z'
KM_OLD = '.locals 4\nconst/16 v0, 0x64'
KM_NEW = ('.locals 4\n'
          'const-string v0, "persist.sys.unica.keybox"\n'
          'const/4 v1, 0x0\n'
          'invoke-static {v0, v1}, Landroid/os/SemSystemProperties;->getBoolean(Ljava/lang/String;Z)Z\n'
          'move-result v0\n'
          'const/4 v2, 0x1\n'
          'if-eqz v0, :unica_km_off\n'
          'return v2\n'
          ':unica_km_off\n'
          'const/16 v0, 0x64')

def edit(s):
    s.new_classes(FRAMEWORK)                       # KeyboxImitationHooks + helpers (verbatim)
    s.method(KS2_CLASS, KS2_SIG, KS2_BODY)         # register the security level with the keybox hooks
    for i, (c, sig, args, call, kind) in enumerate(HOOKS):
        asb = 'invoke-virtual {p0}, L%s;->asBinder()Landroid/os/IBinder;' % c
        old = '.end annotation\n' + asb
        new = '.end annotation\n' + _hook(args, call, kind, 'unica_kb_%d' % i) + '\n' + asb
        s.inside(c, sig, old, new)                 # intercept the key operation before the binder call
    s.method(EC_CLASS, EC_SIG, EC_BODY)            # restore EC KeyPairGenerator registrations
    s.inside(KM_CLASS, KM_SIG, KM_OLD, KM_NEW)     # report KeyMint device while a keybox is active
