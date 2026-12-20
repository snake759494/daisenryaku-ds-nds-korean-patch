import sys;sys.path.insert(0,'tools')
import strs,struct
import numpy as np
from PIL import Image
r=strs.rom(); F=lambda i:bytes(r.files[i])
for nm,c,p,w in (('full',4339,4340,12),('half',4347,4348,9)):
    cid=F(c); hdr=struct.unpack_from('<6H',cid); codes=struct.unpack_from('<%dH'%hdr[5],cid,12)
    print(nm,hdr,''.join(bytes([x>>8,x&255]).decode('cp932') if x>255 else chr(x) for x in codes), codes==tuple(sorted(codes)))
    d=np.frombuffer(F(p),np.uint8); px=np.stack([d&15,d>>4],1).ravel(); g=px.reshape(-1,12,w)
    n=len(g); cols=30; im=np.zeros(((n+cols-1)//cols*13,cols*(w+1)),np.uint8)
    for i,x in enumerate(g): y,xx=divmod(i,cols); im[y*13:y*13+12,xx*(w+1):xx*(w+1)+w]=x*17
    Image.fromarray(im).resize((im.shape[1]*3,im.shape[0]*3),0).save(f'out/v_{nm}_bg.png')
for nm,c in (('full',4341),('half',4349)):
    cid=F(c); hdr=struct.unpack_from('<6H',cid); codes=struct.unpack_from('<%dH'%hdr[5],cid,12)
    print(nm,hdr,''.join(bytes([x>>8,x&255]).decode('cp932') if x>255 else chr(x) for x in codes))
for i,nm in ((4342,'full'),(4344,'fullbk'),(4350,'half'),(4352,'halfbk')):
    d=np.frombuffer(F(i),np.uint8); print(nm,np.unique(d&7),np.unique(d>>3), F(i+1).hex()); im=(d>>3).reshape(-1,256).astype(np.uint8)*8
    Image.fromarray(im[:170]).resize((1024,680),0).save(f'out/v_{nm}_tex.png')
    print(im.shape, 'last used row',np.nonzero(im.any(1))[0].max())
