# 그림 속 글자 한글화. apply(FN,rd,new,warn) 을 build.py 가 호출
import numpy as np,os,collections
from PIL import Image,ImageDraw,ImageFont,ImageFilter
GUK=['.#####.','.....#.','.....#.','#######','...#...','...#...','.#####.','.....#.','.....#.']
def bdf(p):
    G={};cur=None
    for l in open(p,encoding='utf8'):
        t=l.split()
        if not t: continue
        if t[0]=='ENCODING': e=int(t[1])
        elif t[0]=='DWIDTH': dw=int(t[1])
        elif t[0]=='BBX': bb=tuple(map(int,t[1:5]))
        elif t[0]=='BITMAP': cur=[]
        elif t[0]=='ENDCHAR': G[e]=(bb,cur,dw);cur=None
        elif cur is not None: cur.append((int(l,16),len(l.strip())*4))
    return G
F={k:bdf(f'tools/fonts/{v}.bdf') for k,v in {'11':'Galmuri11','11b':'Galmuri11-Bold','9':'Galmuri9','7':'Galmuri7','14':'Galmuri14'}.items()}
def crop(m):
    ys=np.nonzero(m.any(1))[0]; xs=np.nonzero(m.any(0))[0]; return m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def kern(s,f,lim):
    """글자 사이 1px 틈을 접촉이 가장 적은 곳부터 줄여 lim 폭에 맞춤"""
    g=[]; s=s.replace(' ','')
    for c in s:
        m=np.zeros((20,20)); (w,h,x0,y0),R,dw=F[f][ord(c)]
        for j,(v,n) in enumerate(R):
            for i in range(w):
                if v>>(n-1-i)&1: m[14-(y0+h)+j,i]=1
        xs=np.nonzero(m.any(0))[0]; g.append(m[:,xs[0]:xs[-1]+1])
    gap=[1]*(len(g)-1); tot=sum(x.shape[1] for x in g)+len(gap)
    cost=sorted((int((g[i][:,-1]*(dil(g[i+1][:,:1],1)[:,0])).sum()),i) for i in range(len(gap)))
    for _,i in cost:
        if tot<=lim: break
        gap[i]=0; tot-=1
    r=g[0]
    for k,x in zip(gap,g[1:]): r=np.hstack([r,np.zeros((20,k)),x])
    return crop(r)
# 아주 작은 꼬리표용 8x10 점글자 (테두리 없이 칸을 꽉 채움)
DOT={'등':'.######. .#...... .######. ........ ######## ........ ..####.. .#....#. .#....#. ..####..',
'록':'.######. ......#. .######. .#...... .######. ...#.... ######## ........ .######. ......#.',
'생':'..#..#.# ..#..#.# .#.#.### #...##.# .....#.# ........ ..####.. .#....#. .#....#. ..####..',
'산':'..#...#. ..#...#. .#.#..## #...#.#. ......#. ......#. ........ .#...... .#...... .######.',
'중':'.######. ...##... ..#..#.. .#....#. ........ ######## ...#.... ..####.. .#....#. ..####..'}
def gal(s,f):
    if f=='t': return np.concatenate([np.pad(np.array([[c=='#' for c in r] for r in DOT[c].split()],float),((0,0),(0,1))) for c in s],1)[:,:-1]
    b=f=='9b'; G=F['9' if b else f]; m=np.zeros((30,600)); x=5
    for c in s:
        if c==' ': x+={'7':3,'9':4,'9b':4}.get(f,5); continue
        (w,h,x0,y0),R,dw=G[ord(c)]
        for j,(v,n) in enumerate(R):
            for i in range(w):
                if v>>(n-1-i)&1: m[20-(y0+h)+j,x+x0+i]=1
        x+=dw
    if b: # 9px 글꼴은 굵은 판이 없으므로 그대로 사용
        pass
    return crop(m)
def neo(s,font,w,h):
    S=8; f=ImageFont.truetype(f'NanumSquareNeo-{font}.ttf',200); im=Image.new('L',(260*len(s)+100,400)); ImageDraw.Draw(im).text((20,50),s,255,font=f)
    m=crop(np.asarray(im)/255.); H=h; W=m.shape[1]*h/m.shape[0]
    if W>w:
        sq=max(w/W,.82); W2=W*sq
        if W2>w: H=h*w/W2; W2=w
        W=W2
    return np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((max(1,round(W)),max(1,round(H))),Image.LANCZOS))/255.*(1.25 if H<20 else 1)
