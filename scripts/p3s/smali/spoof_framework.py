# UN1CA mods: hide developer status, hide apps and games spoof, framework part. The classes are UN1CA's own; the page switches them.
# Different from UN1CA: hide apps and games spoof start switched off, and a cheap check comes first because this runs for every app.
import os
DEX = ['classes.dex', 'classes3.dex', 'classes7.dex']
D = os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + '/patches/spoof/'
def edit(s):
    I = 'io/mesalabs/unica/'
    for f in ('hide-developer-status', 'hide-app-list', 'games-props'): s.new_classes(D + f + '.patch')
    # only these three settings are ever hidden: look at the name before reading any setting
    s.replace(I + 'HideDeveloperStatusUtils', '''.method public static blacklist shouldHideDevStatus(Landroid/content/ContentResolver;Ljava/lang/String;Ljava/lang/String;)Z
        .locals 3
        const/4 v0, 0x0
        if-eqz p0, :cond_4''', '''.method public static blacklist shouldHideDevStatus(Landroid/content/ContentResolver;Ljava/lang/String;Ljava/lang/String;)Z
        .locals 3
        const/4 v0, 0x0
        sget-object v1, Lio/mesalabs/unica/HideDeveloperStatusUtils;->settingsToHide:Ljava/util/Set;
        invoke-interface {v1, p2}, Ljava/util/Set;->contains(Ljava/lang/Object;)Z
        move-result v1
        if-eqz v1, :cond_4
        if-eqz p0, :cond_4''')
    s.replace(I + 'HideAppListUtils', '''const-string v1, "unica_hma"
        const/4 v2, 0x1
        invoke-static {p0, v1, v2}, Landroid/provider/Settings$System;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I
        move-result v1''', '''const-string v1, "unica_hma"
        const/4 v2, 0x0
        invoke-static {p0, v1, v2}, Landroid/provider/Settings$System;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I
        move-result v1
        const/4 v2, 0x1''')
    s.replace(I + 'GamesPropsUtils', '''const-string v0, "persist.sys.unica.gamehooks"
        const/4 v1, 0x1''', '''const-string v0, "persist.sys.unica.gamehooks"
        const/4 v1, 0x0''')
    s.replace('android/provider/Settings$Global', '''sget-object v0, Landroid/provider/Settings$Global;->sNameValueCache:Landroid/provider/Settings$NameValueCache;
        invoke-virtual {v0, p0, p1, p2}, Landroid/provider/Settings$NameValueCache;->getStringForUser(Landroid/content/ContentResolver;Ljava/lang/String;I)Ljava/lang/String;''', '''if-eqz p0, :unica_real
        invoke-virtual {p0}, Landroid/content/ContentResolver;->getPackageName()Ljava/lang/String;
        move-result-object v0
        invoke-static {p0, v0, p1}, Lio/mesalabs/unica/HideDeveloperStatusUtils;->shouldHideDevStatus(Landroid/content/ContentResolver;Ljava/lang/String;Ljava/lang/String;)Z
        move-result v0
        if-eqz v0, :unica_real
        const-string p0, "0"
        return-object p0
        :unica_real
        sget-object v0, Landroid/provider/Settings$Global;->sNameValueCache:Landroid/provider/Settings$NameValueCache;
        invoke-virtual {v0, p0, p1, p2}, Landroid/provider/Settings$NameValueCache;->getStringForUser(Landroid/content/ContentResolver;Ljava/lang/String;I)Ljava/lang/String;''')
    n = 'android/app/Instrumentation'
    for sig, ctx in (('newApplication(Ljava/lang/Class;Landroid/content/Context;)Landroid/app/Application;', 'p1'), ('newApplication(Ljava/lang/ClassLoader;Ljava/lang/String;Landroid/content/Context;)Landroid/app/Application;', 'p3')):
        s.inside(n, sig, 'return-object p0', '''const-string v0, "persist.sys.unica.gamehooks"
        const/4 v1, 0x0
        invoke-static {v0, v1}, Landroid/os/SystemProperties;->getBoolean(Ljava/lang/String;Z)Z
        move-result v0
        if-eqz v0, :unica_done
        invoke-static {%s}, Lio/mesalabs/unica/GamesPropsUtils;->setProps(Landroid/content/Context;)V
        :unica_done
        return-object p0''' % ctx, locals=2)
