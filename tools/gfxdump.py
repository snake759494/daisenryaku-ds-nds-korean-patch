import sys,os;sys.path.insert(0,'tools')
import strs,numpy as np
from PIL import Image,ImageDraw
import ndspy.rom
r=ndspy.rom.NintendoDSRom.fromFile(os.environ['ROM']) if os.environ.get('ROM') else strs.rom()
N={r.filenames.filenameOf(i):i for i in range(len(r.files)) if r.filenames.filenameOf(i)}
def pal(n):
    d=np.frombuffer(bytes(r.files[N[n]]),'<u2').astype(int)
    return np.stack([(d&31)*255//31,((d>>5)&31)*255//31,((d>>10)&31)*255//31],1).astype(np.uint8)
def tex(txd,p):
    d=np.frombuffer(bytes(r.files[N[txd]]),np.uint8); n=len(p)
    if n<=16 and n>8:
        px=np.stack([d&15,d>>4],1).ravel(); a=np.where(px==0,0,255)
    elif n==32: px=d&31; a=(d>>5)*36
    elif n==8: px=d&7; a=(d>>3)*8
    elif n==4: px=np.stack([(d>>(2*i))&3 for i in range(4)],1).ravel(); a=np.where(px==0,0,255)
    else: px=d; a=np.where(px==0,0,255)
    L=len(px); w=256 if L>=16384 else (128 if L>=8192 else 64)
    if L<w*w//4: w=64
    px=px.reshape(-1,w); a=a.reshape(-1,w)
    return px,a
def rgba(txd,pn):
    p=pal(pn); px,a=tex(txd,p); p2=np.zeros((256,3),np.uint8); p2[:len(p)]=p[:256]
    im=np.dstack([p2[px],a.astype(np.uint8)]); 
    im=Image.fromarray(im,'RGBA'); bg=Image.new('RGBA',im.size,(90,0,90,255)); bg.alpha_composite(im); return bg.convert('RGB')
def sheet(items,out,cols=4,cell=(256,256)):
    rows=(len(items)+cols-1)//cols; S=Image.new('RGB',(cols*(cell[0]+4),rows*(cell[1]+14)),(40,40,40)); dr=ImageDraw.Draw(S)
    for i,(t,p) in enumerate(items):
        y,x=divmod(i,cols)
        try: im=rgba(t,p)
        except Exception as e: print(t,p,e); continue
        S.paste(im.crop((0,0)+cell) if im.size[1]>cell[1] else im,(x*(cell[0]+4),y*(cell[1]+14)+12)); dr.text((x*(cell[0]+4),y*(cell[1]+14)),os.path.basename(t)+str(im.size),fill=(255,255,0))
    S.save(out); print(out,S.size)
