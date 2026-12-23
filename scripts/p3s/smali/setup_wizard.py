# UN1CA mod setupwizard: the setup wizard asks which navigation style to use (buttons or gestures).
# Samsung shows this step only when gestures were restored from another phone or on some models; both tests now see "restored".
DEX = ['classes.dex']
def edit(s):
    for c, r in (('e7/f', ('v9', 'v11', 'v10')), ('com/sec/android/app/SecSetupWizard/SecSetupWizardActivity', ('p1', 'v0', 'v1'))):
        o = 'const-string %s, "sem_bottom_gesture_restored"\ninvoke-static {%s, %s, %s}, Landroid/provider/Settings$Global;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I\nmove-result %s' % (r[1], *r, r[0])
        s.replace(c, o, o + '\nconst/4 %s, 0x1' % r[0])
