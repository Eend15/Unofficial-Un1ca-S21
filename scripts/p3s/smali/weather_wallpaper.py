# Weather wallpaper: the effect is drawn by the GPU over the owner's own photo. The app asks the AI core for a chip that can also generate whole
# pictures (an older kind, model of several GB) and hides the menu on every other chip. The feature GENWEATHER decides now.
DEX = ['classes2.dex']
def edit(s):
    c = 'db/a'
    for name, reg in (('FEATURE_WALLPAPER', 'v0'), ('FEATURE_DOWNLOAD', 'p0')):
        s.replace(c, 'const-string v0, "%s"\ninvoke-static {p0, v0}, Lcj/a;->a(Landroid/content/Context;Ljava/lang/String;)I\nmove-result %s' % (name, reg), 'const/4 %s, 0x0' % reg)
