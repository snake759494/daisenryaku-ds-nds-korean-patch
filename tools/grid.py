import sys
from PIL import Image
ims=[Image.open(f'out/shots/{n}.png').convert('RGB') for n in sys.argv[2:]]
c=4; h=(len(ims)+c-1)//c; S=Image.new('RGB',(c*260,h*388),(255,0,255))
for i,m in enumerate(ims): S.paste(m,(i%c*260,i//c*388))
S.save(sys.argv[1])
