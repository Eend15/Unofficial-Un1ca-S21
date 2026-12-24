# UN1CA mods/deknox for Android 17: DualDAR, MDF and Knox Matrix "AI privacy" off in the framework.
# Old code stays unused behind an early return (keep=True): no method number changes, so the boot profile stays valid.
DEX = ['classes.dex', 'classes6.dex']
K = 'com/samsung/android/knox/'
def flag(s, c, name, mod='public static final blacklist'): f = '.field %s %s:Z = ' % (mod, name); s.replace(c, f + 'true', f + 'false')
def edit(s):
    for f in ('DUAL', 'DUAL_DO', 'SDP_OR_DUAL', 'VIRTUAL_USER'): flag(s, K + 'dar/DarRune', 'KNOX_SUPPORT_DAR_' + f)
    for f in ('DUAL', 'DUAL_DO'): flag(s, 'com/samsung/android/rune/CoreRune', 'KNOX_SUPPORT_DAR_' + f)
    p = K + 'SemPersonaManager'; flag(s, p, 'SEC_PRODUCT_FEATURE_KNOX_SUPPORT_DUAL_DAR', 'private static final greylist')
    for m in ('isDarDualEncryptionEnabled', 'isDualDARCustomCrypto', 'isDualDARNativeCrypto'): s.stub(p, m + '(I)Z', 0, True)
    s.stub(p, 'getDualDARProfile()Landroid/os/Bundle;', None, True); s.stub(p, 'setDualDARProfile(Landroid/os/Bundle;)I', -1, True)
    s.stub(K + 'dar/ddar/DualDarManager', 'isOnDeviceOwnerEnabled()Z', 0, True)
    s.method('android/content/pm/UserInfo', 'isSuperLocked()Z', '''.locals 0
        iget p0, p0, Landroid/content/pm/UserInfo;->attributes:I
        and-int/lit8 p0, p0, 0xc
        if-lez p0, :cond_0
        const/4 p0, 0x1
        return p0
        :cond_0
        const/4 p0, 0x0
        return p0''')
    # MDF: the native library is not loaded; every question gets "not supported" or "failed", never "passed"
    m = 'com/samsung/android/security/mdf/MdfUtils'
    s.replace(m, '.method static constructor blacklist <clinit>()V\n.locals 16', '.method static constructor blacklist <clinit>()V\n.locals 16\ngoto :unica_no_mdf')
    s.replace(m, 'const-string/jumbo v14, "or"', ':unica_no_mdf\nconst-string/jumbo v14, "or"')
    for x in ('Applied', 'Disabled', 'Enabled', 'Enforced', 'Ready', 'Supported'): s.stub(m, 'isMdf%s()Z' % x, 0)
    for x in ('updateMdfStatus()I', 'FIPS_Openssl_SelfTest()I', 'getCCModeFlag()I', 'getSBFlag()I', 'setCCModeFlag(I)I', 'setSBFlagOff()I', 'setSBFlagOn()I'): s.stub(m, x, -1)
    s.stub(m, 'updateMdfVersion()Ljava/lang/String;', None)
    # Knox Matrix: no list of which app used which permission for the AI privacy page
    d = 'com/samsung/android/kmxservice/ai/privacy/PermissionDataController'
    h = '.method public constructor blacklist <init>(Landroid/content/Context;)V\n.locals 2\ninvoke-direct {p0}, Ljava/lang/Object;-><init>()V'
    s.replace(d, h, h + '\nreturn-void')
    for x in ('flush()V', 'flushAsync()V', 'write(IILjava/lang/String;I)V'): s.stub(d, x, None, True)
    flag(s, 'com/samsung/android/ProductPackagesRune', 'SERVICE_SAMSUNG_BLOCKCHAIN')
