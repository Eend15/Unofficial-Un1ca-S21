# UN1CA mods/settings: choices of the UN1CA Settings page. All of them are off until the user turns them on.
DEX = ['classes.dex', 'classes2.dex']
def option(res, key, zero, ctx, name, zero_is_set=False):   # smali that ends with the value of a Settings.System number in `res`
    return '''%s
    invoke-virtual {%s}, Landroid/content/Context;->getContentResolver()Landroid/content/ContentResolver;
    move-result-object %s
    const-string %s, "%s"
    %s
    invoke-static {%s, %s, %s}, Landroid/provider/Settings$System;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I
    move-result %s
''' % (ctx, res, res, key, name, '' if zero_is_set else 'const/4 %s, 0x0' % zero, res, key, zero, res)
def edit(s):
    pm, wm = 'com/android/server/pm/', 'com/android/server/wm/'
    # Allow application downgrade
    old = '''if-nez v0, :cond_c
    :try_start_9
    '''
    nxt = 'invoke-interface {v14}, Lcom/android/server/pm/pkg/AndroidPackage;->getLongVersionCode()J'
    s.replace(pm + 'PackageManagerService', old + nxt, old + option('v0', 'v1', 'v3',
        'iget-object v0, v2, Lcom/android/server/pm/InstallPackageHelper;->mContext:Landroid/content/Context;', 'unica_allow_downgrade') + 'if-nez v0, :cond_c\n' + nxt)
    # Disable low target SDK block (v8 is 0 here)
    old = '''invoke-interface {v3}, Lcom/android/internal/pm/parsing/pkg/ParsedPackage;->getTargetSdkVersion()I
    move-result v0
    '''
    nxt = 'sget v15, Lcom/android/server/pm/PackageManagerService;->MIN_INSTALLABLE_TARGET_SDK:I'
    s.replace(pm + 'InstallPackageHelper', old + nxt, option('v0', 'v15', 'v8',
        'iget-object v0, v1, Lcom/android/server/pm/InstallPackageHelper;->mContext:Landroid/content/Context;', 'unica_allow_sdkbypass', True) + '''
    if-eqz v0, :unica_check
    const/16 v0, 0x7fff
    goto :unica_checked
    :unica_check
    ''' + old + ':unica_checked\n' + nxt)
    # Allow secure screenshot: Android's own switch for this, with UN1CA's setting and not only on debuggable builds
    o = wm + 'WindowManagerService$SettingsObserver'
    s.replace(o, '''const-string/jumbo v9, "disable_secure_windows"
    invoke-static {v9}, Landroid/provider/Settings$Secure;->getUriFor(Ljava/lang/String;)Landroid/net/Uri;''', '''const-string/jumbo v9, "unica_secure_ss"
    invoke-static {v9}, Landroid/provider/Settings$System;->getUriFor(Ljava/lang/String;)Landroid/net/Uri;''')
    s.replace(o, '''const-string/jumbo v0, "ro.debuggable"
    const/4 v1, 0x0
    invoke-static {v0, v1}, Landroid/os/SystemProperties;->getBoolean(Ljava/lang/String;Z)Z
    move-result v0
    if-nez v0, :cond_0
    goto :goto_0
    :cond_0
    :try_start_0
    iget-object v0, p0, Lcom/android/server/wm/WindowManagerService$SettingsObserver;->this$0:Lcom/android/server/wm/WindowManagerService;''', '''const/4 v1, 0x0
    :try_start_0
    iget-object v0, p0, Lcom/android/server/wm/WindowManagerService$SettingsObserver;->this$0:Lcom/android/server/wm/WindowManagerService;''')
    s.replace(o, '''const-string/jumbo v2, "disable_secure_windows"
    invoke-static {v0, v2, v1}, Landroid/provider/Settings$Secure;->getIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;I)I
    move-result v0
    :try_end_0
    .catch Landroid/provider/Settings$SettingNotFoundException; {:try_start_0 .. :try_end_0} :catch_0
    if-eqz v0, :cond_1
    const/4 v1, 0x1
    :catch_0
    :cond_1''', '''const-string/jumbo v2, "unica_secure_ss"
    invoke-static {v0, v2, v1}, Landroid/provider/Settings$System;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I
    move-result v0
    :try_end_0
    .catch Ljava/lang/RuntimeException; {:try_start_0 .. :try_end_0} :catch_0
    if-eqz v0, :cond_1
    const/4 v1, 0x1
    goto :cond_1
    :catch_0
    move-exception v0
    :cond_1''')
    # Disable screen capture detection
    w = 'Lcom/android/server/wm/WindowManagerService;'
    s.replace(wm + 'ScreenRecordingCallbackController', '''.method public final dispatchCallbacks(Landroid/util/ArraySet;Z)V
    .locals 5
    ''', '''.method public final dispatchCallbacks(Landroid/util/ArraySet;Z)V
    .locals 5
    ''' + option('v0', 'v1', 'v2', 'iget-object v0, p0, Lcom/android/server/wm/ScreenRecordingCallbackController;->mWms:%s\niget-object v0, v0, %s->mContext:Landroid/content/Context;' % (w, w),
        'unica_ss_detection') + 'if-eqz v0, :unica_normal\nconst/4 p2, 0x0\n:unica_normal')
    old = '''const-string/jumbo v1, "notifyScreenshotListeners()"
    const/4 v2, 0x1
    invoke-virtual {p0, v0, v1, v2}, %s->checkCallingPermission$1(Ljava/lang/String;Ljava/lang/String;Z)Z
    move-result v0
    if-eqz v0, :cond_1
    ''' % w
    s.replace(wm + 'WindowManagerService', old, old + option('v0', 'v1', 'v3', 'iget-object v0, p0, %s->mContext:Landroid/content/Context;' % w, 'unica_ss_detection') + '''
    if-eqz v0, :unica_normal
    new-instance v0, Ljava/util/ArrayList;
    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V
    return-object v0
    :unica_normal''')
    # Disable ASKS (Samsung's list of blocked apps and installers). build.prop sets the property to true: the protection is on.
    a = 'com/android/server/asks/ASKSManagerService'; get = 'invoke-static {v1, v2}, Landroid/os/SystemProperties;->get(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;'
    k = 'const-string/jumbo v1, "ro.build.official.release"\nconst-string/jumbo v2, "false"\n' + get; n = 'const-string/jumbo v1, "persist.sys.unica.asks"\nconst-string/jumbo v2, "true"\n' + get
    s.replace(a, ':goto_0\n' + k, ':goto_0\n' + n)
    s.replace(a, 'const-string/jumbo v0, "true"\n' + k, 'const-string/jumbo v0, "true"\n' + n)
    s.replace(a, 'const-string/jumbo v6, "ro.build.official.release"', 'const-string/jumbo v6, "persist.sys.unica.asks"')
