# UN1CA mods/settings for Android 17: older widget settings without Samsung's two colour bundles are normal, not an error
# Phones that started on Android 11 or older (first API level 30) hand vold an extra token with the screen lock. The donor's vold refuses that
# (error -22), so after a restart the right PIN was accepted but the storage stayed locked: "Phone is starting" for ever. Use the newer way.
import os
DEX = 'all'
L = 'com/android/server/locksettings/LockSettingsService'
T = '''const/16 v4, 0x1e
if-gt v3, v4, :cond_8
if-eqz p1, :cond_6
invoke-virtual {p0, p1}, L%s;->isEnterpriseUserId(I)Z''' % L
def edit(s):
    s.patch(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'patches', 'settings', 'widget-state-services.patch'))
    s.replace(L, 'iget v3, p0, L%s;->mFirstApiLevel:I\n' % L + T, 'const/16 v3, 0x1f\n' + T)
