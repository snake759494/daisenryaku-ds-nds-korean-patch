"""호출 관계: python tools/xr.py <주소>..."""
import sys,struct
a=open('out/ext/arm9.bin','rb').read();B=0x2000000;n=len(a)//4;W=struct.unpack(f'<{n}I',a[:n*4])
def refs(v): return [B+i*4 for i,x in enumerate(W) if x==v]
def bl(t): return [B+i*4 for i,x in enumerate(W) if (x>>25)&7==5 and B+i*4+8+((x&0xffffff)-((x>>23&1)<<24))*4==t]
def fn(ad):
    i=(ad-B)//4
    while i and not((W[i]&0xffff0000)==0xe92d0000 and W[i]&0x4000): i-=1
    return B+i*4
if __name__=='__main__':
    for s in sys.argv[1:]:
        t=int(s,16); print(s,'호출',[f'{x:x}@{fn(x):x}' for x in bl(t)],'값',[f'{x:x}@{fn(x):x}' for x in refs(t)])
