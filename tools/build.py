# 대전략 DS 한글패치 빌드: python tools/build.py  (작업 폴더에서 실행)
import sys,os,re,struct,glob
sys.path.insert(0,'tools')
import numpy as np, strs, ndspy.rom
SRC=glob.glob('*(Japan).nds')[0]; OUT=SRC.replace('(Japan)','(Korean)')
r=strs.rom(); names=strs.names(r)
FN={r.filenames.filenameOf(i):i for i in range(len(r.files)) if r.filenames.filenameOf(i)}
new={}                       # fileID -> bytes
rd=lambda n:bytes(new.get(FN[n],r.files[FN[n]]))
warn=[]
# ---------- 문자 부호화 ----------
half_codes=set(struct.unpack_from('<267H',rd('files/text/font_half_bg.cid'),12))
used=set()
PUN={'.':'．',',':'，','-':'－','~':'～',"'":'’','"':'”','%':'％','/':'／','·':'・','—':'ー','−':'－','[':'［',']':'］','…':'…'}
codes=[(h<<8)|l for h in list(range(0x89,0xA0))+list(range(0xE0,0xEB)) for l in range(0x40,0xFD) if l!=0x7F]
MAP={}
def tofw(c):
    if c in PUN: return PUN[c]
    if 0x21<=ord(c)<=0x7e: return chr(ord(c)+0xFEE0)
    return c
def norm(s): return ''.join(c if c in ' \n' else tofw(c) for c in s)
def isk(c): return '가'<=c<='힣'
def width(s): return sum(6 if c in ' \u3000' else 12 if isk(c) else 9 for c in s)
def enc(s,fmt=False,sp=b'\x81\x40'):
    o=b''; i=0
    while i<len(s):
        c=s[i]
        if fmt and c=='%' and i+1<len(s) and s[i+1] in 'sd': o+=s[i:i+2].encode(); i+=2; continue
        if c=='\n': o+=b'\n'
        elif c in ' \u3000': o+=sp   # 글자 단위 출력 코드가 2바이트씩 읽으므로 공백도 2바이트
        elif isk(c): o+=struct.pack('>H',MAP[c])
        else:
            c=tofw(c); b=c.encode('cp932')
            if c not in '□　￥' and int.from_bytes(b,'big') not in half_codes: warn.append(f'폰트에 없는 글자 {c!r}: {s!r}')
            o+=b
        i+=1
    return o
def wrap(p,W):
    """낱말 단위 줄바꿈. 문단 머리 □는 9px 공백."""
    lines=[];cur=''
    for w in p.split(' '):
        t=w if not cur else cur+' '+w
        if width(norm(t))<=W or not cur: cur=t
        else: lines.append(cur); cur=w
    return lines+[cur]
# ---------- 번역 읽기 ----------
KO={}
for n in names:
    k=n[:-4]
    if k in('comment','scenario'): continue
    p=f'trans/{k}.ko.txt'
    KO[k]=open(p,encoding='utf8').read().rstrip('\n').split('\n')
ja={k[:-4]:[(l.rstrip('\n').split('\t')+[''])[1].replace('\\n','\n') for l in open(f'trans/{k[:-4]}.ja.tsv',encoding='utf8')] for k in names}
for k in KO: KO[k]=[x.replace('\\n','\n') for x in KO[k]]
def rows(n): return [(int(a),b) for a,b in (l.rstrip('\n').split('\t') for l in open(f'trans/{n}.ko.txt',encoding='utf8') if l.strip())]
KO['comment']=['']*58
for i,t in rows('comment'):
    L=[x for p in t.split('|') for x in wrap(p,234)]
    if len(L)>9: warn.append(f'comment {i}: {len(L)}줄')
    KO['comment'][i]='\n'.join(L)+'\n'
KO['scenario']=['']*87
for i,t in rows('scenario'):
    L=[x for p in t.split('|') for x in wrap(p,231)]
    np_=sum(1 for x in ja['scenario'][i:i+3] if x.strip())
    if len(L)>4*np_: warn.append(f'scenario {i}: {len(L)}줄 > {4*np_}')
    # 원문과 같은 쪽수로 고르게 채운다
    for j in range(3): KO['scenario'][i+j]=''.join(x+'\n\n' for x in L[j*4:j*4+4])
A9=[]
for l in open('trans/arm9.ko.txt',encoding='utf8'):
    if '\t' in l:
        a,b=l.rstrip('\n').split('\t'); A9.append((int(a[1:],16),b.replace('\\n','\n')))   # @주소 = ARM9 안 원문의 첫 위치
