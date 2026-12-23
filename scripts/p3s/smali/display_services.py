# mDNIe functions of the S21 Ultra panel. 37905 (donor) leaves out the game and video tuning. (UN1CA product_feature: COMMON_CONFIG_MDNIE_MODE)
DEX = 'all'
P = 'const-string v12, "%s"\ninvoke-static {v12}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I'
def edit(s):
    s.replace('com/samsung/android/hardware/display/SemMdnieManagerService', 'const-string v4, "37905"', 'const-string v4, "65303"')
    s.replace('com/android/server/power/PowerManagerUtil', P % 2, P % 3)
