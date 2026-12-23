# UN1CA mods/settings: search results are grouped under the main menu entry
DEX = ['classes2.dex']
def edit(s):
    c = 'com/samsung/android/settings/intelligence/search/categorizing/TopLevelKeysCollector'
    s.replace(c, '.locals 37', '.locals 38')
    s.replace(c, 'filled-new-array/range {v1 .. v36}, [Ljava/lang/String;', 'const-string v37, "top_level_unica"\nfilled-new-array/range {v1 .. v37}, [Ljava/lang/String;')
