# UN1CA patch bluetooth/sbm: this phone's own Bluetooth app switches A2DP SBM on, the donor's switches it off
DEX = ['classes.dex']
def edit(s):
    o = 'invoke-direct {p2, p1, p3, p4}, Lcom/android/bluetooth/a2dp/A2dpSbmManager;-><init>(ZLandroid/media/AudioManager;Lcom/android/bluetooth/btservice/AdapterService;)V'
    s.replace('com/android/bluetooth/a2dp/A2dpService', o, 'const/4 p1, 0x1\n' + o)
