import ndspy.rom,glob,struct,sys,os,json
def rom(): return ndspy.rom.NintendoDSRom.fromFile(glob.glob('*Japan*.nds')[0])
def names(r):
    d={}
    for i in range(len(r.files)):
        n=r.filenames.filenameOf(i)
        if n and '/string/' in n: d[os.path.basename(n)]=i
    return d
if __name__=='__main__':
    r=rom()
    for n,i in names(r).items():
        f=r.files[i]
        h=struct.unpack_from('<8I',f,0)
        print(n,len(f),f[:80].hex(' '))
        # fixed-record guess
        c=struct.unpack_from('<I',f)[0]; print('   count/off',c,(len(f)-4)/c)
