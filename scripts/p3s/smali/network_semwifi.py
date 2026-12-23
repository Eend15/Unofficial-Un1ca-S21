# Values of stock HZC2: traffic (Mbit/s) from which Wi-Fi gets fast cores, no CPU sleep and no PCIe sleep. The donor has 0, 0, 0.
DEX = 'all'
C = 'com/samsung/android/server/wifi/SemFrameworkFacade'
def edit(s):
    b = ['.locals 5', 'const/high16 v4, 0x100000']
    for r, v in (('v0', 150), ('v1', 100), ('v2', 50)): b += ['const/16 %s, 0x%x' % (r, v), 'mul-int/2addr %s, v4' % r, 'div-int/lit8 %s, %s, 0x8' % (r, r)]
    s.method(C, 'getBoosterThresholds()[I', '\n'.join(b + ['filled-new-array {v0, v1, v2}, [I', 'move-result-object v3', 'return-object v3']))
    s.method(C, 'isSupportMobileAp6G()Z', '.locals 1\nconst/4 v0, 0x0\nreturn v0')
