# Smart View, wireless DeX and apps that use this phone's OMX video encoders. ACodec::reconfigEncoder4OtherApps, which only runs for those
# encoders, asks for 512 bytes of /proc/<pid>/cmdline in a buffer of 255; Android's own check then ends the process. The donor uses Codec2 and
# never gets there. Read 254 bytes, which leaves room for the end mark that the function writes behind them.
python3 -I - "$SYS/lib64/libstagefright.so" <<'PY'
import sys
f = sys.argv[1]; b = open(f, 'rb').read()
w = lambda *x: b''.join(i.to_bytes(4, 'little') for i in x)
old = w(0x52800021, 0x52804002, 0xaa1403e3, 0x52801fe4)          # mov w1,#1; mov w2,#512; mov x3,x20; mov w4,#255
assert b.count(old) == 1, b.count(old)
open(f, 'r+b').write(b.replace(old, w(0x52800021, 0x52801fc2, 0xaa1403e3, 0x52801fe4)))
print('  * lib64/libstagefright.so: encoder buffer')
PY
