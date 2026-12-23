# Virtual vibration sound: the S21 Ultra never had it (its audio part has no such output)
DEX = ['classes3.dex']
def edit(s): s.method('com/samsung/android/settings/asbase/vibration/VirtualVibrationSoundPreferenceController', 'getAvailabilityStatus()I', '.locals 0\nconst/4 p0, 0x3\nreturn p0')
