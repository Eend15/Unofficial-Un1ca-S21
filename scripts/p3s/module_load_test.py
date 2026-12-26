# IN OUT OLDNAME NEWNAME : copy of a module under another name, without exports, whose init returns -1 at once: goes through every load step
import struct, sys
d = bytearray(open(sys.argv[1], 'rb').read()); old, new = sys.argv[3].encode(), sys.argv[4].encode(); assert len(old) == len(new)
off, = struct.unpack_from('<Q', d, 0x28); n, si = struct.unpack_from('<HH', d, 0x3c)
S = [struct.unpack_from('<IIQQQQIIQQ', d, off + 64 * i) for i in range(n)]
nm = lambda i: bytes(d[S[si][4] + S[i][0]:d.index(b'\0', S[si][4] + S[i][0])]).decode()
done = []
for i in range(n):
    N, (o, z) = nm(i), S[i][4:6]
    if N == '.gnu.linkonce.this_module' or N == '.modinfo':
        b = d[o:o + z]; key = old if 'this' in N else b'name=' + old; assert b.count(key + b'\0') == 1, (N, b.count(key))
        d[o:o + z] = b.replace(key + b'\0', (new if 'this' in N else b'name=' + new) + b'\0'); done.append(N)
    if N.startswith(('__ksymtab', '__kcrctab', '.rela__ksymtab', '.rela__kcrctab')) and N != '__ksymtab_strings': struct.pack_into('<Q', d, off + 64 * i + 32, 0)
    if N == '.init.text': struct.pack_into('<II', d, o, 0x12800000, 0xd65f03c0); done.append(N)
assert sorted(done) == ['.gnu.linkonce.this_module', '.init.text', '.modinfo'], done
open(sys.argv[2], 'wb').write(d)
