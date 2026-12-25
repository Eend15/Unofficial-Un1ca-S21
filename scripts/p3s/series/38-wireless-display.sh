# Smart View and wireless DeX. SurfaceFlinger sends a display whose surface belongs to the wireless source to the hardware composer; for that the
# 5.10 kernel's exynos-fb-hwc layer never sets a mode on the writeback display, so every frame is refused (WIN_CONFIG, EINVAL). Take the path that
# screen recording uses, where the GPU puts the picture together. To be undone once the kernel drives that display.
python3 -I - "$SYS/bin/surfaceflinger" <<'PY'
import sys
f = sys.argv[1]; b = open(f, 'rb').read()
w = lambda *x: b''.join(i.to_bytes(4, 'little') for i in x)
old = w(0x385fe3a8, 0x36283788)                                  # ldurb w8,[x29,#-2]; tbz w8,#5,<ordinary display>
assert b.count(old) == 1, b.count(old)
open(f, 'r+b').write(b.replace(old, w(0x385fe3a8, 0x140001bc)))  # b <ordinary display>
print('  * bin/surfaceflinger: wireless displays drawn by the GPU')
PY
# The donor's 64-bit source takes the first encoder called "OMX...". This vendor's OMX encoder is 32-bit: the picture handle does not fit its input
# buffer (24 bytes into 12) and every frame is dropped. The c2 encoder is in the same vendor and takes it.
L=$SYS/lib64/libremotedisplay_wfd.so; python3 -I "$HERE/wfd_encoder.py" "$L" "$W/wfd.so"; rm "$L"; mv "$W/wfd.so" "$L"; chmod 644 "$L"
