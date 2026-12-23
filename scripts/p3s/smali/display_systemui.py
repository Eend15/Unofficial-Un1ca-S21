DEX = ['classes.dex', 'classes2.dex']
P = 'const-string %s, "%s"\ninvoke-static {%s}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I'
def edit(s):
    s.replace('com/android/systemui/BasicRune', P % ('v0', 2, 'v0'), P % ('v0', 3, 'v0'))
    s.replace('com/android/systemui/LsRune', P % ('v9', 2, 'v9'), P % ('v9', 3, 'v9'))
    s.replace('com/android/systemui/keyguard/KeyguardViewMediatorHelperImpl$$ExternalSyntheticLambda0', 'const-string p0, "60,120"', 'const-string p0, "60,48,96,120"')
