# The percentage under "Battery health" on the battery page (battery_page_res.py adds the line itself)
DEX = ['classes.dex']
def edit(s):
    s.inside('rc/n', 'onResume()V', 'invoke-super {p0}, Landroidx/fragment/app/k0;->onResume()V',
        'invoke-super {p0}, Landroidx/fragment/app/k0;->onResume()V\ninvoke-direct {p0}, Lrc/n;->unicaHealth()V')
    s.append('rc/n', HEALTH)
HEALTH = '''.method private unicaHealth()V
    .locals 4

    :try_start_0
    const-string v0, "unica_battery_health"

    invoke-virtual {p0, v0}, Landroidx/preference/x;->l(Ljava/lang/String;)Landroidx/preference/Preference;

    move-result-object v3

    if-eqz v3, :cond_0

    iget-object v0, p0, Lrc/n;->K:Landroid/content/Context;

    const-class v1, Landroid/os/BatteryManager;

    invoke-virtual {v0, v1}, Landroid/content/Context;->getSystemService(Ljava/lang/Class;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Landroid/os/BatteryManager;

    const/16 v1, 0x6b

    invoke-virtual {v0, v1}, Landroid/os/BatteryManager;->semGetValuesAsLong(I)[J

    move-result-object v0

    const/4 v1, 0x0

    aget-wide v0, v0, v1

    long-to-int v0, v0

    if-lez v0, :cond_0

    const/16 v1, 0x64

    if-gt v0, v1, :cond_0

    int-to-double v2, v0

    const-wide/high16 v0, 0x4059000000000000L    # 100

    div-double/2addr v2, v0

    invoke-static {}, Ljava/text/NumberFormat;->getPercentInstance()Ljava/text/NumberFormat;

    move-result-object v0

    invoke-virtual {v0, v2, v3}, Ljava/text/NumberFormat;->format(D)Ljava/lang/String;

    move-result-object v0

    const-string v1, "unica_battery_health"

    invoke-virtual {p0, v1}, Landroidx/preference/x;->l(Ljava/lang/String;)Landroidx/preference/Preference;

    move-result-object v1

    invoke-virtual {v1, v0}, Landroidx/preference/Preference;->H(Ljava/lang/CharSequence;)V
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0

    :cond_0
    :goto_0
    return-void

    :catch_0
    move-exception v0

    goto :goto_0
.end method
'''
