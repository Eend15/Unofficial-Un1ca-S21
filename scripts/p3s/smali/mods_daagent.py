# UN1CA mod daagent: Dual Messenger offers every installed app instead of a fixed list
DEX = ['classes.dex']
W = 'Lcom/samsung/android/da/daagent/provider/WhiteListApps;'
R = '''.method public static refresh(Landroid/content/Context;)V
.locals 7
new-instance v0, Ljava/util/TreeSet;
invoke-direct {v0}, Ljava/util/TreeSet;-><init>()V
new-instance v1, Landroid/content/Intent;
const-string v2, "android.intent.action.MAIN"
invoke-direct {v1, v2}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
const-string v2, "android.intent.category.LAUNCHER"
invoke-virtual {v1, v2}, Landroid/content/Intent;->addCategory(Ljava/lang/String;)Landroid/content/Intent;
invoke-virtual {p0}, Landroid/content/Context;->getPackageManager()Landroid/content/pm/PackageManager;
move-result-object v2
const/16 v3, 0x80
invoke-virtual {v2, v1, v3}, Landroid/content/pm/PackageManager;->queryIntentActivities(Landroid/content/Intent;I)Ljava/util/List;
move-result-object v1
invoke-interface {v1}, Ljava/util/List;->iterator()Ljava/util/Iterator;
move-result-object v1
:next
invoke-interface {v1}, Ljava/util/Iterator;->hasNext()Z
move-result v2
if-eqz v2, :done
invoke-interface {v1}, Ljava/util/Iterator;->next()Ljava/lang/Object;
move-result-object v2
check-cast v2, Landroid/content/pm/ResolveInfo;
iget-object v2, v2, Landroid/content/pm/ResolveInfo;->activityInfo:Landroid/content/pm/ActivityInfo;
iget-object v2, v2, Landroid/content/pm/ActivityInfo;->applicationInfo:Landroid/content/pm/ApplicationInfo;
iget v3, v2, Landroid/content/pm/ApplicationInfo;->flags:I
and-int/lit16 v3, v3, 0x81
if-nez v3, :next
iget-object v3, v2, Landroid/content/pm/ApplicationInfo;->metaData:Landroid/os/Bundle;
if-eqz v3, :ok
const-string v4, "com.samsung.android.multiuser.install_only_owner"
const/4 v5, 0x0
invoke-virtual {v3, v4, v5}, Landroid/os/Bundle;->getBoolean(Ljava/lang/String;Z)Z
move-result v3
if-nez v3, :next
:ok
iget-object v2, v2, Landroid/content/pm/ApplicationInfo;->packageName:Ljava/lang/String;
invoke-virtual {v0, v2}, Ljava/util/TreeSet;->add(Ljava/lang/Object;)Z
goto :next
:done
const/4 v1, 0x0
new-array v1, v1, [Ljava/lang/String;
invoke-virtual {v0, v1}, Ljava/util/TreeSet;->toArray([Ljava/lang/Object;)[Ljava/lang/Object;
move-result-object v0
check-cast v0, [Ljava/lang/String;
sget-object v1, WLA->DUAL_APP_WHITELIST_PACKAGES:[Ljava/lang/String;
invoke-static {v0, v1}, Ljava/util/Arrays;->equals([Ljava/lang/Object;[Ljava/lang/Object;)Z
move-result v1
if-nez v1, :same
sput-object v0, WLA->DUAL_APP_WHITELIST_PACKAGES:[Ljava/lang/String;
invoke-static {p0}, Lcom/samsung/android/da/daagent/utils/DAUtility;->updateWhitelistAppsInSystemServer(Landroid/content/Context;)V
:same
return-void
.end method'''.replace('WLA', W)
def edit(s):
    c = 'com/samsung/android/da/daagent/provider/WhiteListApps'; f = 'DUAL_APP_WHITELIST_PACKAGES:[Ljava/lang/String;'
    s.replace(c, '.field public static final ' + f, '.field public static ' + f); s.append(c, R)
    t = 'sget-object p2, Lcom/samsung/android/da/daagent/provider/DualAppProvider;->COLUMN_LIST_APPS:[Ljava/lang/String;\nsget-object p3, Lcom/samsung/android/da/daagent/provider/DualAppProvider;->sUriMatcher:Landroid/content/UriMatcher;'
    s.replace('com/samsung/android/da/daagent/provider/DualAppProvider', t, 'invoke-virtual {p0}, Landroid/content/ContentProvider;->getContext()Landroid/content/Context;\nmove-result-object v0\ninvoke-static {v0}, %s->refresh(Landroid/content/Context;)V\n' % W + t)
    a = '.method public static updateWhitelistAppsInSystemServer(Landroid/content/Context;)V\n.locals 10\n'
    s.replace('com/samsung/android/da/daagent/utils/DAUtility', a + 'new-instance v0, Landroid/os/Bundle;', a + 'invoke-static {p0}, %s->refresh(Landroid/content/Context;)V\nnew-instance v0, Landroid/os/Bundle;' % W)
