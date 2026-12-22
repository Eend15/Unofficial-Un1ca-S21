DEX = ['classes.dex']
B = 'com/samsung/android/biometrics/app/setting/'
F = 'L' + B + 'Utils$Config;->FP_FEATURE_SENSOR_IS_OPTICAL:Z'
def edit(s):
    s.replace(B + 'Utils$Config', 'sput-boolean v3, ' + F, 'const/4 v5, 0x0\nsput-boolean v5, ' + F)
    s.replace(B + 'DisplayStateManager', 'const-string p1, "google_touch_display_optical,settings=3,aod_transition_animation"', 'const-string p1, "google_touch_display_ultrasonic"')
