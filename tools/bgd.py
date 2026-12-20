import sys
from desmume.emulator import DeSmuME
from desmume.controls import Keys,keymask
import numpy as np
e=DeSmuME();e.volume_set(0);e.open(sys.argv[1])
def f(n):
    for _ in range(n): e.cycle(with_joystick=False)
def k(x): e.input.keypad_add_key(keymask(getattr(Keys,'KEY_'+x)));f(5);e.input.keypad_rm_key(keymask(getattr(Keys,'KEY_'+x)));f(200)
f(900);k("START");k("START");k("START")
R=e.memory.unsigned
for eng,vb in((0x4000000,0x6000000),(0x4001000,0x6200000)):
    d=R.read_long(eng); print(hex(eng),hex(d))
    for b in range(4):
        c=R.read_short(eng+8+b*2); cb=vb+((c>>2)&15)*0x4000+((d>>24&7)*0x10000 if eng==0x4000000 else 0); sb=vb+((c>>8)&31)*0x800+((d>>27&7)*0x10000 if eng==0x4000000 else 0)
        print('bg',b,hex(c),'char',hex(cb),'scr',hex(sb),'on',d>>(8+b)&1)
        print("ofs",R.read_short(eng+16+b*4),R.read_short(eng+18+b*4))
        if eng==0x4001000 and b in(2,3):
            for y in range(32):
                print('  ',y,' '.join('%04x'%R.read_short(sb+(y*32+x)*2) for x in range(32)))
for base in (0x5000000,0x5000400): print([hex(R.read_short(base+i*32+28)) for i in range(16)],[hex(R.read_short(base+i*32+30)) for i in range(16)])
e.destroy()
