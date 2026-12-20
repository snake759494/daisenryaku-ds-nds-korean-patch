# 롬의 그림 전체를 바둑판으로 펼침
import sys;sys.path.insert(0,'tools')
import gfxdump as g,numpy as np,os
from PIL import Image,ImageDraw
N=g.N;B=lambda n:bytes(g.r.files[N[n]])
def bg(n,base,pn=None):
    t=np.frombuffer(B(f'{base[0]}/{n}.bgi'),np.uint8); s=B(f'{base[1]}/{n}.bgs'); p=g.pal(pn or f'{base[2]}/{n}.bgp'); bad=len(p)<=16
    t=(np.stack([t&15,t>>4],1).reshape(-1,8,8) if bad else t[:len(t)//64*64].reshape(-1,8,8)); m=np.frombuffer(s,'<u2'); W=32
    if len(m)==400: W=20
    if len(m)%W: W=22 if len(m)%22==0 else W
    H=len(m)//W; o=np.zeros((H*8,W*8),int)
    for i in range(W*H):
        v=int(m[i]);c=t[(v&1023)%len(t)]; c=c[:,::-1] if v&0x400 else c; c=c[::-1] if v&0x800 else c; y,x=divmod(i,W); o[y*8:y*8+8,x*8:x*8+8]=c+(v>>12)*16*bad
    p2=np.zeros((256,3),np.uint8);p2[:len(p)]=p; return Image.fromarray(p2[o])
def grid(ims,out,cols,cell,sc=1):
    cw,ch=cell; R=(len(ims)+cols-1)//cols; S=Image.new('RGB',(cols*(cw+2),R*(ch+11)),(60,60,60)); d=ImageDraw.Draw(S)
    for i,(n,im) in enumerate(ims):
        y,x=divmod(i,cols); k=min(cw/im.size[0],ch/im.size[1],sc); im=im.resize((int(im.size[0]*k),int(im.size[1]*k)),Image.LANCZOS if k<1 else 0); S.paste(im,(x*(cw+2),y*(ch+11)+10)); d.text((x*(cw+2),y*(ch+11)-1),n,fill=(255,255,0))
    S.save(out)
def tx(d): return sorted(k for k in N if k.startswith(d) and k.endswith('.txd'))
def pp(t):
    for a in(t.replace('tex/tex/','tex/plt/').replace('obj/obj/','obj/plt/')[:-1]+'p',):
        if a in N: return a
    b=os.path.basename(t)[:-4]; return next((k for k in N if k.endswith('.txp') and os.path.basename(k).startswith(b)),None)
