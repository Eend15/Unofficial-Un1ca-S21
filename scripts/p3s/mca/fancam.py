#!/usr/bin/env python3
"""My FanCam: the person tracker (HumanPetTracker::init) loads its two models the way series 30 lets the highlight finder do it: full precision,
.tfl names. Both then run on the processor cores: this phone's GPU library cannot compile these models and lost time trying at every start
(6 seconds of video: tracking 45 -> 31 s, highlights 58 -> 46 s, measured on the phone).
usage: fancam.py LIBRARY   (after mca/apply.py; six instructions, checked before and after)"""
import hashlib, sys
IN, OUT = 'aad80573e108b51b8e47f401ced48fe08f3b527d1ff1e4730ad7ede587a26799', '39686812cc9a69728bdd782835f15e218ebbda33c14b2bbddd05765df00e2ba1'
SITES = [(0x3155c, 'c8c58d52', 'c8858e52'), (0x31564, '35008052', '75008052'), (0x31568, 'c86dac72', 'c88cad72'),   # ".nnc", NPU -> ".tfl", TFLite
         (0x318ec, '62008052', 'e2031f2a'), (0x31d0c, '62008052', 'e2031f2a'),                                       # 8 bit -> FP32, both models
         (0x2d5f0, '28008052', '08008052')]                                                                          # TFLite: GPU -> processor
p = sys.argv[1]; b = bytearray(open(p, 'rb').read()); sha = lambda: hashlib.sha256(b).hexdigest()
if sha() == OUT: sys.exit(0)
assert sha() == IN, sha()
for o, old, new in SITES:
    assert b[o:o + 4].hex() == old, (hex(o), b[o:o + 4].hex()); b[o:o + 4] = bytes.fromhex(new)
assert sha() == OUT, sha()
open(p, 'r+b').write(b)
