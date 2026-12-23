# From API level 34 on this loads the AIDL credential library; this vendor has the HIDL service.
DEX = ['classes.dex']
def edit(s): s.replace('com/sec/esecomm/EsecommAdapter', 'const-string v0, "34"', 'const-string v0, "30"')
