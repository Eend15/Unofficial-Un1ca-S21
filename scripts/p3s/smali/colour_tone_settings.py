# UN1CA mods/paradigm/ead, Settings: the switch "Adaptive colour tone" is still complete in One UI 9, only hidden  (ADAPTED).
# While it is on, the white balance of the screen mode page cannot be used (both set the same thing); same as UN1CA.
DEX = ['classes3.dex']
def edit(s):
    c = 'com/samsung/android/settings/display/'
    s.stub(c + 'controller/SecEADPreferenceController', 'getAvailabilityStatus()I', 0)
    s.inside(c + 'NewModePreview', 'setEnabledExclusiveSettings()V', '''sget-object v4, Lcom/samsung/android/settings/Rune;->COMMON_CONFIG_PACKAGE_NAME_SMART_MANAGER:Ljava/lang/String;
        if-nez v0, :cond_2''', '''iget-object v4, p0, Lcom/samsung/android/settings/display/NewModePreview;->mContext:Landroid/content/Context;
        invoke-virtual {v4}, Landroid/content/Context;->getContentResolver()Landroid/content/ContentResolver;
        move-result-object v4
        const-string v5, "ead_enabled"
        invoke-static {v4, v5, v2}, Landroid/provider/Settings$System;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I
        move-result v4
        if-nez v4, :cond_2
        if-nez v0, :cond_2''', 6)
