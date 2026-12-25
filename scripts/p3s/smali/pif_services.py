# UN1CA mods/pif: Play Integrity Fix, services part. Hunks into ActivityTaskManagerService so the system
# knows the GMS/DroidGuard process and lets PlayIntegrityHooks (in framework.jar) spoof it. No new classes.
import os, tempfile
# VERIFY at first build: ActivityTaskManagerService is smali_classes2 upstream. s.patch aborts loudly if a
# hunk does not match the port's services.jar (same S21U baseline, so expected to match).
DEX = ['classes2.dex']
PATCH = os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + '/patches/spoof/pif-services.patch'

def _mods_only(patch):
    t = open(patch, encoding='utf-8').read(); head, *secs = t.split('\ndiff --git ')
    keep = [x for x in secs if '\n--- /dev/null\n' not in ('\n' + x)]
    body = ('\ndiff --git '.join([''] + keep)).lstrip('\n')
    fd, p = tempfile.mkstemp(suffix='.patch', dir=os.environ.get('P3S_TMP')); os.close(fd)
    open(p, 'w', encoding='utf-8').write(body + '\n'); return p

def edit(s):
    s.patch(_mods_only(PATCH))
