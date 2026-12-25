# UN1CA mods/pif: Play Integrity Fix, services part. Lets the GMS/DroidGuard process read the task stack so
# PlayIntegrityHooks (framework.jar) can skip spoofing while a Google sign-in activity is on top.
# UN1CA ships this as a line-numbered diff that also renumbers a cascade of :cond_N labels. That renumbering
# is only needed because the diff inserts a label named :cond_0 that collides with existing ones. Here we
# insert a uniquely named label instead, so the two functional edits stand alone and no label is renumbered.
DEX = ['classes2.dex']
C = 'com/android/server/wm/ActivityTaskManagerService'
_FQ = 'Lcom/android/server/wm/ActivityTaskManagerService;'

def _wrap(s, sig, name, label):
    # Guard enforceTaskPermission("name()") with PlayIntegrityHooks.shouldBypassTaskPermission(mContext).
    old = ('const-string/jumbo v0, "%s()"\n'
           'invoke-static {v0}, %s->enforceTaskPermission(Ljava/lang/String;)V' % (name, _FQ))
    new = ('iget-object v0, p0, %s->mContext:Landroid/content/Context;\n'
           'invoke-static {v0}, Lio/mesalabs/unica/PlayIntegrityHooks;->shouldBypassTaskPermission(Landroid/content/Context;)Z\n'
           'move-result v0\n'
           'if-nez v0, :%s\n'
           '%s\n'
           ':%s' % (_FQ, label, old, label))
    s.inside(C, sig, old, new)

def edit(s):
    _wrap(s, 'getFocusedRootTaskInfo()Landroid/app/ActivityTaskManager$RootTaskInfo;',
          'getFocusedRootTaskInfo', 'unica_bypass_focused')
    _wrap(s, 'registerTaskStackListener(Landroid/app/ITaskStackListener;)V',
          'registerTaskStackListener', 'unica_bypass_rtsl')
