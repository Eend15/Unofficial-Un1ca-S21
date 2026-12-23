# S21 Ultra values of stock HZC2; the donor's are in the comments. (UN1CA product_feature: LCD_CONFIG_HFR_*, LCD_CONFIG_SEAMLESS_*)
DEX = ['classes2.dex', 'classes6.dex']
R = 'com/samsung/android/hardware/display/RefreshRateConfig'
INT = '\ninvoke-static {v0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I\nmove-result '
def edit(s):
    s.replace(R, 'const-string v3, "89,91"\nconst-string v4, "260,2500"', 'const-string v3, "41"\nconst-string v4, "40"')     # below both: no 60/120 Hz switching, it would flicker
    s.replace(R, 'const-string v1, "2"\nconst-string v2, "60,120"\nconst-string v3, ""', 'const-string v1, "3"\nconst-string v2, "60,48,96,120"\nconst-string v3, "60"')
    s.replace('com/samsung/android/rune/CoreRune', 'const-string v0, "2"' + INT + 'v2', 'const-string v0, "3"' + INT + 'v2')
    s.replace('android/inputmethodservice/SemImsRune', 'const-string v0, "2"' + INT + 'v0', 'const-string v0, "3"' + INT + 'v0')
    # dumpsys prints its own copy of these values: keep it truthful
    s.replace(R, 'const-string v1, "2"\ngoto :goto_0', 'const-string v1, "3"\ngoto :goto_0')
    s.replace(R, 'const-string v2, "60,120"\ngoto :goto_1', 'const-string v2, "60,48,96,120"\ngoto :goto_1')
    s.replace(R, 'const-string v2, "89,91"\ngoto :goto_2', 'const-string v2, "41"\ngoto :goto_2')
    s.replace(R, 'if-eqz p2, :cond_4\nconst-string v1, "260,2500"', 'if-eqz p2, :cond_4\nconst-string v1, "40"')
    ap = 'invoke-virtual {v0, %s}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n'
    s.replace(R, 'const-string v2, "HFR_SUPPORTED_REFRESH_RATE_NS: "\n' + ap % 'v2' + ap % 'v1',
              'const-string v2, "HFR_SUPPORTED_REFRESH_RATE_NS: "\n' + ap % 'v2' + 'move-object v2, v1\nif-eqz p2, :p3s_ns\nconst-string v2, "60"\n:p3s_ns\n' + ap % 'v2')
