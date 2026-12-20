"""Generate Y-up scenery GLBs. Requires numpy and scipy."""
import struct,json,random
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from math import *
from pathlib import Path
out=Path(__file__).parent/'umgebung'
out.mkdir(exist_ok=True)
random.seed(33)
V=[];N=[];C=[]
wood='935534';oak='db9655';dark='41384a';metal='476078';gold='ffba46';ice='ecfaff';aqua='42dce6';red='ed5447';green='5bad56';stone='8e93a6'
def shape(p,c,xyz,r=(0,0,0)):
 p=Rotation.from_euler('xyz',r).apply(p)+xyz
 h=ConvexHull(p)
 for f,e in zip(h.simplices,h.equations):
  a,b,d=p[f];n=e[:3]
  if np.dot(np.cross(b-a,d-a),n)<0:b,d=d,b
  V.extend([a,b,d]);N.extend([n]*3)
  col=(np.array(list(bytes.fromhex(c)))/255)**2.2
  C.extend([np.clip(np.round(255*col*(.92+.11*n[1])),0,255)]*3)
def box(c,x,y,z,w,h,d,r=0):
 shape([(i*w/2,j*h/2,k*d/2) for i in [-1,1] for j in [-1,1] for k in [-1,1]],c,(x,y,z),(0,0,r))
def cyl(c,x,y,z,a,h,b=None,n=10,r=(0,0,0)):
 if b is None:b=a
 shape([(u*cos(i*tau/n),v,u*sin(i*tau/n)) for u,v in [(a,-h/2),(b,h/2)] for i in range(n)],c,(x,y,z),r)
def ball(c,x,y,z,w,h=None,d=None):
 p=[(0,-1,0),(0,1,0)]
 for j in [-1,1]:
  for i in range(7):
   t=(i+j*.25)*tau/7;s=random.uniform(.78,1)
   p.append((s*cos(t),j*random.uniform(.32,.54),s*sin(t)))
 shape(np.array(p)*[w,h or w,d or w],c,(x,y,z))
