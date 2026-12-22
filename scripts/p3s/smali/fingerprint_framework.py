# S21 Ultra reader: ultrasonic, under the display. The donor's is optical. (UN1CA product_feature/fingerprint, other direction)
DEX = ['classes2.dex', 'classes6.dex']
O, N = '"google_touch_display_optical,settings=3,aod_transition_animation"', '"google_touch_display_ultrasonic"'      # N: stock S21 Ultra value
P = 'com/samsung/android/bio/fingerprint/SemFingerprintManager'
def edit(s):
    s.replace(P, 'const-string/jumbo v0, ' + O, 'const-string/jumbo v0, ' + N)
    s.replace(P, 'const-string/jumbo p0, ' + O, 'const-string/jumbo p0, ' + N)
    s.method(P + '$Characteristics', 'getSensorType()I', '.locals 0\nconst/4 p0, 0x3\nreturn p0')
    f = 'iput-byte %s, p0, Landroid/hardware/fingerprint/HidlFingerprintSensorConfig;->sensorType:B'
    s.replace('android/hardware/fingerprint/HidlFingerprintSensorConfig', ':cond_2\n' + f % 'v3', ':cond_2\n' + f % 'v2')   # 2 = under display, ultrasonic
