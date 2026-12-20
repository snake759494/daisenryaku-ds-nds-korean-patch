import sys
from desmume.emulator import DeSmuME
from desmume.controls import Keys,keymask
e=DeSmuME();e.volume_set(0);e.open(sys.argv[1])
def f(n):
    for _ in range(n): e.cycle(with_joystick=False)
def k(x): e.input.keypad_add_key(keymask(getattr(Keys,'KEY_'+x)));f(5);e.input.keypad_rm_key(keymask(getattr(Keys,'KEY_'+x)));f(200)
f(900);k('START');k('START')
for base in(0x7000000,0x7000400):
    print(hex(base))
    for i in range(128):
        a,b,c=[e.memory.unsigned.read_short(base+i*8+j*2) for j in range(3)]
        if a&0x300!=0x200: print(i,'y',a&255,'x',b&511,'sz',a>>14,b>>14,'tile',c&1023,'pri',c>>10&3,'pal',c>>12,'mode',a>>10&3)
for r in(0x4000000,0x4001000): print(hex(e.memory.unsigned.read_long(r)))
e.destroy()