def dil(m,r):
    o=m.copy(); H,W=m.shape
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy>r*r+(1 if r>1 else 1): continue
            a=np.zeros_like(m); a[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=m[max(0,-dy):H+min(0,-dy),max(0,-dx):W+min(0,-dx)]; o=np.maximum(o,a)
    return o
hexc=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
HINT=[]; REP=[]
def measure(op,oa,P,A,pal,amax):
    """바탕을 지운 것과 비교해 원본 글자(테두리 포함)의 실제 사각형"""
    d=np.abs(oa-A)/amax*255+np.abs(pal[op].astype(float)-pal[P]).sum(2)*(np.minimum(oa,A)>0)
    m=d>90; ys=np.nonzero(m.any(1))[0]; xs=np.nonzero(m.any(0))[0]
    return (int(xs[0]),int(ys[0]),int(xs[-1])+1,int(ys[-1])+1) if len(ys) else None
def parse():
    T=[];
    for l in open('tools/gfx_tab.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        if l[0]=='@': n,*o=l[1:].split(); T.append((n,opt(o,{}),[])); continue
        a,_,o=l.partition(' | '); p=a.split(' ',4); T[-1][2].append((*map(int,p[:4]),p[4].strip(),opt(o.split(),T[-1][1])))
    return T
def opt(o,base):
    d=dict(base)
    for x in o:
        k,e,v=x.partition('=')
        if k in('neo',): d.pop('f',None)
        if k=='f': d.pop('neo',None)
        if k in('center','left','right'): d.pop('left',None); d.pop('right',None)
        if k=='center': continue
        d[k]=v if e else True
    return d
def draw(px,al,pal,amax,region,name,warn):
    """px:팔레트 번호, al:알파(0..amax). 제자리 수정"""
    x0,y0,x1,y1,s,o=region; x1=min(x1,px.shape[1]); y1=min(y1,px.shape[0]); w=x1-x0;h=y1-y0
    P=px[y0:y1,x0:x1]; A=al[y0:y1,x0:x1]; op=P.copy(); oa=A.copy()
    # 지우기
    bg=o.get('bg')
    if bg=='row': P[:]=op[:,:1]; A[:]=oa[:,:1]
    elif bg=='rowr': P[:]=px[y0:y1,x1:x1+1]; A[:]=al[y0:y1,x1:x1+1]
    elif bg and bg[0]=='@': i,j=map(int,bg[1:].split(',')); P[:]=px[j,i]; A[:]=al[j,i]
    elif bg=='key': P[:]=px[-1,-1]; A[:]=al[-1,-1]
    elif bg in('inpaint','inred'):
        q=pal[op].astype(int); bad=q.sum(2)<600 if bg=='inpaint' else (q[:,:,0]-q[:,:,1]>70)&(q[:,:,0]-q[:,:,2]>70)&(oa>0)
        if bg=='inpaint': bad=dil(bad.astype(float),1)>0
        while bad.any():
            c=P.copy(); nb=bad.copy()
            for y,x in zip(*np.nonzero(bad)):
                v=[P[j,i] for j,i in((y,x-1),(y,x+1),(y-1,x),(y+1,x)) if 0<=j<h and 0<=i<w and not bad[j,i]]
                if v:
                    c[y,x]=collections.Counter(v).most_common(1)[0][0]; nb[y,x]=False
                    if bg=='inred': A[y,x]=min(A[j,i] for j,i in((y,x-1),(y,x+1),(y-1,x),(y+1,x)) if 0<=j<h and 0<=i<w and not bad[j,i])
            P[:]=c; bad=nb
    elif bg: P[:]=near(pal,hexc(bg)); A[:]=amax
    else: P[:]=0; A[:]=0
    if s=='~': HINT.clear(); HINT.append((name,measure(op,oa,P,A,pal,amax),x0,y0)); return
    ob=measure(op,oa,P,A,pal,amax)
    if HINT and HINT[0][0]==name and x0>=HINT[0][2] and y0>=HINT[0][3] and HINT[0][1] and ob is None: a,b,c,d=HINT[0][1]; dx=HINT[0][2]-x0; dy=HINT[0][3]-y0; ob=(a+dx,b+dy,c+dx,d+dy)
    HINT.clear()
    if ob is None: warn.append(f'원본 글자 없음 {name} {s}'); ob=(0,0,w,h)
    ox0,oy0,ox1,oy1=ob; ow=ox1-ox0; oh=oy1-oy0; LX=w if 'wide' in o else min(w,ow+2); LH=min(h,oh+2)
    # 글자색
    fg=o.get('fg','auto')
    if fg=='auto':
        dif=(op!=P)|(oa!=A); m=dif&(oa>=min(amax,max(1,oa[dif].max() if dif.any() else 1)))
        cs=collections.Counter(op[m].tolist())
        # 가장 흔한 색 중 배경과 가장 다른 색
        b=pal[P[0,0]].astype(float) if A[0,0] else np.zeros(3)
        top=[c for c,_ in cs.most_common(4)]
        c=max(top,key=lambda c:cs[c]*(np.abs(pal[c]-b).sum()+20)) if top else 1; fgc=pal[c].astype(float); fa=oa[m].max()/amax if m.any() else 1
    else:
        fgc=hexc(fg); fa=float(o.get('fa',1))
    ol=o.get('ol'); r=int(o.get('r',1)) if ol else 0; olc=hexc(ol) if ol else None; k=float(o.get('oa',1))
    if o.get('guk'): m=np.array([[c=='#' for c in l] for l in GUK],float); r=1; olc=hexc('000000')
    elif 'neo' in o: m=neo(s,o.get('font','dEb'),(w if 'wide' in o else min(w,ow))-2*r,min(h,oh)-2*r)
    else:
        fs=o['f']; seq={'t':['t','7'],'11b':['11b','11','9','7'],'11':['11','9','7'],'14':['14','11'],'9b':['9','7'],'9':['9','7'],'7':['7']}[fs]
        for f in seq:
            m=gal(s,f)
            if m.shape[1]<=LX-2*r and m.shape[0]<=LH-2*r: break
            if m.shape[1]>LX-2*r and ' ' in s:
                m=gal(s.replace(' ',''),f)
                if m.shape[1]<=LX-2*r and m.shape[0]<=LH-2*r: break
            if m.shape[0]<=LH-2*r:
                m=kern(s,f if f in F else '9',LX-2*r)
                if m.shape[1]<=LX-2*r: break
        else:
            m=kern(s,seq[-1],LX-2*r)
            if m.shape[1]>w-2*r or m.shape[0]>h-2*r: warn.append(f'그림 글자 넘침 {name} {s} {m.shape[::-1]}>{w,h}')
        if f not in(fs,'9' if fs=='9b' else fs): warn.append(f'그림 글자 축소 {name} {s}: {fs}->{f}')
    if 'neo' not in o and 'guk' not in o and f!=o['f']: warn.append(f'대체 {name} {s} {f}')
    M=np.zeros((h+8,w+80)); mh,mw=m.shape
    X=ox0+r if 'left' in o else ox1-r-mw if 'right' in o else round((ox0+ox1-mw)/2+.01); Y=round((oy0+oy1-mh)/2-.01)
    X=max(min(r,w-mw),min(X,w-mw-min(r,max(0,w-mw)))); Y=max(0,min(Y,h-mh))
    REP.append((name,s,(x0+ox0,y0+oy0,ow,oh),(x0+X-r,y0+Y-r,mw+2*r,mh+2*r)))
    M[4+Y:4+Y+mh,4+X:4+X+mw]=np.minimum(m,1)
    O=dil(M,r)*k if r else M
    if r and 'guk' not in o and r==1 and k==1 and not bg and olc.sum()>0: O=np.maximum(M,O*.85)
    M=M[4:4+h,4:4+w]; O=O[4:4+h,4:4+w]
    if 'glow' in o: O=np.clip(O-M,0,1); M=np.zeros_like(M)
    # 합성
    for y,x in zip(*np.nonzero(np.maximum(M,O)>0.04)):
        m1=M[y,x]; a=max(m1,O[y,x]) if r else m1; col=fgc*m1+olc*(1-m1) if r else fgc
        if 'glow' in o: col=olc
        a*=fa; ba=A[y,x]/amax
        if ba>0: col=col*a+pal[P[y,x]]*(1-a); a=max(ba,a)
        q=round(a*amax)
        if q: P[y,x]=near(pal,col); A[y,x]=q
def near(pal,c): return int((((pal.astype(float)-c)*[.9,1.2,.7])**2).sum(1).argmin())
def palette(b):
    d=np.frombuffer(b,'<u2').astype(int); return np.stack([(d&31)*255//31,((d>>5)&31)*255//31,((d>>10)&31)*255//31],1)
def title(px,al,pal,x0,y0,x1,y1,s,stops,white,gw,gh,outl=3,key=None,grid=None):
    """제목 로고: 글자별로 크게, 세로 색 띠 + 흰 테두리 + 검은 바깥 테두리"""
    w=x1-x0;h=y1-y0; M=np.zeros((h,w)); cw=w/len(s); S=4
    for i,c in enumerate(s):
        f=ImageFont.truetype('NanumSquareNeo-eHv.ttf',300); im=Image.new('L',(500,500)); ImageDraw.Draw(im).text((60,60),c,255,font=f)
        g=crop(np.asarray(im)/255.); g=np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((gw,gh),Image.LANCZOS))/255.
        X=int(i*cw+(cw-gw)/2); Y=(h-gh)//2; M[Y:Y+gh,X:X+gw]=np.maximum(M[Y:Y+gh,X:X+gw],g)
    W=dil(M,1); K=dil(M,outl)
    ys=np.linspace(0,1,gh); Y=(h-gh)//2
    for y in range(h):
        t=min(max((y-Y)/gh,0),1); c=np.array([np.interp(t,[p for p,_ in stops],[q[i] for _,q in stops]) for i in range(3)])
        for x in range(w):
            if K[y,x]<.3: continue
            col=c*M[y,x]+np.array(white)*max(0,W[y,x]-M[y,x]) if W[y,x]>.02 else np.zeros(3)
            px[y0+y,x0+x]=near(pal,col); al[y0+y,x0+x]=al.max()
    return M
def ppath(t): return t.replace('tex/tex/','tex/plt/').replace('obj/obj/','obj/plt/')[:-1]+'p'
def apply(FN,rd,new,warn):
    for name,_,regs in parse():
        if name.startswith('BG:'): dobg(FN,rd,new,warn,name[3:],regs); continue
        t=[k for k in FN if k.endswith('/'+name+'.txd')][0]; P=palette(rd(ppath(t))); d=np.frombuffer(rd(t),np.uint8); n=len(P)
        if n==32: px=(d&31).copy(); al=(d>>5).copy(); mx=7
        elif n==8: px=(d&7).copy(); al=(d>>3).copy(); mx=31
        elif n==16: px=np.stack([d&15,d>>4],1).ravel().copy(); al=(px>0)*1; mx=1
        else: px=d.copy(); al=(d>0)*1; mx=1
        W=128 if name in('menu02_option',) else {65536:256,32768:256,16384:256,8192:128,4096:64}[len(px)]
        px=px.reshape(-1,W).astype(int); al=al.reshape(-1,W).astype(int)
        for r in regs:
            if 'ramp' in r[5]: # 16단계 회색: 바탕 0, 글자는 가장 어두운 색
                x0,y0,x1,y1,s,o=r; q=px[y0:y1,x0:x1]; dark=int(P[1:].sum(1).argmin())+1; iy=np.nonzero(q.any(1))[0]; ix=np.nonzero(q.any(0))[0]; q0=(ix[0],iy[0],ix[-1]+1,iy[-1]+1); q[:]=0
                f='11'; m=gal(s,f)
                if m.shape[1]>x1-x0: m=gal(s.replace(' ',''),f)
                if m.shape[1]>x1-x0: m=gal(s,'9'); warn.append(f'그림 글자 축소 {name} {s}')
                mh,mw=m.shape; X=max(0,min(x1-x0-mw,(max(q0[0],q0[2]-mw-2) if 'right' in o else round((q0[0]+q0[2]-mw)/2))-int(o.get('sh',0)))); Y=max(0,min(y1-y0-mh,round((q0[1]+q0[3]-mh)/2))); REP.append((name,s,(int(x0+q0[0]),int(y0+q0[1]),int(q0[2]-q0[0]),int(q0[3]-q0[1])),(int(x0+X),int(y0+Y),mw,mh))); q[Y:Y+m.shape[0],X:X+m.shape[1]][m>0]=dark
            else:
                draw(px,al,P,mx,r,name,warn)
        # 게임이 글자의 한 점을 색 견본으로 빌려 쓰는 자리(전적 화면의 선택 막대 등)는 원본 유지
        for x,y in {'menu01':[(82,117),(91,117),(91,118),(91,119)]}.get(name,[]): v=int(d[y*W+x]); px[y,x]=v&31; al[y,x]=v>>5
        if n==32: out=(px|al<<5)
        elif n==8: out=(px|al<<3)
        elif n==16: q=px.ravel(); out=q[0::2]|q[1::2]<<4
        else: out=px
        new[FN[t]]=out.astype(np.uint8).tobytes(); assert len(new[FN[t]])==len(d)
    # 타이틀 로고는 원본 그대로 두고, 아래에 작은 한글을 자막처럼 덧붙임
    n='title_top'; o,m,tiles,pal=bgload(rd,n); al=np.ones_like(o); t=gal('대전략 DS','11b'); h0,w0=t.shape; X=(256-w0)//2; Y=107
    M=np.zeros((h0+4,w0+4)); M[2:-2,2:-2]=t; K=dil(M,1); blk=near(pal,np.zeros(3)); wht=near(pal,np.array([255,255,255]))
    q=o[Y:Y+h0+4,X-2:X+w0+2]; q[K>0]=blk; q[M>0]=wht
    bgsave(FN,new,warn,n,o,m,tiles)
    # 멀티부트 아이콘
    ic=[k for k in FN if k.endswith('icon.char')][0]; d=np.frombuffer(rd(ic),np.uint8); q=np.stack([d&15,d>>4],1).reshape(-1,8,8); im=np.vstack([np.hstack(q[i*4:i*4+4]) for i in range(4)]).copy()
    im[2:30,2:30]=15
    for tx,x,y in(('아이',5,5),('콘',13,18)): g=gal(tx,'9'); im[y:y+g.shape[0],x:x+g.shape[1]][g>0]=0
    q=np.array([im[i//4*8:i//4*8+8,i%4*8:i%4*8+8] for i in range(16)]).ravel(); new[FN[ic]]=(q[0::2]|q[1::2]<<4).astype(np.uint8).tobytes()
    # OBJ 4bpp : 행동/보급/보충/생산/수입
    t='files/obj/obj/uiobj04.obi'; d=np.frombuffer(rd(t),np.uint8); q=np.stack([d&15,d>>4],1).reshape(-1,8,8).astype(int); P=palette(rd('files/obj/plt/uiobj04.bgp'))
    for i,s in enumerate(['행동','보급','보충','생산','수입']):
        im=np.vstack([np.hstack(q[i*8:i*8+4]),np.hstack(q[i*8+4:i*8+8])]); a=(im>0)*1; w=20
        draw(im,a,P,1,(0,0,21,11,s,{'f':'9','fg':'ffffff','ol':'292929'}),'uiobj04',warn); im[a==0]=0
        for k in range(8): q[i*8+k]=im[k//4*8:k//4*8+8,k%4*8:k%4*8+8]
    q=q.ravel(); new[FN[t]]=(q[0::2]|q[1::2]<<4).astype(np.uint8).tobytes()
def bgload(rd,n):
    t=np.frombuffer(rd(f'files/bg/chip/{n}.bgi'),np.uint8).reshape(-1,8,8).copy(); m=np.frombuffer(rd(f'files/bg/scre/{n}.bgs'),'<u2').reshape(-1,32).copy(); o=np.zeros((m.shape[0]*8,256),int)
    for y in range(m.shape[0]):
        for x in range(32):
            v=int(m[y,x]); c=t[v&1023]; c=c[:,::-1] if v&0x400 else c; c=c[::-1] if v&0x800 else c; o[y*8:y*8+8,x*8:x*8+8]=c
    return o,m,t,palette(rd(f'files/bg/palt/{n}.bgp'))
def bgsave(FN,new,warn,n,o,m,t):
    """바뀐 칸만: 혼자 쓰던 타일은 제자리, 아니면 빈 타일/추가"""
    cells=[(y,x) for y in range(m.shape[0]) for x in range(32)]; T=[c.copy() for c in t]; N=len(T); old={}
    def ex(v): c=t[v&1023]; c=c[:,::-1] if v&0x400 else c; return c[::-1] if v&0x800 else c
    ch=[c for c in cells if (ex(int(m[c]))!=o[c[0]*8:c[0]*8+8,c[1]*8:c[1]*8+8]).any()]
    use=collections.Counter(int(m[c])&1023 for c in cells if c not in set(ch)); free=sorted({int(m[c])&1023 for c in ch}-set(use))
    look={}
    for i,c in enumerate(T):
        if i in free: continue
        for f,g in((0,c),(0x400,c[:,::-1]),(0x800,c[::-1]),(0xc00,c[::-1,::-1])): look.setdefault(g.tobytes(),i|f)
    m=m.copy()
    for c in ch:
        g=o[c[0]*8:c[0]*8+8,c[1]*8:c[1]*8+8].astype(np.uint8); k=g.tobytes()
        if k not in look:
            own=int(m[c])&1023
            if own in free: free.remove(own); i=own
            elif free: i=free.pop(0)
            else: i=len(T); T.append(None)
            T[i]=g.copy()
            for f,h in((0,g),(0x400,g[:,::-1]),(0x800,g[::-1]),(0xc00,g[::-1,::-1])): look.setdefault(h.tobytes(),i|f)
        m[c]=look[k]|(int(m[c])&0xf000)
    if len(T)>N: warn.append(f'BG {n} 타일 {N}->{len(T)}')
    new[FN[f'files/bg/chip/{n}.bgi']]=np.array(T,np.uint8).tobytes(); new[FN[f'files/bg/scre/{n}.bgs']]=m.astype('<u2').tobytes()
def dobg(FN,rd,new,warn,n,regs):
    o,m,t,P=bgload(rd,n); al=np.ones_like(o)
    for r in regs:
        r=list(r); r[5]=dict(r[5]); 
        if 'guk' in r[5]: r[5].setdefault('fg','ffffff')
        draw(o,al,P,1,r,n,warn)
    bgsave(FN,new,warn,n,o,m,t)
if __name__=='__main__': # 미리보기
    import sys; sys.path.insert(0,'tools'); import gfxdump as g
    new={};w=[]; FN=g.N; rd=lambda n:bytes(g.r.files[FN[n]])
    apply(FN,rd,new,w); print('\n'.join(w))
    for i,b in new.items(): g.r.files[i]=b
    import zoom
    for a in sys.argv[1:]:
        if a.startswith('BG:'):
            o,m,t,P=bgload(lambda n:bytes(g.r.files[FN[n]]),a[3:]); im=Image.fromarray(P[o].astype(np.uint8))
        elif a=='menu02_option':
            t=zoom.find(a); d=np.frombuffer(bytes(g.r.files[FN[t]]),np.uint8); im=Image.fromarray(g.pal(zoom.ppath(t))[np.stack([d&15,d>>4],1).reshape(-1,128)])
        else: t=zoom.find(a); im=g.rgba(t,zoom.ppath(t))
        im.resize((im.size[0]*4,im.size[1]*4),0).save('out/p_'+a.replace(':','_')+'.png')
    if 'REPORT' in os.environ:
        for n,t,a,b in REP:
            dy=(b[1]+b[3]/2)-(a[1]+a[3]/2); dh=b[3]-a[3]; dx=(b[0]+b[2]/2)-(a[0]+a[2]/2); ov=max(0,a[0]-b[0],b[0]+b[2]-a[0]-a[2])
            if abs(dy)>1 or abs(dh)>2 or ov>1 or b[2]<a[2]*.6: print(n,t,'원본',a,'한글',b)
        print(len(REP))
    import json; json.dump(REP,open('out/rep.json','w'))