EXTRA='' 
allk=sorted({c for v in KO.values() for s in v for c in s if isk(c)}|{c for _,b in A9 for c in b if isk(c)})
for c,x in zip(allk,codes): MAP[c]=x
# ---------- 폰트 ----------
def bdf(p):
    G={};cur=None
    for l in open(p,encoding='utf8'):
        t=l.split()
        if not t: continue
        if t[0]=='ENCODING': e=int(t[1])
        elif t[0]=='BBX': bb=tuple(map(int,t[1:5]))
        elif t[0]=='BITMAP': cur=[]
        elif t[0]=='ENDCHAR': G[e]=(bb,cur);cur=None
        elif cur is not None: cur.append(int(l,16)<<(0) if 0 else (int(l,16),len(l.strip())*4))
    return G
G11=bdf('tools/fonts/Galmuri11.bdf')
def glyph(c,W=12,H=12,base=12,dx=1):
    (w,h,x0,y0),rowsb=G11[ord(c)]; a=np.zeros((H,W),bool)
    for j,(v,n) in enumerate(rowsb):
        y=base-(y0+h)+j
        for i in range(w):
            if v>>(n-1-i)&1:
                X=x0+i+dx
                if 0<=y<H and 0<=X<W: a[y,X]=1
                else: warn.append(f'글리프 넘침 {c}')
    return a
KG=[glyph(c) for c in allk]
n=len(allk); print('한글 음절',n)
cid=lambda d:struct.pack('<6H',d,12,12,12,12,n)+b''.join(struct.pack('<H',MAP[c]) for c in allk)
new[FN['files/text/font_full_bg.cid']]=cid(1)
new[FN['files/text/font_full_tex.cid']]=cid(2)
px=np.concatenate([g.ravel() for g in KG]).astype(np.uint8)*14
new[FN['files/text/font_full_bg.cpd']]=(px[0::2]|px[1::2]<<4).astype(np.uint8).tobytes()
assert n<=21*42
t=np.zeros((512,256),bool)
for i,g in enumerate(KG): y,x=divmod(i,21); t[y*12:y*12+12,x*12:x*12+12]=g
new[FN['files/text/font_full_tex.txd']]=((t.astype(np.uint8)*31)<<3|7).astype(np.uint8).tobytes()
new[FN['files/text/font_full_tex_bk.txd']]=((t.astype(np.uint8)*31)<<3).astype(np.uint8).tobytes()
# 마침표·쉼표를 셀 왼쪽으로 (한글 조판에 맞춤)
def halfshift():
    for nm,fmt in(('files/text/font_half_bg',0),('files/text/font_half_tex',7),('files/text/font_half_tex_bk',8)):
        cd=rd(('files/text/font_half_bg' if fmt==0 else 'files/text/font_half_tex')+'.cid'); cs=struct.unpack_from('<267H',cd,12)
        if fmt==0:
            d=np.frombuffer(rd(nm+'.cpd'),np.uint8); p=np.stack([d&15,d>>4],1).reshape(-1,12,9).copy()
        else: T=np.frombuffer(rd(nm+'.txd'),np.uint8).reshape(-1,256).copy()
        for ch in '．，':
            i=cs.index(int.from_bytes(ch.encode('cp932'),'big'))
            if fmt==0: c=p[i]; bgv=0
            else: yy,xx=divmod(i,28); c=T[yy*12:yy*12+12,xx*9:xx*9+9]; bgv=7 if fmt==7 else 0
            ink=np.nonzero((c!=bgv).any(0))[0]; s=ink.min()-1
            if s>0: q=np.full_like(c,bgv); q[:,:9-s]=c[:,s:]; c[:]=q
        if fmt==0: q=p.ravel(); new[FN[nm+'.cpd']]=(q[0::2]|q[1::2]<<4).astype(np.uint8).tobytes()
        else: new[FN[nm+'.txd']]=T.tobytes()
halfshift()
# ---------- 문자열 파일 ----------
import re as _re
for k in KO:
    for q,t in enumerate(KO[k]):
        if _re.search('[\u3041-\u3096\u30a1-\u30fa\u4e00-\u9fff]',t): warn.append(f'미번역 {k}[{q}] {t}')
