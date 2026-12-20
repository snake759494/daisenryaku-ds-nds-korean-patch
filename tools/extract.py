import sys;sys.path.insert(0,'tools')
import strs,struct,os
r=strs.rom()
os.makedirs('out/ext',exist_ok=True); os.makedirs('out/shots',exist_ok=True); open('out/ext/arm9.bin','wb').write(bytes(r.arm9))
for n,i in strs.names(r).items():
    f=r.files[i]; c=struct.unpack_from('<I',f)[0]; out=[]
    for k in range((len(f)-4)//c):
        s=f[4+k*c:4+k*c+c].split(b'\0')[0].decode('cp932').replace('\n','\\n')
        out.append(f'{k}\t{s}')
    open(f'trans/{n[:-4]}.ja.tsv','w').write('\n'.join(out)+'\n')
