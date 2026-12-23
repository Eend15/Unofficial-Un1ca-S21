#!/usr/bin/env python3
"""Replace assets in a system app without touching its code, alignment or signing block.

usage: edit_apk_assets.py IN OUT remove=ASSET... add=ASSET:FILE... replace=ASSET:FILE...
Existing entries stay at the same offsets. Removed assets leave the central directory only;
new ones are stored after the last entry. The APK Signing Block is kept, so the certificate is
unchanged, but its content digests no longer match: this only works for apps on a system partition,
where Android reads the certificate without verifying the file.
"""
import struct, sys, zipfile, zlib
src, dst, *ops = sys.argv[1:]
d = open(src, 'rb').read()
e = d.rindex(b'PK\5\6')
n, cd_size, cd = struct.unpack('<HII', d[e + 10:e + 20])
if d[cd - 16:cd] != b'APK Sig Block 42': sys.exit('no APK signing block')
blk = cd - 8 - struct.unpack('<Q', d[cd - 24:cd - 16])[0]
entries, p = [], cd
while p < cd + cd_size:
    if d[p:p + 4] != b'PK\1\2': sys.exit('bad central directory')
    nl, xl, cl = struct.unpack('<HHH', d[p + 28:p + 34]); q = p + 46 + nl + xl + cl
    entries.append((d[p + 46:p + 46 + nl].decode(), d[p:q])); p = q
names = [x for x, _ in entries]
body = bytearray(d[:blk]); extra = []; swapped = set()
for op in ops:
    kind, arg = op.split('=', 1)
    if kind == 'remove':
        if arg not in names: sys.exit(f'{arg} is not in the APK')
        entries = [x for x in entries if x[0] != arg]
    else:
        name, path = arg.split(':', 1); data = open(path, 'rb').read(); b = name.encode()
        if kind == 'replace':
            if name not in names: sys.exit(f'{name} is not in the APK')
            entries = [x for x in entries if x[0] != name]; swapped.add(name)
        elif name in names: sys.exit(f'{name} already exists')
        while (len(body) + 30 + len(b)) % 4: body += b'\0'
        common = struct.pack('<HHHHIIIHH', 0, 0, 0, 0x2821, zlib.crc32(data), len(data), len(data), len(b), 0)
        off = len(body); body += b'PK\3\4' + struct.pack('<H', 10) + common + b + data
        extra.append((name, b'PK\1\2' + struct.pack('<HH', 10, 10) + common + struct.pack('<HHHII', 0, 0, 0, 0, off) + b))
while len(body) % 4096: body += b'\0'
entries += extra; cdir = b''.join(x for _, x in entries)
block = d[blk:cd]; new_cd = len(body) + len(block)
end = d[e:e + 8] + struct.pack('<HHII', len(entries), len(entries), len(cdir), new_cd) + d[e + 20:]
open(dst, 'wb').write(bytes(body) + block + cdir + end)
z = zipfile.ZipFile(dst); o = zipfile.ZipFile(src)
if z.testzip(): sys.exit('result is damaged')
for i in o.infolist():
    if i.filename in z.namelist() and i.filename not in swapped:
        j = z.getinfo(i.filename)
        if (i.CRC, i.header_offset) != (j.CRC, j.header_offset): sys.exit(f'{i.filename} changed')
print(f'{dst}: {len(names)} -> {len(entries)} entries, signing block kept')
