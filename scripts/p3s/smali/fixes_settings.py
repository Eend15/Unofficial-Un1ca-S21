# UN1CA mods/settings for Android 17: no page for Samsung's own updates (they are meant for another phone and their app is removed),
# and a One UI version with three parts ("9.0.1") is shown as text; as a number it would crash the page
# The option to keep the system log is hidden, as on every retail phone: a test build has ro.debuggable=1, which shows it, but the policy refuses
# to store it and Developer options crashed on that.
# Battery information shows health, cycle count, manufacture date and first use like newer S models. Samsung shows them only when the battery's own
# chip was checked; this phone has no such chip, but the values are in its factory storage. Same as Samsung's own path for phones without the chip.
DEX = ['classes2.dex', 'classes3.dex']
N = 'com/samsung/android/settings/'
def edit(s):
    s.stub(N + 'privacy/SecurityDashboardUtils', 'isSecurityUpdateSupported(Landroid/content/Context;)Z', 0)
    s.stub(N + 'homepage/TopLevelSoftwareUpdatePreferenceController', 'getAvailabilityStatus()I', 3)
    s.replace(N + 'deviceinfo/softwareinfo/OneUIVersionPreferenceController', '''move-result-object p0
        invoke-static {p0}, Ljava/lang/Double;->parseDouble(Ljava/lang/String;)D
        move-result-wide v0
        goto :goto_1
        :cond_1''', 'move-result-object p0\nreturn-object p0\n:cond_1')
    s.stub('com/android/settingslib/development/AbstractLogpersistPreferenceController', 'isAvailable()Z', 0)
    s.stub(N + 'deviceinfo/batteryinfo/BatteryInfoUtils', 'isAvailableBatteryRegulatory(Landroid/content/Context;)Z', 1)
