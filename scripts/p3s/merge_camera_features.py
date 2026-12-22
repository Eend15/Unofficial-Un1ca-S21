import re,sys
d,s,u,o=sys.argv[1:5]; R=lambda p:open(p,encoding='utf-8').read(); D,S_,U=R(d),R(s),R(u)
P=re.compile(r'[ \t]*<local name\s*=\s*"([^"]+)"[^>]*?/?>[ \t]*(?:</local>)?')
f=lambda s:{m[1]:m[0].strip() for m in P.finditer(re.sub(r'<!--.*?-->','',s,flags=re.S))}
fd,fu=f(D),f(U)
# this app has SUPPORT_VIDEO_AUTO_FPS in place of the older _AUTO resolutions
fu={k:v.replace('_AUTO"','"') if 'DEFAULT_RESOLUTION' in k else v for k,v in fu.items() if not k.endswith('_AUTO_FPS') or k.startswith('SUPPORT')}; norm=lambda x:re.sub(r'\s+','',x)
# donor-only entries that describe S24 FE sensors, video modes or processing hardware
hw=re.compile(r'CAMCORDER_RESOLUTION|AUTO_FRAMING|TELE_DUAL|WIDE_NORMAL_DUAL|TRUE_HDR|CROP_ZOOM_X2|SUPER_LARGE|TILTA|ANAMORPHIC|FLASH_HIGH_RES|DIGITAL_ZOOM_UPSCALE|HIGH_BITRATE')
drop=[k for k in fd if k not in fu and hw.search(k)]
ch=[k for k in fd if k in fu and norm(fd[k])!=norm(fu[k])]; add=[k for k in fu if k not in fd]
def rep(m):
    k=m[1]
    return '' if k in drop else ('    '+fu[k] if k in fu else m[0])
out=P.sub(rep,re.sub(r'<!--.*?-->','',D,flags=re.S)); i=out.rindex('</'); 
while out[:i].count('\n') and not out[i:].startswith('</resources') and out.rfind('</',0,i)>0 and '<local' in out[i:]: i=out.rfind('</',0,i)
out=out[:i]+'\n'.join('    '+fu[k] for k in add)+'\n'+out[i:]
import xml.dom.minidom; xml.dom.minidom.parseString(out.encode()); open(o,'w',encoding='utf-8',newline='\n').write(re.sub(r'\n\s*\n+','\n',out))
print(len(fd),len(fu),'dropped',len(drop),'changed',len(ch),'added',len(add))
if "-v" in sys.argv:
  for k in ch: print('-',fd[k][:230]); print('+',fu[k][:230])