def save(name):
 p=np.array(V,dtype='<f4');p[:,1]-=p[:,1].min()
 chunks=[p.tobytes(),np.array(N,dtype='<f4').tobytes(),np.array(C,dtype='u1').tobytes()]
 data=b''.join(chunks);data+=b'\0'*(-len(data)%4)
 acc=[dict(bufferView=i,componentType=5121 if i==2 else 5126,count=len(p),type='VEC3') for i in range(3)]
 acc[0].update(min=p.min(0).tolist(),max=p.max(0).tolist())
 # use RGBA for 4-byte alignment
 chunks[2]=np.column_stack((C,np.full(len(p),255))).astype('u1').tobytes()
 data=b''.join(chunks)
 acc[2].update(type='VEC4',normalized=True)
 obj=dict(asset={'version':'2.0'},scene=0,scenes=[{'nodes':[0]}],nodes=[dict(mesh=0,name=name)],meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,COLOR_0=2),material=0)])],materials=[dict(pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.84))],buffers=[dict(byteLength=len(data))],bufferViews=[dict(buffer=0,byteOffset=sum(map(len,chunks[:i])),byteLength=len(q),target=34962) for i,q in enumerate(chunks)],accessors=acc)
 j=json.dumps(obj,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 glb=struct.pack('<4s4I',b'glTF',2,28+len(j)+len(data),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(data),b'BIN\0')+data
 assert len(glb)<100000,(name,len(glb))
 (out/(name+'.glb')).write_bytes(glb)
 V.clear();N.clear();C.clear()
X=(pi/2,0,0);Z=(0,0,pi/2)
for i,(a,b,c) in enumerate([('347e50','70ba50','abd956'),('207269','369d78','7bcd76'),('b7513d','ed8538','ffbd42')]):
 cyl(wood,0,.8,0,.21,1.6,.12,8)
 for s in [-1,1]:cyl(wood,s*.24,1.19,0,.1,.84,.065,7,(0,0,-s*.75))
 for k in range(5):
  t=k*tau/5
  ball([a,b,b,a,b][k],.53*cos(t),1.68+.13*sin(3*t),.51*sin(t),.67-i*.06,.64+i*.07,.67)
 ball(c,.1,2.25+i*.18,0,.85,.77+i*.18,.82)
 if i==0:
  for k in range(7):ball(red,.97*cos(k),1.58+.22*sin(k*4),.97*sin(k),.096)
 save('laubbaum_'+str(i+1))
for i in range(3):
 cyl(wood,0,.55,0,.18,1.1,.12)
 for j in range(3+i%2):
  w=.99-.165*j-.16*(i%2);y=1.08+j*.57
  cyl(['205a56','247663','369576','69bc86'][j],0,y,0,w,1.24,.025,9)
  if i==2:cyl(ice,0,y+.18,0,w*.85,1.12,.01,9)
 save(['nadelbaum_1','nadelbaum_2','nadelbaum_schnee'][i])
for i in range(2):
 for j in [-1,1,0]:ball(['429458','75b93e','62b962'][j+1],j*.35,.32,0,.4,.38 if j else .58,.46)
 if i:
  for j in range(8):ball('fa7082',.58*cos(j),.55+.18*sin(2*j),.32*sin(j),.084)
 save('busch_'+str(i+1))
for i,name in enumerate(['fels_klein','fels_mittel','fels_gross','uferstein']):
 w=[.31,.55,.92,.49][i]
 ball(stone,0,0,0,w,w*[.74,.94,1.15,.42][i],w*.81)
 ball('657388',w*.63,-.26*w,0,w*.53,w*.38,w*.55)
 save(name)
for i in range(17):
 t=i*2.4;h=.34+.29*random.random()
 cyl([green,'8bca43','398552'][i%3],.24*cos(t),h/2,.23*sin(t),.069,h,0,4,(.4*sin(t),0,-.4*cos(t)))
save('grasbueschel')
for i in range(3):
 x=(i-1)*.23;y=[.29,.43,.32][i]
 cyl(green,x,y/2,0,.022,y,n=5)
 for j in range(5):
  t=j*tau/5
  cyl([ice,'ff7793',gold][i],x+.082*cos(t),y+.06*sin(t),.05-.055*sin(t),.061,.04,n=6,r=(.78,0,0))
 ball(gold,x,y+.027,.08,.048)
save('blumen')
for s in [-1,1]:
 box(wood,s*.88,.49,0,.18,.98,.18)
 cyl(oak,s*.88,1,0,.16,.17,0,4)
 for y in [.34,.75]:cyl(dark,s*.88,y,.16,.035,.04,n=6,r=X)
for y in [.34,.75]:box(oak,0,y,.02,1.94,.16,.2)
save('zaun')
cyl(metal,0,.94,0,.09,1.88,.056)
for y,w,h,c in [(.16,.18,.32,metal),(.33,.145,.05,gold),(1.85,.26,.1,metal),(2.12,.21,.45,'ffdf81'),(2.36,.29,.07,gold)]:
 cyl(c,0,y,0,w,h,n=8)
for i in range(4):cyl(metal,.21*cos(i*pi/2),2.12,.21*sin(i*pi/2),.024,.46,n=5)
cyl(metal,0,2.51,0,.32,.25,.04,8);ball(gold,0,2.67,0,.07)
save('laterne')
for s in [-1,1]:
 for z in [-.19,.19]:box(metal,s*.59,.23,z,.105,.46,.12)
 box(metal,s*.59,.7,-.22,.09,.58,.09)
for z in [-.2,0,.2]:box(oak,0,.47,z,1.6,.09,.18)
for y in [.73,.94]:box(wood,0,y,-.15,1.6,.18,.09)
save('bank')
cyl(wood,0,.83,0,.08,1.66)
for s in [-1,1]:
 y=1.19+s*.18
 box(oak,s*.09,y,0,1.05,.26,.21)
 box(oak,s*.6,y,0,.19,.19,.2,pi/4)
 box(['268e82',red][s==1],s*.34,y,.11,.25,.11,.025)
 cyl(dark,0,y,.11,.035,.04,n=7,r=X)
save('wegweiser')
for y,w,h,c in [(.14,1.05,.28,stone),(.31,1.12,.13,'c7c4c0'),(.39,.93,.04,aqua),(.69,.17,.62,stone),(.99,.52,.12,'c7c4c0'),(1.06,.46,.04,aqua),(1.19,.09,.25,aqua)]:
 cyl(c,0,y,0,w,h,n=16)
for i in range(8):cyl(aqua,.46*cos(i*pi/4),.71,.46*sin(i*pi/4),.045,.65,n=6)
ball(aqua,0,1.36,0,.14)
save('brunnen')
box(wood,0,.38,0,.74,.74,.74)
for s in [-1,1]:
 for j in [-1,1]:
  box(oak,s*.34,.38,j*.34,.1,.76,.1)
  box(oak,0,.38+s*.34,j*.34,.76,.1,.1)
  box(oak,s*.34,.38+j*.34,0,.1,.1,.76)
 box(oak,0,.38,s*.38,.87,.09,.04,.785)
save('kiste')
def barrel(c,b):
 cyl(c,0,.46,0,.36,.92,n=12)
 for y in [.06,.26,.68,.87]:cyl(b,0,y,0,.38,.062,n=12)
 cyl(dark,.15,.94,0,.061,.04)
barrel(oak,metal);save('fass')
for i in range(8):box(oak if i%3 else 'bb7645',0,.39,(i-3.5)*.25,1.55,.105,.235)
for s in [-1,1]:
 box(wood,.55*s,.28,0,.14,.15,2)
 for j in [-1,1]:
  cyl(wood,.69*s,.32,.85*j,.092,.64)
  cyl('efcc87',.69*s,.55,.85*j,.108,.085)
save('steg')
for i in range(9):
 t=i*tau/9;ball(stone,.57*cos(t),.11,.57*sin(t),.22,.15,.22)
for i in [-1,1]:cyl(wood,0,.23,0,.105,.91,n=7,r=(0,i*.7,pi/2))
for i in [-1,0,1]:cyl(red,i*.14,.42,0,.16,.43,0,7,(0,0,i*.4))
cyl(gold,0,.49,.09,.16,.52,0,7)
for s in [-1,1]:box(dark,s*.54,.47,0,.05,.91,.06)
for i in range(7):box(metal,0,.87,(i-3)*.09,1.14,.033,.036)
save('grillplatz_funkenstadt')
for j in range(3):
 for i in range(4-j):
  x=(i-(3-j)/2)*.34;y=.17+j*.29
  cyl(wood,x,y,0,.17,1.18,n=8,r=X)
  for s in [-1,1]:cyl(oak,x,y,.59*s,.136,.02,n=8,r=X)
save('holzstapel_glutheim')
for i in range(5):box(wood,(i-2)*.44,.05,0,.19,.1,1.27)
for s in [-1,1]:
 box(metal,0,.15,s*.41,2.2,.11,.092)
 for j in [-1,1]:
  cyl(dark,j*.42,.38,s*.41,.19,.13,r=X)
  cyl(gold,j*.42,.38,s*.49,.067,.04,r=X)
box(metal,0,.81,0,1.36,.61,.86)
for y in [.56,1.12]:box('99aab3',0,y,0,1.46,.092,.95)
for i in range(5):ball('524764',.43*cos(i*2),1.11,.21*sin(i*2),.27)
save('lore_erzberg')
for s in [-1,1]:box(metal,s*.51,.66,0,.093,1.32,.1)
box(dark,0,1.47,0,1.69,.99,.17)
for s in [-1,1]:
 box('ff63bd',0,1.47+s*.43,.092,1.56,.04,.03)
 box('ff63bd',s*.76,1.47,.092,.04,.86,.03)
for i in range(3):
 for s in [-1,1]:box(aqua,i*.39-.39,1.47+.13*s,.1,.38,.085,.045,-s*.76)
save('leuchtreklame_neonstadt')
ball('686183',0,.14,0,.79,.34,.64)
for i in [-1,0,1]:
 h=1.53-.65*abs(i)
 shape([(.225*cos(j*pi/3),y,.225*sin(j*pi/3)) for y in [0,h*.79] for j in range(6)]+[(0,h,0)],['59e6eb','a680ff','eb97ff'][i+1],(i*.31,.22,0),(0,0,-i*.38))
save('kristallfelsen_kristalltal')
cyl(wood,0,1.58,0,.14,3.16,.086)
for y in [2.28,2.89]:
 box(metal,0,y,0,1.65,.115,.15)
 for x in [-.69,-.39,.39,.69]:
  cyl(ice,x,y+.16,0,.07,.22)
  cyl(aqua,x,y+.2,0,.097,.06)
box(gold,0,1.31,.14,.29,.29,.04,pi/4)
save('strommast_voltaburg')
for i in range(5):ball('7798bd',.46*cos(i*1.25),.46,.45*sin(i*1.25),.42,.51,.41)
for i in range(6):ball(ice,.59*cos(i*1.05),.94,.57*sin(i*1.05),.49,.38,.5)
ball('d6f4ff',0,1.12,0,.64,.53,.58)
save('wolkenfelsen_wolkenfels')
cyl(aqua,0,.09,0,.87,.17,n=16)
for i in range(11):
 t=i*tau/11;h=.19+.57*max(0,-sin(t))
 ball(stone,.79*cos(t),h*.79,.79*sin(t),.34,h,.33)
cyl(aqua,0,.52,-.41,.2,.91,.105)
for i in range(4):ball('acfff5',.17*cos(i*2),.98+i*.15,-.39,.093-.014*i)
save('quelle_sauerbrunn')
barrel(metal,gold);box(dark,0,.46,.36,.22,.22,.034,pi/4)
save('oelfass_kettenstadt')
cyl(metal,0,.55,0,.29,2.4,r=Z)
for s in [-1,1]:
 cyl(oak,s*1.13,.55,0,.35,.14,r=Z)
 box(stone,s*.78,.18,0,.27,.36,.84)
cyl(red,0,1.04,0,.047,.45)
for i in range(8):box(red,.24*cos(i*pi/4),1.21,.24*sin(i*pi/4),.082,.07,.082)
for i in range(4):cyl(red,0,1.21,0,.032,.52,n=6,r=(0,i*pi/4,pi/2))
save('pipeline_kettenstadt')
