# UN1CA mods/settings: the page can be found with the search of the Settings app
DEX = ['classes2.dex']
def edit(s):
    b = ''.join('''new-instance v0, Lcom/android/settingslib/search/SearchIndexableData;
    const-class v1, Lio/mesalabs/unica/settings/%s;
    sget-object v2, Lio/mesalabs/unica/settings/%s;->SEARCH_INDEX_DATA_PROVIDER:Lcom/android/settings/search/BaseSearchIndexProvider;
    invoke-direct {v0, v1, v2}, Lcom/android/settingslib/search/SearchIndexableData;-><init>(Ljava/lang/Class;Lcom/android/settingslib/search/Indexable$SearchIndexProvider;)V
    invoke-virtual {p0, v0}, Lcom/android/settingslib/search/SearchIndexableResourcesBase;->addIndex(Lcom/android/settingslib/search/SearchIndexableData;)V
    ''' % (c, c) for c in ('UnicaSettingsFragment', 'ui/UISettingsFragment', 'extra/ExtraSettingsFragment', 'spoof/SpoofSettingsFragment'))
    s.replace('com/android/settings/search/SearchFeatureProviderImpl$$ExternalSyntheticLambda0', 'return-object p0', b + 'return-object p0')
