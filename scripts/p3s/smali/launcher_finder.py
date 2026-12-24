# The Finder button on the home screen is on until the user turns it off (Samsung: off). A choice that is already saved stays as it is.
DEX = ['classes4.dex']
C = 'com/honeyspace/ui/common/preference/CommonSettingsDataSourceImpl'
def edit(s):
    f = 'Lcom/honeyspace/ui/common/preference/CommonSettingsDataSourceImpl'
    a = '''sget-object p2, %s;->FINDER_BUTTON:Landroidx/datastore/preferences/core/Preferences$Key;
        new-instance v2, %s$special$$inlined$createFlow$4;
        ''' % (f, f)
    b = 'invoke-direct {v2, p0, %%s, p2, v1}, %s$special$$inlined$createFlow$4;-><init>(%s;Ljava/lang/Object;Landroidx/datastore/preferences/core/Preferences$Key;Lkotlin/coroutines/Continuation;)V' % (f, f)
    s.replace(C, a + b % 'v0', a + 'sget-object v3, Ljava/lang/Boolean;->TRUE:Ljava/lang/Boolean;\n' + b % 'v3')