for fn,i in names.items():
    k=fn[:-4]; f=bytes(r.files[i]); c=struct.unpack_from('<I',f)[0]
    E=[enc(s) for s in KO[k]]; assert len(E)==(len(f)-4)//c,(k,len(E))
    m=max(map(len,E)); rec=c
    if m+1>c: rec=m+1; warn.append(f'{k}: 레코드 {c}->{rec}')
    new[i]=struct.pack('<I',rec)+b''.join(e.ljust(rec,b'\0') for e in E)
    # 폭 검사: 원문 최대폭 초과
    if k not in('comment','scenario'):
        lim=max(sum(12 if c not in ' 　□' and int.from_bytes(c.encode('cp932'),'big') not in half_codes else 9 for c in y) for s in ja[k] for y in s.replace('￥','\n').split('\n'))
        for q,s in enumerate(KO[k]):
            for y in norm(s).replace('￥','\n').split('\n'):
                if width(y)>lim: warn.append(f'폭 {k}[{q}] {width(y)}>{lim} {y}')
            if s.count('\n')>ja[k][q].count('\n') and s.count('\n')+1>max(x.count('\n')+1 for x in ja[k]): warn.append(f'줄 {k}[{q}]')
# ---------- ARM9 ----------
a=bytearray(r.arm9)
# 공백 폭 9 -> 6px: 1바이트 공백 4곳, 전각 공백 4곳
for a_,old,v in((0x2194,0x159A1070,0x13A01006),(0x23AC,0x159A0070,0x13A00006),(0x2B88,0x059A0070,0x03A00006),(0x3244,0x059A0070,0x03A00006),
              (0x21E4,0xE59A1070,0xE3A01006),(0x23FC,0xE59A0070,0xE3A00006),(0x2BD4,0xE59A0070,0xE3A00006),(0x3290,0xE59A0070,0xE3A00006)):
    assert struct.unpack_from('<I',a,a_)[0]==old,hex(a_)
    struct.pack_into('<I',a,a_,v)
org=bytes(r.arm9)
for j,k in A9:
    p0=j; b=org[p0:org.index(0,p0)]; j=f'@{p0:x}'; e=enc(k,True); cap=((len(b)+1+3)&~3)-1; o=0xC0000; cnt=0
    while (o:=org.find(b+b'\0',o))>=0:
        if len(e)>cap: e=enc(k,True,b' '); warn.append(f'ARM9 1바이트 공백: {k!r}') if len(e)<=cap else None
        if o%4==0 and (org[o-1]==0 or o==p0):
            if len(e)>cap: warn.append(f'ARM9 {len(e)}>{cap} {k!r}'); break
            assert not any(org[o+len(b):o+cap+1]); a[o:o+cap+1]=e.ljust(cap+1,b'\0'); cnt+=1
        o+=1
    if not cnt: warn.append(f'ARM9 미적용 {j!r}')
# ---------- 그래픽 ----------
if os.path.exists('tools/gfx.py') and '--nogfx' not in sys.argv:
    import gfx; gfx.apply(FN,rd,new,warn)
# ---------- 롬 쓰기: 크기가 같으면 제자리, 크면 사용 영역 끝에 추가 ----------
d=bytearray(open(SRC,'rb').read()); H=lambda o:struct.unpack_from('<I',d,o)[0]
d[H(0x20):H(0x20)+len(a)]=a
fat=H(0x48); end=H(0x80); end=(end+0x1FF)&~0x1FF
for i,b in sorted(new.items()):
    s,e=struct.unpack_from('<2I',d,fat+i*8)
    if len(b)<=e-s: d[s:s+len(b)]=b; struct.pack_into('<2I',d,fat+i*8,s,s+len(b))
    else:
        assert set(d[end:end+len(b)])<={0,0xFF}
        d[end:end+len(b)]=b; struct.pack_into('<2I',d,fat+i*8,end,end+len(b)); end=(end+len(b)+0x1FF)&~0x1FF
struct.pack_into('<I',d,0x80,end)
def crc16(b):
    c=0xFFFF
    for x in b:
        c^=x
        for _ in range(8): c=(c>>1)^0xA001 if c&1 else c>>1
    return c
bo=H(0x68); title='대전략 DS\nGenki'
print('원래 배너:',d[bo+0x240:bo+0x340].decode('utf-16le').rstrip('\0').replace('\n','|'))
for q in range(6):
    T=title if q in(0,) or True else None
    d[bo+0x240+q*0x100:bo+0x340+q*0x100]=T.encode('utf-16le').ljust(0x100,b'\0')
struct.pack_into('<H',d,bo+2,crc16(d[bo+0x20:bo+0x840]))
struct.pack_into('<H',d,0x15E,crc16(d[:0x15E]))
open(OUT,'wb').write(d)
print('\n'.join(dict.fromkeys(warn))); print('완료',OUT,hex(end))
