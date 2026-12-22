DEX = ['classes.dex']
F = 'Lcom/android/systemui/LsRune;->SECURITY_FINGERPRINT_IN_DISPLAY_OPTICAL:Z'
def edit(s): s.replace('com/android/systemui/LsRune', 'sput-boolean v3, ' + F, 'const/4 v0, 0x0\nsput-boolean v0, ' + F)
