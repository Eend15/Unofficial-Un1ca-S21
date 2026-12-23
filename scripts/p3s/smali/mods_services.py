# UN1CA mods: blocklist, pinconfirm, tweaks (app compaction)
DEX = ['classes.dex', 'classes2.dex']
P = 'Lcom/samsung/android/server/pm/install/PackageBlockListPolicy;->sIsRduDevice:Ljava/util/concurrent/atomic/AtomicBoolean;'
def edit(s):
    c = 'com/android/server/pm/InstallPackageHelper'
    s.replace(c, 'sget-object v2, %s\ninvoke-virtual {v2}, Ljava/util/concurrent/atomic/AtomicBoolean;->get()Z\nmove-result v2' % P, 'const/4 v2, 0x1')
    s.replace(c, 'const-string v2, "/system/etc/ldu_blocklist.xml"', 'const-string v2, "/system/etc/unica_blocklist.xml"')
    s.replace('com/android/server/locksettings/LockSettingsService', 'const/4 v0, 0x6\nif-ge v2, v0, :cond_2', 'const/4 v0, 0x4\nif-ge v2, v0, :cond_2')
    s.replace('com/android/server/locksettings/SyntheticPasswordManager', 'const/4 v12, 0x6\nif-ge v7, v12, :cond_1', 'const/4 v12, 0x4\nif-ge v7, v12, :cond_1')
    u = 'const-string/jumbo v0, "use_compaction"\nconst/4 v1, 0x%d'
    s.replace('com/android/server/am/CachedAppOptimizer', u % 1, u % 0)
