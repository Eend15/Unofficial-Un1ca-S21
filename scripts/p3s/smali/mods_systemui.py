# UN1CA mods: csc (Smart View button setting, power off lock), tweaks (no scrolling text, media wave, sensor buttons without a question)
DEX = ['classes.dex', 'classes2.dex', 'classes3.dex']
T = 'sget-object p1, Landroid/text/TextUtils$TruncateAt;->%s:Landroid/text/TextUtils$TruncateAt;\ninvoke-virtual {p0, p1}, Landroid/widget/TextView;->setEllipsize(Landroid/text/TextUtils$TruncateAt;)V\n%s'
S = 'com/android/systemui/'
def edit(s):
    t = 'sput-boolean v6, Lcom/android/systemui/QpRune;->QUICK_TILE_HIDE_FROM_BAR:Z'
    s.replace(S + 'QpRune', t, 'const/4 v6, 0x1\n' + t)
    s.method(S + 'bixby2/controller/DeviceController', 'isSupportPowerOffLock()Z', '.locals 0\nconst/4 p0, 0x1\nreturn p0')
    s.replace('com/android/keyguard/CarrierText', T % ('MARQUEE', 'return-void'), T % ('END', 'return-void'))
    s.replace(S + 'statusbar/phone/SwitchableDoubleShadowTextView', T % ('MARQUEE', 'const/4 p1, 0x1'), T % ('END', 'const/4 p1, 0x0'))
    c = 'media/audiovisseekbar/renderer/track/auto/MultiWaveAreaTrackRenderer'
    t = 'iput p1, p0, Lcom/android/systemui/%s;->stepX:I' % c
    s.replace(S + c, t, 'const/16 p1, 0xa\n' + t)
    q = 'Lcom/android/systemui/qs/tiles/SensorPrivacyToggleTile;'; i = 'Lcom/android/systemui/statusbar/policy/IndividualSensorPrivacyControllerImpl;'
    s.method(S + 'qs/tiles/SensorPrivacyToggleTile', 'toggleTileState()V', '.locals 4\ninvoke-virtual {p0}, %s->getSensorId()I\nmove-result v0\n'
             'iget-object v1, p0, %s->mSensorPrivacyController:Lcom/android/systemui/statusbar/policy/IndividualSensorPrivacyController;\ncheck-cast v1, %s\n'
             'invoke-virtual {v1, v0}, %s->isSensorBlocked(I)Z\nmove-result v2\nconst/4 v3, 0x1\nxor-int/2addr v2, v3\n'
             'invoke-virtual {v1, v3, v0, v2}, %s->setSensorBlocked(IIZ)V\nreturn-void' % (q, q, i, i, i))
