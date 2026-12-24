# UN1CA mods/paradigm/ead: the colour tone app reads its tables from framework-res by number. One UI 9 numbers them differently.
# The series file checks that these numbers carry the expected names in the framework of this build.
import re
IDS = {0x1070055 + i: 0x1070064 + i for i in range(16)}
IDS.update({0x1070047: 0x107004b, 0x107004b: 0x107004f, 0x107006e: 0x107007d})
DEX = 'all'
def edit(s):
    seen = 0
    for c in ('EadFlickerController', 'EadLuxController', 'EnvironmentAdaptiveDisplayService'):
        c = 'com/samsung/android/sead/' + c; t = s.read(c)
        def swap(m):
            nonlocal seen
            seen += 1; return '0x%x' % IDS[int(m.group(0), 16)]
        s.write(c, re.sub(r'\b0x107[0-9a-f]{4}\b', swap, t))
    assert seen == 19, seen
    print('framework numbers', seen)
