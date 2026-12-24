# UN1CA mod pinconfirm: Android 17 hides "confirm PIN without OK" for PINs under 6 digits in one more place
DEX = ['classes2.dex']
def edit(s): s.replace('com/android/settings/security/screenlock/AutoPinConfirmPreferenceController', 'const/4 v0, 0x6\nif-lt p0, v0, :cond_0', 'const/4 v0, 0x4\nif-lt p0, v0, :cond_0')
