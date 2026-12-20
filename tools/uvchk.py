"""코드(스프라이트 구조체)와 .ad2의 잘라쓰기 사각형으로 잘림/색 견본 변화 검사. REPJ=out/rep.json 필요"""
import sys,struct,json,re;sys.path.insert(0,'tools')
import ndspy.rom
from xr import *
J=ndspy.rom.NintendoDSRom.fromFile('Daisenryaku DS - Great Strategy (Japan).nds');K=ndspy.rom.NintendoDSRom.fromFile('Daisenryaku DS - Great Strategy (Korean).nds')
I={J.filenames.filenameOf(i):i for i in range(len(J.files)) if J.filenames.filenameOf(i)}
T={n.split('/')[-1][:-4]:i for n,i in I.items() if n.endswith('.txd')}
WD={65536:256,32768:256,16384:256,8192:128,4096:64}
def imm(x): r=(x>>8&15)*2; v=x&255; return ((v>>r)|(v<<(32-r)))&0xffffffff if r else v
# 코드: 저장 명령 추적
U=set(); reg={}; st={}
for k,x in enumerate(W[:0xc0000//4]):
    if x>>28!=14: 
        continue
    if x&0x0fef0000==0x03a00000: reg[x>>12&15]=imm(x); continue
    if x&0x0fff0000==0x092d0000 or x&0x0fff0000==0x08bd0000: reg={};st={}; continue
    if x&0x0ff00ff0==0x01c000b0 and False: pass
    if (x&0x0f7000f0)==0x014000b0 or (x&0x0f7000f0)==0x00c000b0:
        o=(x>>4&0xf0)|(x&15); b=x>>16&15; r=x>>12&15; st[b,o]=reg.get(r)
        # 네 값이 차례로 있는 모든 자리
        for s in range(0,7,2):
            q=[st.get((b,o-s+t)) for t in(0,2,4,6)]
            if None not in q and q[0]<=q[2]<=256 and q[1]<=q[3]<=256: U.add((tuple(q),B+k*4))
        continue
    c=x>>25&7
    if c==5 and x>>24&1: 
        for r in(0,1,2,3,12): reg.pop(r,None)
    elif c in(0,1,2,3) and not(x&0x0c100000==0x04000000): reg.pop(x>>12&15,None)
code={}
for q,a in U: code.setdefault(q,a)
ad={}
for n,i in I.items():
    if n.endswith('.ad2'):
        d=bytes(J.files[i])
        for m in re.finditer(rb'([0-9a-zA-Z_]+)\.tga',d):
            p=m.start()+16
            if p+8<=len(d): ad.setdefault(m[1].decode(),{})[struct.unpack_from('<4H',d,p)]=n.split('/')[-1]
print('코드 사각형',len(code),'ad2',sum(map(len,ad.values())))
inn=lambda a,b:a[0]>=b[0] and a[1]>=b[1] and a[2]<=b[2] and a[3]<=b[3]
for t,s,o,k in json.load(open('out/rep.json')):
    o=(o[0],o[1],o[0]+o[2],o[1]+o[3]);k=(k[0],k[1],k[0]+k[2],k[1]+k[3]); L=[]
    for src,S in(('ad2',ad.get(t,{})),('코드',code)):
        for R,w in S.items():
            if R[2]-R[0]<=(o[2]-o[0])+24 and R[3]-R[1]<=(o[3]-o[1])+10 and inn((o[0]+1,o[1]+1,o[2]-1,o[3]-1),R): L.append((src,R,w if src=='ad2' else hex(w)))
    if L and not any(inn(k,(r[1][0],r[1][1],r[1][2]+1,r[1][3]+1)) for r in L): print('잘림',t,s,'원본',o,'한글',k,L[:2])
for t,i in T.items():
    a=J.files[i];b=K.files[i]
    if a==b or len(a) not in WD: continue
    w=WD[len(a)]
    for src,S in(('ad2',ad.get(t,{})),('코드',code if t in('menu01','menu02_db','menu02_free','menu02_scenario','menu02_wireless','saveload','menu02_option') or t[:2] in('ui','re') else {})):
        for R,n in S.items():
            if R[2]-R[0]<=4 and R[3]-R[1]<=4:
                ch=[(x,y) for y in range(R[1],max(R[3],R[1]+1)) for x in range(R[0],max(R[2],R[0]+1)) if y*w+x<len(a) and a[y*w+x]!=b[y*w+x]]
                if ch: print('견본',t,R,src,n if src=='ad2' else hex(n),ch[:3])
