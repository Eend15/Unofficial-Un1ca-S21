# UN1CA mods: pinconfirm, outdoor, monotype, csc (network speed, power off lock), settings (real model name, full One UI version)
DEX = ['classes2.dex', 'classes3.dex']
N = 'com/samsung/android/settings/'
def z(d, e, r): return ('invoke-static {}, Lcom/samsung/android/feature/SemCscFeature;->getInstance()Lcom/samsung/android/feature/SemCscFeature;\nmove-result-object v0\n'
    'const-string %s, "CscFeature_Common_SupportZProjectFunctionInGlobal"\nconst/4 %s, 0x0\n'
    'invoke-virtual {v0, %s, %s}, Lcom/samsung/android/feature/SemCscFeature;->getBoolean(Ljava/lang/String;Z)Z\nmove-result v0\n%s' % (d, e, d, e, r))
def edit(s):
    c = 'com/android/settings/password/ChooseLockPassword$ChooseLockPasswordFragment'
    s.replace(c, 'const/4 v4, 0x6\nif-lt v2, v4, :cond_16', 'const/4 v4, 0x4\nif-lt v2, v4, :cond_16')
    s.replace(c, 'const/4 p2, 0x6\nif-lt p1, p2, :cond_3', 'const/4 p2, 0x4\nif-lt p1, p2, :cond_3')
    s.method(N + 'display/controller/SecOutDoorModePreferenceController', 'isAvailable()Z', '.locals 0\nconst/4 p0, 0x1\nreturn p0')
    s.method(N + 'display/SecDisplayUtils', 'isInvalidFont(Landroid/content/Context;Ljava/lang/String;)Z', '.locals 0\nconst/4 p0, 0x0\nreturn p0')
    t = 'sput-boolean v0, Lcom/samsung/android/settings/notification/StatusBarNetworkSpeedController;->SUPPORT_NETWORK_SPEED:Z'
    s.replace(N + 'notification/StatusBarNetworkSpeedController', z('v1', 'v2', t), 'const/4 v0, 0x1\n' + t)
    s.replace(N + 'notification/ConfigureNotificationMoreSettings$1', z('v1', 'v2', 'if-nez v0, :cond_2'), 'const/4 v0, 0x1\nif-nez v0, :cond_2')
    for t in ('if-eqz v0, :cond_1f', 'if-eqz v0, :cond_4'): s.replace(N + 'eternal/provider/items/NotificationsItem', z('v2', 'v3', t), 'const/4 v0, 0x1\nconst/4 v3, 0x0\n' + t)
    s.replace(N + 'security/PowerOffLockPreferenceController', 'if-nez p0, :cond_0\ngoto :goto_0\n:cond_0', 'goto :cond_0\n:cond_0')
    s.method(N + 'deviceinfo/softwareinfo/OneUIVersionPreferenceController', 'isDeviceWithMicroVersion()Z', '.locals 0\nconst/4 p0, 0x1\nreturn p0')
    s.replace(N + 'deviceinfo/aboutphone/ModelNameGetter', 'const-string v2, "ro.product.model"', 'const-string v2, "ro.boot.em.model"')
