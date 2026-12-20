"""창 없는 DeSmuME 코어. 사용: python tools/emu.py <rom> <스크립트>
스크립트: 'w120 kA t128,96 s이름 L이름 S이름' (w=프레임, k=키, t=터치, s=스크린샷, S/L=상태저장/불러오기)"""
import sys,os
from desmume.emulator import DeSmuME
from desmume.controls import Keys,keymask
def run(rom,script,out='out/shots',speed=True):
    os.makedirs(out,exist_ok=True); e=DeSmuME(); e.volume_set(0); e.open(rom)
    def f(n):
        for i in range(n):
            if n-i>3: e.lib.desmume_skip_next_frame()
            e.cycle(with_joystick=False)
    global LOG; LOG=open(f'{out}/log.txt','w'); CUR=['']; HK=[]
    try:
        for t in script.split():
            CUR[0]=t
            c,a=t[0],t[1:]
            if c=='w': f(int(a))
            elif c=='k':
                m=0
                for x in a.split('+'): m|=keymask(getattr(Keys,'KEY_'+x.upper()))
                e.input.keypad_add_key(m); f(5); e.input.keypad_rm_key(m); f(25)
            elif c=='P': # P키 누른 채 유지, R키 떼기
                e.input.keypad_add_key(keymask(getattr(Keys,'KEY_'+a.upper())))
            elif c=='R': e.input.keypad_rm_key(keymask(getattr(Keys,'KEY_'+a.upper())))
            elif c=='t':
                x,y=map(int,a.split(',')); e.input.touch_set_pos(x,y); f(6); e.input.touch_release(); f(25)
            elif c=='W': # W주소=값[b|h] (16진)
                ad,v=a.split('='); z=v[-1] if v[-1] in 'hw' else 'b'; v=v.rstrip('hw'); M=e.memory.unsigned; ad=int(ad,16); v=int(v,16)
                if z=='b': M[ad]=v
                elif z=='h': M[ad]=v&255; M[ad+1]=v>>8
                else:
                    for i in range(4): M[ad+i]=v>>(8*i)&255
            elif c=='H': # H훅주소 : 실행 때 r0~r3,lr 기록 (out/shots/log.txt)
                ad=int(a,16); rg=e.memory.register_arm9
                def h(*_,ad=ad): LOG.write(f'{ad:x} r0={rg.r0&0xffffffff:x} r1={rg.r1&0xffffffff:x} r2={rg.r2&0xffffffff:x} r3={rg.r3&0xffffffff:x} lr={rg.lr&0xffffffff:x} [{CUR[0]}]\n')
                HK.append(h); e.memory.register_exec(ad,h)
            elif c=='X': # X주소:레지스터=값  실행 때 레지스터 교체
                ad,v=a.split(':'); ad=int(ad,16); rr,v=v.split('='); v=int(v,16); rg=e.memory.register_arm9
                def h(*_,rr=rr,v=v): setattr(rg,rr,v)
                HK.append(h); e.memory.register_exec(ad,h)
            elif c=='Z': # X와 같지만 한 번만
                ad,v=a.split(':'); ad=int(ad,16); rr,v=v.split('='); v=int(v,16); rg=e.memory.register_arm9; one=[1]
                def h(*_,rr=rr,v=v,one=one):
                    if one: one.clear(); setattr(rg,rr,v)
                HK.append(h); e.memory.register_exec(ad,h)
            elif c=='Y': # Y실행주소:메모리=16진바이트들
                ad,v=a.split(':'); ad=int(ad,16); mm,v=v.split('='); mm=int(mm,16); v=bytes.fromhex(v); MU=e.memory.unsigned
                def h(*_,mm=mm,v=v):
                    for i,b in enumerate(v): MU[mm+i]=b
                HK.append(h); e.memory.register_exec(ad,h)
            elif c=='U': e.memory.register_exec(int(a,16),None)
            elif c=='D': open(f'{out}/{a}.bin','wb').write(bytes(e.memory.unsigned[0x02000000:0x02400000]))
            elif c=='s': e.screenshot().save(f'{out}/{a}.png')
            elif c=='S': e.savestate.save_file(os.path.abspath(f'{out}/{a}.dst'))
            elif c=='L': e.savestate.load_file(os.path.abspath(f'{out}/{a}.dst')); f(2)
    finally: LOG.close(); e.destroy()
if __name__=='__main__': run(sys.argv[1],sys.argv[2])
