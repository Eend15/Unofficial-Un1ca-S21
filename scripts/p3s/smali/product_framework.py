# Microphone zoom library version as in stock; build fingerprint of this ROM next to the partitions' own ones
DEX = ['classes.dex', 'classes6.dex']
def edit(s):
    for r in ('v0', 'v1'): s.replace('com/samsung/android/camera/mic/SemMultiMicManager', 'const-string %s, "07020"' % r, 'const-string %s, "08020"' % r)
    s.replace('android/content/pm/PackagePartitions', 'const-string/jumbo v2, "ro.build.fingerprint"', 'const-string/jumbo v2, "ro.unica.fingerprint"')
