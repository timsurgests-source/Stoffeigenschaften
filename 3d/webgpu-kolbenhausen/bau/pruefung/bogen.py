# bogen.py ziel.jpg spalten breite name... : Kontaktbogen aus st_<name>.png
import sys
from PIL import Image
z,s,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);b=[Image.open(f'st_{n}.png').convert('RGB') for n in sys.argv[4:]]
b=[x.resize((w,round(x.height*w/x.width))) for x in b];h=max(x.height for x in b);r=(len(b)+s-1)//s;B=Image.new('RGB',(w*s+4*(s-1),h*r+4*(r-1)),(40,40,40))
for i,x in enumerate(b):B.paste(x,((i%s)*(w+4),(i//s)*(h+4)))
B.save(z,quality=88);print(B.size)
