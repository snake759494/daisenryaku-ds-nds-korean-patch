import sys;sys.path.insert(0,'tools')
import gfxdump as g,numpy as np
from PIL import Image,ImageDraw
def find(n): return [k for k in g.N if k.endswith('/'+n+'.txd')][0]
def ppath(t): return t.replace('tex/tex/','tex/plt/').replace('obj/obj/','obj/plt/')[:-1]+'p'
def zoom(im,out,s,x0=0,y0=0):
    W,H=im.size; S=Image.new('RGB',(W*s+26,H*s+12),(0,0,0)); S.paste(im.resize((W*s,H*s),0),(26,12)); d=ImageDraw.Draw(S)
    for x in range(0,W,10): 
        d.line((26+x*s,12,26+x*s,12+H*s),fill=(90,90,200) if x%50 else (255,0,0)); 
        if x%20==0: d.text((26+x*s,0),str(x+x0),fill=(255,255,0))
    for y in range(0,H,10): d.line((26,12+y*s,26+W*s,12+y*s),fill=(90,90,200) if y%50 else (255,0,0)); d.text((0,12+y*s),str(y+y0),fill=(255,255,0))
    S.save(out)
if __name__=='__main__':
    for a in sys.argv[1:]:
        n,*c=a.split(':'); t=find(n); im=g.rgba(t,ppath(t)); x0=y0=0
        s=5
        if c: b=tuple(map(int,c[0].split(','))); im=im.crop(b); x0,y0=b[:2]
        zoom(im,f'out/z_{a.replace(":","_").replace(",","-")}.png',5 if im.size[0]>160 else 9,x0,y0)
