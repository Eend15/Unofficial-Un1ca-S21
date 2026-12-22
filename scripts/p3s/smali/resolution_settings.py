# UN1CA "product_feature/resolution" for SecSettings: the donor has one resolution, so the selector was compiled out.
DEX = ['classes3.dex']
D = 'com/samsung/android/settings/display/'
F = 'L' + D + 'ScreenResolutionFragment;'
SET = '''iget-object %s, p0, ''' + F + '''->mScreenResolutionButton:Lcom/samsung/android/settings/widget/SecHorizontalRadioPreference;'''
VAL = '''
    iget %s, p0, ''' + F + '''->mScreenResolution:I
    invoke-static {%s}, Ljava/lang/Integer;->toString(I)Ljava/lang/String;
    move-result-object %s
    invoke-virtual {%s, %s}, Lcom/samsung/android/settings/widget/SecHorizontalRadioPreference;->setValue(Ljava/lang/String;)V'''
def edit(s):
    s.replace(D + 'ScreenResolutionFragment', 'invoke-virtual {p0, p1}, Lcom/android/settings/SettingsPreferenceFragment;->removePreference(Ljava/lang/String;)Z',
              SET % 'v1' + VAL % ('p1', 'p1', 'p1', 'v1', 'p1'))
    a = '''invoke-virtual {p0}, Lcom/android/settings/SettingsPreferenceFragment;->finish()V
    :cond_0
    sget-object v0, Lcom/samsung/android/settings/Rune;->COMMON_CONFIG_PACKAGE_NAME_SMART_MANAGER:Ljava/lang/String;
    iget-object v0, p0, %s->mContext:Landroid/content/Context;
    const-string v1, "desktopmode"''' % F
    s.replace(D + 'ScreenResolutionFragment', a, a.replace('iget-object v0, p0, %s->mContext' % F, SET % 'v0' + '\n    if-eqz v0, :p3s_0' + VAL % ('v1', 'v1', 'v1', 'v0', 'v1') + '\n    :p3s_0\n    iget-object v0, p0, %s->mContext' % F))
    for c in ('ScreenResolutionPreferenceController', 'SecScreenResolutionSingleChoiceController'):
        s.method(D + 'controller/' + c, 'getAvailabilityStatus()I', '''.locals 1
    iget-object v0, p0, Lcom/android/settingslib/core/AbstractPreferenceController;->mContext:Landroid/content/Context;
    invoke-static {v0}, Lcom/android/settings/Utils;->isDesktopModeEnabled(Landroid/content/Context;)Z
    move-result v0
    if-eqz v0, :on
    const/4 v0, 0x5
    return v0
    :on
    const/4 v0, 0x0
    return v0''')
    # The user's screen zoom is an absolute dpi: carry it over in proportion when the resolution changes.
    U, L = D + 'SecDisplayUtils', 'L' + D + 'SecDisplayUtils;'
    m = '.method public static setDisplayMode(Ljava/lang/String;Landroid/view/Display;)V'
    s.replace(U, m, m.replace('setDisplayMode', 'setDisplayModeOnly'))
    s.append(U, m + '''
    .locals 8
    const/4 v0, 0x0
    const/4 v1, 0x0
    const/4 v2, 0x0
    const/4 v3, 0x0
    :try_start_a
    invoke-static {}, Landroid/view/WindowManagerGlobal;->getWindowManagerService()Landroid/view/IWindowManager;
    move-result-object v4
    new-instance v5, Landroid/graphics/Point;
    invoke-direct {v5}, Landroid/graphics/Point;-><init>()V
    invoke-interface {v4, v0, v5}, Landroid/view/IWindowManager;->getInitialDisplaySize(ILandroid/graphics/Point;)V
    iget v1, v5, Landroid/graphics/Point;->x:I
    invoke-interface {v4, v0}, Landroid/view/IWindowManager;->getInitialDisplayDensity(I)I
    move-result v2
    invoke-interface {v4, v0}, Landroid/view/IWindowManager;->getBaseDisplayDensity(I)I
    move-result v3
    :try_end_a
    .catch Ljava/lang/Exception; {:try_start_a .. :try_end_a} :catch_a
    :set
    invoke-static {p0, p1}, ''' + L + '''->setDisplayModeOnly(Ljava/lang/String;Landroid/view/Display;)V
    if-eq v2, v3, :end
    if-lez v1, :end
    invoke-static {p0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I
    move-result v5
    add-int/lit8 v5, v5, 0x2
    mul-int/lit16 v5, v5, 0x168
    mul-int/2addr v5, v3
    div-int/2addr v5, v1
    :try_start_b
    invoke-static {}, Landroid/os/UserHandle;->myUserId()I
    move-result v6
    invoke-static {}, Landroid/view/WindowManagerGlobal;->getWindowManagerService()Landroid/view/IWindowManager;
    move-result-object v4
    invoke-interface {v4, v0, v5, v6}, Landroid/view/IWindowManager;->setForcedDisplayDensityForUser(III)V
    :try_end_b
    .catch Ljava/lang/Exception; {:try_start_b .. :try_end_b} :catch_b
    :end
    return-void
    :catch_a
    move-exception v7
    goto :set
    :catch_b
    move-exception v7
    return-void
.end method''')
