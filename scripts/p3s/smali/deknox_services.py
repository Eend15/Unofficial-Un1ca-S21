# UN1CA mods/deknox for Android 17: the services are not started: blockchain, mPOS, DualDAR, HDM, KnoxGuard
import os
DEX = 'all'
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'patches', 'deknox')
def edit(s):
    for n in ('blockchain', 'mpos', 'ddar'): s.patch('%s/%s-services.patch' % (D, n))
    s.patch(D + '/hdm-services.patch', level=('-    const-string v0, "36"', '-    const-string v0, "34"'))     # the S24 FE donor was launched with API 34
    s.patch(D + '/knoxguard-services.patch', cls=('new-instance v3, Lcom/samsung/android/knoxguard30/service/KnoxGuard30Service;', 'new-instance v3, Lcom/samsung/android/knoxguard/service/KnoxGuardSeService;'),
        init=('Lcom/samsung/android/knoxguard30/service/KnoxGuard30Service;-><init>', 'Lcom/samsung/android/knoxguard/service/KnoxGuardSeService;-><init>'), **LABELS)
# the donor numbers its labels differently here
LABELS = {'l%d' % i: x for i, x in enumerate([('-    :try_start_5e\n', '-    :try_start_5d\n'), ('-    :try_end_5e\n', '-    :try_end_5d\n'),
    ('.catchall {:try_start_5e .. :try_end_5e} :catchall_36', '.catchall {:try_start_5d .. :try_end_5d} :catchall_35'), ('goto/16 :goto_5c', 'goto/16 :goto_5b'),
    ('-    :catchall_36\n', '-    :catchall_35\n'), ('-    :goto_5c\n', '-    :goto_5b\n')])}
