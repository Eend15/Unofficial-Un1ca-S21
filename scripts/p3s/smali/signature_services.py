# UN1CA "signature": apps re-signed with this build's own platform key count as platform apps.
# Android 17 moved the certificate step into ScanPackageUtils.collectCertificatesLI, so one call after it is enough.
import base64, os, re
DEX = 'all'
cert = open(os.environ['P3S_KEY'] + '.x509.pem').read()
HEX = base64.b64decode(re.search(r'-----BEGIN CERTIFICATE-----(.*?)-----END', cert, re.S).group(1)).hex()
U, I = 'com/android/server/pm/ScanPackageUtils', 'com/android/server/pm/InstallPackageHelper'
def edit(s):
    s.append(U, '''
.method public static isCustomPlatformSigned(Lcom/android/internal/pm/parsing/pkg/ParsedPackage;)Z
    .locals 5
    invoke-interface {p0}, Lcom/android/internal/pm/parsing/pkg/ParsedPackage;->getSigningDetails()Landroid/content/pm/SigningDetails;
    move-result-object v0
    invoke-virtual {v0}, Landroid/content/pm/SigningDetails;->getSignatures()[Landroid/content/pm/Signature;
    move-result-object v0
    const/4 v1, 0x0
    if-eqz v0, :no
    array-length v2, v0
    const/4 v3, 0x1
    if-ne v2, v3, :no
    aget-object v0, v0, v1
    new-instance v2, Landroid/content/pm/Signature;
    const-string v4, "%s"
    invoke-direct {v2, v4}, Landroid/content/pm/Signature;-><init>(Ljava/lang/String;)V
    invoke-virtual {v2, v0}, Landroid/content/pm/Signature;->equals(Ljava/lang/Object;)Z
    move-result v1
    :no
    return v1
.end method
.method public static useCustomPlatformSignature(Lcom/android/internal/pm/parsing/pkg/ParsedPackage;Lcom/android/server/pm/PackageManagerService;)V
    .locals 1
    iget-object v0, p1, Lcom/android/server/pm/PackageManagerService;->mPlatformPackage:Lcom/android/server/pm/pkg/AndroidPackage;
    if-eqz v0, :end
    invoke-static {p0}, Lcom/android/server/pm/ScanPackageUtils;->isCustomPlatformSigned(Lcom/android/internal/pm/parsing/pkg/ParsedPackage;)Z
    move-result p1
    if-eqz p1, :end
    invoke-interface {v0}, Lcom/android/server/pm/pkg/AndroidPackage;->getSigningDetails()Landroid/content/pm/SigningDetails;
    move-result-object v0
    invoke-interface {p0, v0}, Lcom/android/internal/pm/parsing/pkg/ParsedPackage;->setSigningDetails(Landroid/content/pm/SigningDetails;)Lcom/android/internal/pm/parsing/pkg/ParsedPackage;
    :end
    return-void
.end method''' % HEX)
    call = 'invoke-static/range {v0 .. v5}, Lcom/android/server/pm/ScanPackageUtils;->collectCertificatesLI(Lcom/android/server/pm/PackageSetting;Lcom/android/internal/pm/parsing/pkg/ParsedPackage;Lcom/android/server/pm/Settings$VersionInfo;ZZZ)V'
    s.replace(I, call, call + '''
    iget-object v2, v15, Lcom/android/server/pm/InstallPackageHelper;->mPm:Lcom/android/server/pm/PackageManagerService;
    invoke-static {v1, v2}, Lcom/android/server/pm/ScanPackageUtils;->useCustomPlatformSignature(Lcom/android/internal/pm/parsing/pkg/ParsedPackage;Lcom/android/server/pm/PackageManagerService;)V''')
    cmp = '''invoke-static {p1, p2}, Lcom/android/server/pm/PackageManagerServiceUtils;->compareSignatures(Landroid/content/pm/SigningDetails;Landroid/content/pm/SigningDetails;)I
    move-result p1
    if-nez p1, :cond_c
    :cond_b'''
    s.replace(U, cmp, cmp.replace('if-nez p1, :cond_c', '''if-eqz p1, :cond_b
    invoke-static {p0}, Lcom/android/server/pm/ScanPackageUtils;->isCustomPlatformSigned(Lcom/android/internal/pm/parsing/pkg/ParsedPackage;)Z
    move-result p1
    if-eqz p1, :cond_c'''))
