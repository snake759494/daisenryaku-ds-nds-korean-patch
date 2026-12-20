import sys
from PIL import Image
p,n,c,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]) if len(sys.argv)>4 else .75
w,h=int(256*k),int(384*k); S=Image.new('RGB',(c*(w+2),-(-n//c)*(h+2)))
for i in range(n): S.paste(Image.open(f'out/shots/{p}{i+1}.png').convert('RGB').resize((w,h)),(i%c*(w+2),i//c*(h+2)))
S.save('out/g.png')
