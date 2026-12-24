# UN1CA mods blocklist and tweaks, the parts Android 17 needs on top of mods_services.py
DEX = ['classes.dex', 'classes2.dex']
B = 'com/samsung/android/server/pm/install/PackageBlockListPolicy'; L = 'L%s;' % B
CHECK = '''.method public static checkPackageForScan(Ljava/lang/String;)V
.locals 3
sget-boolean v0, WL->sBypassBlocklist:Z
if-nez v0, :allowed
sget-object v0, WL->sLduBlocklist:Ljava/util/HashSet;
if-nez v0, :loaded
const-string v0, "/system/etc/unica_blocklist.xml"
invoke-static {v0}, Lcom/samsung/android/server/pm/install/PmConfigParser;->parsePackages(Ljava/lang/String;)Ljava/util/List;
move-result-object v0
new-instance v1, Ljava/util/HashSet;
invoke-direct {v1, v0}, Ljava/util/HashSet;-><init>(Ljava/util/Collection;)V
sput-object v1, WL->sLduBlocklist:Ljava/util/HashSet;
:loaded
sget-object v0, WL->sLduBlocklist:Ljava/util/HashSet;
invoke-virtual {v0, p0}, Ljava/util/HashSet;->contains(Ljava/lang/Object;)Z
move-result v0
if-eqz v0, :allowed
new-instance v0, Lcom/android/server/pm/PackageManagerException;
const/16 v1, -0x6e
const-string v2, "Package blocked by /system/etc/unica_blocklist.xml: "
invoke-virtual {v2, p0}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
move-result-object v2
invoke-direct {v0, v1, v2}, Lcom/android/server/pm/PackageManagerException;-><init>(ILjava/lang/String;)V
throw v0
:allowed
return-void
.end method'''.replace('WL', L)
def edit(s):
    # blocklist: also for packages that are already on the phone when it starts, not only for new installations
    s.append(B, CHECK)
    a = 'iget-object v6, v1, Lcom/android/server/pm/ScanRequest;->mParsedPackage:Lcom/android/internal/pm/parsing/pkg/ParsedPackage;\n'
    b = 'iget-object v0, v1, Lcom/android/server/pm/ScanRequest;->mPkgSetting:Lcom/android/server/pm/PackageSetting;'
    s.replace('com/android/server/pm/ScanPackageUtils', a + b, a + 'invoke-interface {v6}, Lcom/android/internal/pm/parsing/pkg/ParsedPackage;->getPackageName()Ljava/lang/String;\nmove-result-object v3\n'
        'invoke-static {v3}, %s->checkPackageForScan(Ljava/lang/String;)V\n' % L + b)
    # app compaction: mods_services.py only changes the default, a setting from Google's server could turn it on again
    s.replace('com/android/server/am/CachedAppOptimizer', 'invoke-static {v2, v0, v1}, Landroid/provider/DeviceConfig;->getBoolean(Ljava/lang/String;Ljava/lang/String;Z)Z\nmove-result v0\n'
        'iput-boolean v0, p0, Lcom/android/server/am/CachedAppOptimizer;->mUseCompaction:Z', 'const/4 v0, 0x0\niput-boolean v0, p0, Lcom/android/server/am/CachedAppOptimizer;->mUseCompaction:Z')
