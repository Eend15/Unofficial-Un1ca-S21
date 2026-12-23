# The NFC page stops with an exception when the antenna position built into Settings (S24 FE: 4) is not the one of the vendor (S21 Ultra: 1).
DEX = ['classes3.dex']
A = 'const-string v1, "%s"\ninvoke-static {v1}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I\nmove-result v1\nconst-string %s, "ro.vendor.nfc.info.antpos"'
def edit(s):
    for c, r in (('NfcSettings', 'v8'), ('NfcAntennaGuideDialog', 'v3')):
        s.replace('com/samsung/android/settings/nfc/' + c, A % (4, r), A % (1, r))
