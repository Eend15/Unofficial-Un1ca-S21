# The donor's code has its own first API level (34) built in; this phone's vendor is 30.
DEX = ['classes.dex', 'classes2.dex']
A = 'const-string v0, "%d"\ninvoke-static {v0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I'
def edit(s):
    c = 'com/android/server/SystemServer'
    s.replace(c, A % 34, A % 30)                                            # real time token service: needs a vendor part
    s.replace(c, 'const-string/jumbo v15, "MAINLINE_API_LEVEL: 34"', 'const-string/jumbo v15, "MAINLINE_API_LEVEL: 30"')
    s.replace('com/android/server/power/PowerManagerUtil', A % 34, A % 30)  # tell the charger driver whether the screen is on
    s.replace('com/android/server/sepunion/EngmodeService$EngmodeTimeThread', A % 34, A % 30)
