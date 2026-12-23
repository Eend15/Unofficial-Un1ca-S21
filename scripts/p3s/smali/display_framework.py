# S21 Ultra values of stock HZC2; the donor's are in the comments. (UN1CA product_feature: LCD_CONFIG_HFR_*, LCD_CONFIG_SEAMLESS_*)
DEX = ['classes2.dex', 'classes6.dex']
R = 'com/samsung/android/hardware/display/RefreshRateConfig'
INT = '\ninvoke-static {v0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I\nmove-result '
def edit(s):
    s.replace(R, 'const-string v3, "89,91"\nconst-string v4, "260,2500"', 'const-string v3, "41"\nconst-string v4, "40"')     # below both: no 60/120 Hz switching, it would flicker
    s.replace(R, 'const-string v1, "2"\nconst-string v2, "60,120"\nconst-string v3, ""', 'const-string v1, "3"\nconst-string v2, "60,48,96,120"\nconst-string v3, "60"')
    s.replace('com/samsung/android/rune/CoreRune', 'const-string v0, "2"' + INT + 'v2', 'const-string v0, "3"' + INT + 'v2')
    s.replace('android/inputmethodservice/SemImsRune', 'const-string v0, "2"' + INT + 'v0', 'const-string v0, "3"' + INT + 'v0')
