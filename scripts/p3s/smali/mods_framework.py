# UN1CA mods: multiuser, csc
DEX = ['classes6.dex']
F = (('CscFeature_Common_SupportPrivateMode', 'TRUE'), ('CscFeature_Setting_EnableHwVersionDisplay', 'TRUE'),
     ('CscFeature_Wifi_SupportBlockSkipForSetupWizard', 'FALSE'), ('CscFeature_Wifi_SupportNetworkConnectionsRequired', 'FALSE'),
     ('CscFeature_Common_ConfigYuva', ''), ('CscFeature_SmartManager_ConfigSubFeatures', ''), ('CscFeature_VoiceCall_ConfigRecording', 'RecordingAllowed'))
def edit(s):
    # up to 8 users; IS_TABLET itself keeps its real value
    t = 'sput-boolean v0, Lcom/samsung/android/core/pm/multiuser/MultiUserSupportsHelper;->IS_TABLET:Z'
    s.replace('com/samsung/android/core/pm/multiuser/MultiUserSupportsHelper', t, t + '\nconst/4 v0, 0x1')
    # inside the existing method: a new method would renumber the dex file and with it the boot image profile
    b = ''.join('const-string v0, "%s"\ninvoke-virtual {v0, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\nmove-result v0\nif-eqz v0, :unica_%d\nconst-string v0, "%s"\nreturn-object v0\n:unica_%d\n'
                % (k, n, v, n) for n, (k, v) in enumerate(F))
    a = '.method private declared-synchronized blacklist get(Ljava/lang/String;)Ljava/lang/String;\n.locals 2\n'
    s.replace('com/samsung/android/feature/SemCscFeature', a + 'monitor-enter p0', a + b + 'monitor-enter p0')
    # power off lock; the original calls stay, because dropping the only use of a method also renumbers the dex file
    c = 'com/samsung/android/globalactions/util/SystemPropertiesWrapper'
    t = 'invoke-virtual {p0, v0}, Ljava/lang/String;->equalsIgnoreCase(Ljava/lang/String;)Z\nmove-result p0\nreturn p0'
    s.replace(c, 'const-string p0, "BR"\ninvoke-static {}, Landroid/os/SemSystemProperties;->getCountryIso()Ljava/lang/String;\nmove-result-object v0\n' + t,
              'const-string p0, "BR"\ninvoke-static {}, Landroid/os/SemSystemProperties;->getCountryIso()Ljava/lang/String;\nmove-result-object v0\n' + t.replace('return p0', 'const/4 p0, 0x1\nreturn p0'))
