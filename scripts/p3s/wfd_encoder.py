import sys
# wfd_encoder.py LIB OUT : Smart View asks for the c2 video encoder instead of the first one whose name starts with "OMX"
b=open(sys.argv[1],'rb').read(); a=b'\0OMX.Exynos.AVC.Encoder\0'; c=b'\0c2.exynos.h264.encoder\0'
assert b.count(a)==1 and len(a)==len(c); s=b.index(a)+1; b=bytearray(b.replace(a,c))
w=lambda o:int.from_bytes(b[o:o+4],'little')
import struct
ph=struct.unpack_from('<Q',b,32)[0]; n=struct.unpack_from('<H',b,56)[0]
seg=[struct.unpack_from('<IIQQQQQQ',b,ph+56*k) for k in range(n)]; seg=[x for x in seg if x[0]==1]
va=lambda o:[o-x[2]+x[3] for x in seg if x[2]<=o<x[2]+x[5]][0]
off=lambda v:[v-x[3]+x[2] for x in seg if x[3]<=v<x[3]+x[5]][0]
omx=va(b.index(b'\0OMX\0')+1); tx=[x for x in seg if x[1]&1][0]; hits=[]
for o in range(tx[2],tx[2]+tx[5]-8,4):
    i,j=w(o),w(o+4)
    if i&0x9f000000==0x90000000 and j&0xffc00000==0x91000000 and (i&31)==(j&31)==(j>>5&31)==22:
        imm=((i>>5&0x7ffff)<<2)|(i>>29&3); imm-=(imm>>20&1)<<21
        if (va(o)&~0xfff)+(imm<<12)+(j>>10&0xfff)==omx: hits.append(o)
print('comparisons:',[hex(va(o)) for o in hits]); assert len(hits)==1
o=hits[0]; t=va(s); d=((t>>12)-(va(o)>>12))&0x1fffff
b[o:o+4]=(0x90000000|(d&3)<<29|(d>>2)<<5|22).to_bytes(4,'little'); b[o+4:o+8]=(0x91000000|(t&0xfff)<<10|22<<5|22).to_bytes(4,'little')
open(sys.argv[2],'wb').write(b)
