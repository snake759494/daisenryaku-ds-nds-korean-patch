import sys;sys.path.insert(0,'tools')
import gfxdump as g,zoom as z,numpy as np
from PIL import Image
def load(n,R=None):
    F=lambda p:bytes(g.r.files[g.N[p]])
    t=np.frombuffer(F(f'files/bg/chip/{n}.bgi'),np.uint8).reshape(-1,8,8); m=np.frombuffer(F(f'files/bg/scre/{n}.bgs'),'<u2').reshape(-1,32); p=g.pal(f'files/bg/palt/{n}.bgp')
    return t,m,p
def compose(t,m):
    o=np.zeros((m.shape[0]*8,256),np.uint8)
    for y in range(m.shape[0]):
        for x in range(32):
            v=int(m[y,x]); c=t[v&1023] if (v&1023)<len(t) else np.zeros((8,8),np.uint8)
            if v&0x400:c=c[:,::-1]
            if v&0x800:c=c[::-1]
            o[y*8:y*8+8,x*8:x*8+8]=c
    return o
if __name__=='__main__':
    for n in ['title_top','uibg01','uibg01n','uibg03','uibg03n','uibg05','uibg05n']:
        t,m,p=load(n); o=compose(t,m); print(n,len(t),m.shape,int((m&1023).max()),set((m>>12).ravel().tolist()),'flip',bool((m&0xc00).any()))
        z.zoom(Image.fromarray(p[o]),f'out/z_{n}.png',5)
    o=np.frombuffer(bytes(g.r.files[g.N['files/obj/obj/uiobj04.obi']]),np.uint8); px=np.stack([o&15,o>>4],1).reshape(-1,8,8); print(len(px))
    im=np.vstack([np.hstack(px[i:i+8]) for i in range(0,len(px),8)]); p=g.pal('files/obj/plt/uiobj04.bgp'); z.zoom(Image.fromarray(p[im]),'out/z_uiobj04.png',10)
    print(g.r.files[g.N['files/obj/oam/uiobj04.oba']].hex())
