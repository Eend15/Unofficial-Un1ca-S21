# UN1CA mods/paradigm/ead, services.jar for a display that corrects colours itself  (ADAPTED).
# One UI 9 still has the calls, but they do nothing. The app sends one offset per colour; they go to whiteRGB. The panel driver of
# the S21 series takes -40..0 only and refuses the whole line otherwise, so a stronger row is scaled down with its colours in proportion.
# The white balance of the screen mode writes to the same place: while colour tone is on, the last row is written again after it.
DEX = ['classes2.dex']
M = 'com/samsung/android/hardware/display/SemMdnieManagerService'; L = 'L' + M + ';'
E = 'com/samsung/android/displaysolution/EyeComfortSolutionService'; X = 'L' + E + ';'
def edit(s):
    s.replace(M, '.method public final update_white_balance(I)V', '''.method public final update_white_balance(I)V
        .locals 0
        invoke-virtual {p0, p1}, %(L)s->updatePresetWhiteBalance(I)V
        invoke-virtual {p0}, %(L)s->applyEadRow()V
        return-void
        .end method
        .method public final updatePresetWhiteBalance(I)V''' % {'L': L})
    s.replace(M, '''.method public final setEadMode(II[I)V
        .locals 0
        return-void
        .end method''', '''.method public final setEadMode(II[I)V
        .locals 6
        if-eqz p3, :end
        array-length v0, p3
        const/4 v1, 0x3
        if-lt v0, v1, :end
        const/16 v0, 0x28
        const/4 v2, 0x0
        :most
        if-ge v2, v1, :scale
        aget v3, p3, v2
        neg-int v3, v3
        invoke-static {v0, v3}, Ljava/lang/Math;->max(II)I
        move-result v0
        add-int/lit8 v2, v2, 0x1
        goto :most
        :scale
        new-instance v4, Ljava/lang/StringBuilder;
        invoke-direct {v4}, Ljava/lang/StringBuilder;-><init>()V
        const/4 v2, 0x0
        :next
        if-ge v2, v1, :store
        aget v3, p3, v2
        const/4 v5, 0x0
        invoke-static {v3, v5}, Ljava/lang/Math;->min(II)I
        move-result v3
        mul-int/lit8 v3, v3, 0x28
        div-int/2addr v3, v0
        if-eqz v2, :first
        const-string v5, " "
        invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
        :first
        invoke-virtual {v4, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
        add-int/lit8 v2, v2, 0x1
        goto :next
        :store
        invoke-virtual {v4}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
        move-result-object v0
        iput-object v0, p0, %(L)s->mEadRow:Ljava/lang/String;
        invoke-virtual {p0}, %(L)s->applyEadRow()V
        :end
        return-void
        .end method''' % {'L': L})
    s.replace(M, '.field public mEadSettingEnabled:Z', '.field public mEadSettingEnabled:Z\n.field public volatile mEadRow:Ljava/lang/String;')
    s.append(M, '''.method public final applyEadRow()V
        .locals 4
        iget-object v0, p0, %(L)s->mEadRow:Ljava/lang/String;
        if-eqz v0, :end
        iget-object v1, p0, %(L)s->mContext:Landroid/content/Context;
        invoke-virtual {v1}, Landroid/content/Context;->getContentResolver()Landroid/content/ContentResolver;
        move-result-object v1
        const-string v2, "ead_enabled"
        const/4 v3, 0x0
        const/4 p0, -0x2
        invoke-static {v1, v2, v3, p0}, Landroid/provider/Settings$System;->getIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)I
        move-result v1
        if-eqz v1, :end
        const-string v2, "/sys/class/mdnie/mdnie/whiteRGB"
        invoke-static {v2, v0}, %(L)s->sysfsWriteSting(Ljava/lang/String;Ljava/lang/String;)Z
        :end
        return-void
        .end method
        .method public final onEadChanged()V
        .locals 4
        iget-object v0, p0, %(L)s->mContext:Landroid/content/Context;
        invoke-virtual {v0}, Landroid/content/Context;->getContentResolver()Landroid/content/ContentResolver;
        move-result-object v0
        const-string v1, "ead_enabled"
        const/4 v2, 0x0
        const/4 v3, -0x2
        invoke-static {v0, v1, v2, v3}, Landroid/provider/Settings$System;->getIntForUser(Landroid/content/ContentResolver;Ljava/lang/String;II)I
        move-result v0
        if-nez v0, :end
        const/4 v0, 0x0
        iput-object v0, p0, %(L)s->mEadRow:Ljava/lang/String;
        const-string v0, "/sys/class/mdnie/mdnie/whiteRGB"
        const-string v1, "0 0 0"
        invoke-static {v0, v1}, %(L)s->sysfsWriteSting(Ljava/lang/String;Ljava/lang/String;)Z
        const/4 v0, 0x1
        invoke-virtual {p0, v0}, %(L)s->updatePresetWhiteBalance(I)V
        :end
        return-void
        .end method''' % {'L': L})
    o = M + '$SettingsObserver'
    s.replace(o, '''const-string p0, "EAD_ENABLED_URI onChange"
        invoke-static {v8, p0}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I
        return-void''', '''const-string p1, "EAD_ENABLED_URI onChange"
        invoke-static {v8, p1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I
        iget-object p0, p0, L%s;->this$0:%s
        invoke-virtual {p0}, %s->onEadChanged()V
        return-void''' % (o, L, L))
    # Eye comfort shield: the app says how many steps warmer or cooler the adaptive filter should be in this light
    s.replace(E, '.field public mTagetValue:D', '.field public mTagetValue:D\n.field public mBlfIndexEadOffset:I')
    s.replace(E, '''add-int/lit8 v1, p1, 0xb
        invoke-virtual {v0, v1}, Lcom/samsung/android/hardware/display/SemMdnieManager;->setNightModeStep(I)Z''', '''iget v1, p0, %(X)s->mBlfIndexEadOffset:I
        add-int/2addr v1, p1
        add-int/lit8 v1, v1, 0xb
        const/16 v2, 0x2f
        iget-boolean v3, p0, %(X)s->mColorOnPixelRatioSupported:Z
        if-eqz v3, :ead_max
        const/16 v2, 0x65
        :ead_max
        invoke-static {v1, v2}, Ljava/lang/Math;->min(II)I
        move-result v1
        invoke-virtual {v0, v1}, Lcom/samsung/android/hardware/display/SemMdnieManager;->setNightModeStep(I)Z''' % {'X': X})
    s.replace(E, '''double-to-int v2, v2
        invoke-virtual {v0, v2}, Lcom/samsung/android/hardware/display/SemMdnieManager;->setNightModeCct(I)Z''', '''double-to-int v2, v2
        iget v3, p0, %s->mBlfIndexEadOffset:I
        mul-int/lit8 v3, v3, 0x16
        sub-int/2addr v2, v3
        invoke-virtual {v0, v2}, Lcom/samsung/android/hardware/display/SemMdnieManager;->setNightModeCct(I)Z''' % X)
    d = 'com/samsung/android/displaysolution/SemDisplaySolutionManagerService'
    s.replace(d, '''if-eqz p0, :cond_0
        const-string/jumbo v0, "setEadIndexOffset("''', '''if-eqz p0, :cond_0
        iput p1, p0, %s->mBlfIndexEadOffset:I
        const-string/jumbo v0, "setEadIndexOffset("''' % X)
