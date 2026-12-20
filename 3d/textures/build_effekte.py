"""Generate tintable particle alpha masks. Requires NumPy and Pillow."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
out=Path(__file__).parent/'effekte'
out.mkdir(exist_ok=True)
y,x=np.mgrid[0:512,0:512]/255.5-1
r=np.hypot(x,y)
def soft(d,w):return np.exp(-(d/w)**2)
def spot(a,b,w,h):return np.exp(-((x-a)/w)**2-((y-b)/h)**2)
def poly(pts):
    im=Image.new('L',(512,512))
    ImageDraw.Draw(im).polygon([(round(255.5*(1+a)),round(255.5*(1+b))) for a,b in pts],255)
    return np.asarray(im)/255
def star(n,a,b):
    return poly([(np.sin(i*np.pi/n)*[a,b][i%2],-np.cos(i*np.pi/n)*[a,b][i%2]) for i in range(2*n)])
masks={
'funke':spot(0,0,.076,.38)+.58*spot(0,0,.21,.45)+spot(0,0,.18,.09),
'stern':star(5,.88,.42)+.45*soft(r,.48),
'glitzer':star(4,.91,.155)+.7*soft(r,.35)+spot(.44,-.45,.055,.055)+spot(-.46,.36,.076,.076),
'blase':soft(r-.745,.033)*(.69-.28*y)+soft(r-.69,.074)*.32+.115*(r<.74)+spot(-.34,-.46,.14,.088)+spot(-.53,-.25,.05,.058)+spot(.33,.51,.19,.06),
'dampf':.58*spot(0,.15,.46,.39)+.57*spot(-.4,.09,.26,.25)+.49*spot(.39,.065,.285,.28)+.65*spot(-.06,-.25,.32,.38),
'flamme':poly([(0,-.91),(.25,-.53),(.33,-.1),(.48,-.3),(.57,.23),(.45,.58),(.21,.76),(-.17,.77),(-.49,.53),(-.56,.19),(-.38,-.31),(-.29,.04),(-.09,-.37)])*(.63+.46*spot(0,.37,.31,.52))+.24*spot(0,.18,.51,.51),
'tropfen':np.maximum(poly([(0,-.89),(.456,.024),(-.456,.024)]),np.hypot(x,y-.25)<.51)*(.78+.18*y)+spot(-.27,.22,.07,.155),
'kristall':poly([(0,-.91),(.51,-.26),(.31,.56),(0,.91),(-.46,.29),(-.42,-.33)])*.51+poly([(0,-.91),(-.12,-.23),(0,.91),(-.46,.29),(-.42,-.33)])*.46+poly([(-.12,-.23),(.51,-.26),(.31,.56),(0,.91)])*.24,
'blitz':poly([(.06,-.86),(.56,-.86),(.135,-.15),(.52,-.15),(-.36,.91),(-.11,.16),(-.5,.16)])+.36*soft(r,.47),
'ring':soft(r-.763,.025)+.29*soft(r-.75,.071)+.27*soft(r-.625,.014)}
sheet=Image.new('RGB',(800,360),'#12213c')
draw=ImageDraw.Draw(sheet)
try:font=ImageFont.truetype('DejaVuSans.ttf',17)
except OSError:font=ImageFont.load_default()
for i,(name,mask) in enumerate(masks.items()):
    alpha=Image.fromarray(np.uint8(255*np.clip(mask*np.clip((1-r)*12,0,1),0,1))).resize((128,128),Image.Resampling.LANCZOS)
    tex=Image.new('RGBA',alpha.size,'white');tex.putalpha(alpha)
    tex.save(out/(name+'.png'),optimize=True)
    a=160*(i%5);b=180*(i//5)
    sheet.paste(tex,(a+16,b+3),alpha)
    draw.text((a+80,b+145),name.capitalize(),font=font,anchor='mm',fill='#a6ecff')
sheet.save(out/'vorschau.png')
