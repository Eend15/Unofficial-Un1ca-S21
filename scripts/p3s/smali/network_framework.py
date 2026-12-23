# The S21 Ultra has a tray for two SIM cards (stock HZC2: tray count "2", for which stock always answers false).
DEX = ['classes6.dex']
def edit(s): s.method('com/android/internal/telephony/TelephonyFeatures', 'isOneTray()Z', '.locals 1\nconst/4 v0, 0x0\nreturn v0')
