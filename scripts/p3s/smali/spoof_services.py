# UN1CA mods/hma: hide chosen apps from other apps, system part  (REIMPLEMENTED). UN1CA hooks ten places in ComputerEngine and
# ActivityStarter; in One UI 9 all of them ask AppsFilterBase whether one app may see another, so the answer is given there.
# Same exceptions as UN1CA: system apps (not the Play Store), the home app, the app itself, and YouTube/microG/Google Play services.
DEX = ['classes2.dex']
def edit(s):
    c = 'com/android/server/pm/AppsFilterBase'; P = 'Lcom/android/server/pm/'
    s.replace(c, '''if-ne v0, v1, :cond_0
        goto/16 :goto_2
        :cond_0
        invoke-static {v0}, Landroid/os/Process;->isSdkSandboxUid(I)Z''', '''if-ne v0, v1, :cond_0
        goto/16 :goto_2
        :cond_0
        invoke-static {p1, p3, p4, p5}, %sAppsFilterBase;->unicaHidden(%ssnapshot/PackageDataSnapshot;Ljava/lang/Object;%spkg/PackageStateInternal;I)Z
        move-result v1
        if-eqz v1, :unica_visible
        const/4 p0, 0x1
        return p0
        :unica_visible
        invoke-static {v0}, Landroid/os/Process;->isSdkSandboxUid(I)Z''' % (P, P, P))
    s.append(c, '''.method private static unicaHidden(%(P)ssnapshot/PackageDataSnapshot;Ljava/lang/Object;%(P)spkg/PackageStateInternal;I)Z
        .locals 5
        const/4 v0, 0x0
        instance-of v1, p0, %(P)sComputerEngine;
        if-eqz v1, :no
        check-cast p0, %(P)sComputerEngine;
        iget-object v1, p0, %(P)sComputerEngine;->mContext:Landroid/content/Context;
        if-eqz v1, :no
        invoke-interface {p2}, %(P)spkg/PackageState;->getPackageName()Ljava/lang/String;
        move-result-object v2
        invoke-static {v1, v2}, Lio/mesalabs/unica/HideAppListUtils;->shouldHideAppList(Landroid/content/Context;Ljava/lang/String;)Z
        move-result v1
        if-eqz v1, :no
        const/4 v3, 0x0
        instance-of v1, p1, %(P)sPackageSetting;
        if-eqz v1, :no_name
        move-object v1, p1
        check-cast v1, %(P)sPackageSetting;
        invoke-virtual {v1}, %(P)sPackageSetting;->getPackageName()Ljava/lang/String;
        move-result-object v3
        :no_name
        const/4 v4, 0x1
        const-string v1, "com.android.vending"
        invoke-virtual {v1, v3}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
        move-result v1
        if-eqz v1, :not_store
        return v4
        :not_store
        const-string v1, "youtube"
        invoke-virtual {v2, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z
        move-result v1
        if-nez v1, :no
        const-string v1, "microg"
        invoke-virtual {v2, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z
        move-result v1
        if-nez v1, :no
        const-string v1, "revanced"
        invoke-virtual {v2, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z
        move-result v1
        if-nez v1, :no
        const-string v1, "gms"
        invoke-virtual {v2, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z
        move-result v1
        if-nez v1, :no
        instance-of v1, p1, %(P)sSettingBase;
        if-eqz v1, :no
        check-cast p1, %(P)sSettingBase;
        invoke-virtual {p1}, %(P)sSettingBase;->getFlags()I
        move-result v1
        and-int/lit16 v1, v1, 0x81
        if-nez v1, :no
        if-eqz v3, :yes
        iget-object v1, p0, %(P)sComputerEngine;->mDefaultAppProvider:%(P)sDefaultAppProvider;
        if-eqz v1, :yes
        invoke-virtual {v1, p3}, %(P)sDefaultAppProvider;->getDefaultHome(I)Ljava/lang/String;
        move-result-object v1
        invoke-virtual {v3, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
        move-result v1
        if-nez v1, :no
        :yes
        return v4
        :no
        return v0
        .end method''' % {'P': P})
