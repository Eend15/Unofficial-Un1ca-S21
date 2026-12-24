# UN1CA mods/settings: live blur and launcher animation type. UN1CA adds a class (FloatingFeatureHooks); that would renumber
# the dex file and break the boot profile, so the two choices are read inside the existing methods.
DEX = ['classes6.dex']
def edit(s):
    c = 'com/samsung/android/feature/SemFloatingFeature'
    trim = 'invoke-virtual {v5}, Ljava/lang/String;->trim()Ljava/lang/String;\nmove-result-object v5\n'
    nxt = 'iget-object v6, p0, Lcom/samsung/android/feature/SemFloatingFeature;->mFeatureList:Ljava/util/Hashtable;\ninvoke-virtual {v6, v0, v5}, Ljava/util/Hashtable;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;'
    s.replace(c, trim + nxt, trim + '''const-string v6, "SEC_FLOATING_FEATURE_GRAPHICS_SUPPORT_3D_SURFACE_TRANSITION_FLAG"
invoke-virtual {v6, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
move-result v6
if-eqz v6, :unica_keep
const-string v6, "persist.sys.unica.nativeblur"
invoke-static {v6, v3}, Landroid/os/SystemProperties;->getBoolean(Ljava/lang/String;Z)Z
move-result v6
if-nez v6, :unica_keep
const-string v5, "FALSE"
:unica_keep
''' + nxt)      # v3 is 1 here: on, unless the user turns it off
    a = '.method public whitelist getString(Ljava/lang/String;)Ljava/lang/String;\n.locals 1\n'
    b = '''invoke-static {p0}, Lcom/samsung/android/feature/SemFloatingFeature;->loge(Ljava/lang/Object;)V
return-object v0
:cond_0
'''
    h = 'const-string v0, ""\nif-nez p1, :cond_0\nconst-string p0, "The first argument of getString() cannot be null."\n'
    n = ''.join('if-nez v0, :unica_%d\nconst-string v0, "%s"\nreturn-object v0\n:unica_%d\nadd-int/lit8 v0, v0, -0x1\n' % (i, v, i) for i, v in enumerate(('HighEnd', 'Mass', 'LowEnd', 'LowestEnd')))
    s.replace(c, a + h + b, a.replace('.locals 1', '.locals 2') + h + b + '''const-string v1, "SEC_FLOATING_FEATURE_LAUNCHER_CONFIG_ANIMATION_TYPE"
invoke-virtual {v1, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
move-result v1
if-eqz v1, :unica_stock
const-string v0, "persist.sys.unica.launcher_anim_type"
const/4 v1, -0x1
invoke-static {v0, v1}, Landroid/os/SystemProperties;->getInt(Ljava/lang/String;I)I
move-result v0
''' + n + '''const-string v0, ""
:unica_stock
''')
