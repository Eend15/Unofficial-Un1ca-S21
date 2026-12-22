DEX = 'all'
F = 'Lcom/android/server/biometrics/SemBiometricFeature;->FP_FEATURE_SENSOR_IS_OPTICAL:Z'
def edit(s): s.replace('com/android/server/biometrics/SemBiometricFeature', 'sput-boolean v2, ' + F, 'const/4 v0, 0x0\nsput-boolean v0, ' + F)
