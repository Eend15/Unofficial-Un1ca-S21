DEX = ['classes3.dex']
D = 'com/samsung/android/settings/display/SecDisplayUtils'
I = '\ninvoke-static {p0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I\nmove-result p0\n'
def edit(s):
    s.replace(D, 'const-string p0, "2"' + I + 'return p0', 'const-string p0, "3"' + I + 'return p0')
    s.replace(D, 'const-string p0, "2"' + I + 'if-lt p0, v1, :cond_3', 'const-string p0, "3"' + I + 'if-lt p0, v1, :cond_3')
    s.replace(D, 'const-string p0, "60,120"\ninvoke-virtual {p0, v1}, Ljava/lang/String;->split(Ljava/lang/String;)[Ljava/lang/String;', 'const-string p0, "60,48,96,120"\ninvoke-virtual {p0, v1}, Ljava/lang/String;->split(Ljava/lang/String;)[Ljava/lang/String;')
    s.replace(D, 'const-string p0, "60,120"\ninvoke-static {p0}, Landroid/text/TextUtils;->isEmpty(Ljava/lang/CharSequence;)Z', 'const-string p0, "60,48,96,120"\ninvoke-static {p0}, Landroid/text/TextUtils;->isEmpty(Ljava/lang/CharSequence;)Z')
