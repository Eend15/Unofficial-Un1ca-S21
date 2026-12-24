# UN1CA mods/paradigm/brandsound: Samsung's brand sound in the sound picker is only offered on phones that started with Android 15
DEX = ['classes.dex']
def edit(s):
    f = 'sput-boolean v2, Lcom/samsung/android/secsoundpicker/util/PickerRune;->SUPPORT_SAMSUNG_BRAND_SOUND_ONEUI_7:Z'
    s.replace('com/samsung/android/secsoundpicker/util/PickerRune', f, 'const/4 v2, 0x1\n' + f)
