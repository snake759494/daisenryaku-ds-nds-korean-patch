import sys,struct
from capstone import *
b=open('out/ext/arm9.bin','rb').read(); B=0x2000000
def dis(a,n,thumb=False):
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB if thumb else CS_MODE_ARM); md.skipdata=True
    for i in md.disasm(b[a-B:a-B+n],a):
        s=f'{i.address:07X} {i.mnemonic} {i.op_str}'
        if 'pc, #' in i.op_str and i.mnemonic.startswith('ldr'):
            o=int(i.op_str.split('#')[1].rstrip(']'),0); t=((i.address+(4 if thumb else 8))&~3)+o
            if t-B+4<=len(b): s+=f'  ; ={struct.unpack_from("<I",b,t-B)[0]:X}'
        print(s)
def refs(v):
    p=struct.pack('<I',v); o=-1
    while (o:=b.find(p,o+1))>=0: print('  ref',hex(o+B),'->',hex(v))
if __name__=='__main__':
    if sys.argv[1]=='ref':
        for x in sys.argv[2:]: refs(int(x,16))
    elif sys.argv[1]=='s':
        for x in sys.argv[2:]:
            o=-1
            while (o:=b.find(x.encode('cp932'),o+1))>=0: print(hex(o+B),b[o-20:o+50]); refs(o+B)
    else: dis(int(sys.argv[1],16),int(sys.argv[2],16),len(sys.argv)>3)
