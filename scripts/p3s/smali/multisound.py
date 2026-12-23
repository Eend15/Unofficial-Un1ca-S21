# UN1CA mods/settings: more than five apps in Separate app sound
DEX = 'all'
def edit(s):
    c = 'com/samsung/android/setting/multisound/view/fragment/SelectMultipleAppsFragment'
    s.replace(c, 'const/4 v2, 0x5\nif-lt v1, v2, :cond_5', 'const/16 v2, 0x7fff\nif-lt v1, v2, :cond_5')
    s.replace(c, 'const/4 p2, 0x5\nconst/4 v0, 0x0\nif-lt p1, p2, :cond_2', 'const/16 p2, 0x7fff\nconst/4 v0, 0x0\nif-lt p1, p2, :cond_2')
