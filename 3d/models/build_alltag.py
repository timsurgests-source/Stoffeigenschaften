"""Generate Y-up household and map GLBs. Requires numpy and scipy."""
import struct,json,random
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from math import *
from pathlib import Path
out=Path(__file__).parent/'alltag'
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
 assert len(glb)<200000,(name,len(glb))
 (out/(name+'.glb')).write_bytes(glb)
 V.clear();N.clear();C.clear()
X=(pi/2,0,0);Z=(0,0,pi/2)
B=box;D=cyl;F=ball;S=save
w=ice;k=dark;m=metal;a=aqua;g=gold;r=red;b='3173c3';p='9949b6';l=green;u='ddd5bf';v='b5c9d2';o=oak;t=wood
ss=(-1,1)
def line(c,x,y,X,Y,z,d=.03):
 B(c,(x+X)/2,(y+Y)/2,z,hypot(X-x,Y-y)+d*.3,d,d,atan2(Y-y,X-x))
def ring(c,x,y,z,R,d):
 for i in range(12):
  h=i*pi/6
  B(c,x+R*sin(h),y+R*cos(h),z,R*.55,d,d,-h)
def bottle(c,x,y,z,h,cap,lab=w):
 q=h*.18
 D(c,x,y+h*.34,z,q,h*.68)
 D(c,x,y+h*.75,z,q,h*.14,q*.48)
 D(c,x,y+h*.88,z,q*.48,h*.12)
 D(cap,x,y+h*.96,z,q*.57,h*.1)
 D(lab,x,y+h*.39,z,q*1.015,h*.31)
 B(cap,x,y+h*.41,z+q,q,.042*h,.006)
def panel(c,x,y,z,W,H):
 B(c,x,y,z,W,H,.04);B(k,x,y,z+.023,W*.82,H*.76,.012)
 B(a,x,y,z+.031,W*.57,H*.13,.008)
for name,c,h,cap,lab in [('essig','ad7135',.29,l,u),('etikett',a,.31,b,w),('duschgel',p,.2,'f877ae',w),('entkalker',w,.26,b,a),('spuelmittel',l,.245,g,w),('desinfektion',w,.19,a,b),('wcreiniger',b,.28,r,w),('abfluss',m,.32,r,w)]:
 bottle(c,0,0,0,h,cap,lab)
 if name=='wcreiniger':
  line(b,0,.26,.048,.3,0,.046);B(r,.05,.31,0,.047,.03,.046,-.55)
 if name=='desinfektion':B(b,.018,.201,0,.06,.012,.014)
 if name=='abfluss':
  B(r,0,.128,.064,.067,.067,.005,pi/4);B('ffffff',0,.128,.067,.058,.058,.003,pi/4)
  for x in [-.016,.014]:
   B('111111',x,.144,.07,.022,.006,.003,.43)
   F('111111',x-.009,.132,.07,.003)
  B('111111',-.019,.117,.07,.023,.006,.003)
  line('111111',.003,.115,.019,.111,.07,.006);line('111111',.005,.117,.016,.121,.07,.004)
 S(name)
for name,c,cap,h,q in [('natron',w,l,.13,.048),('gasgrill',b,g,.16,.065),('sauerstoff',b,w,.81,.115),('loescher',r,k,.61,.09)]:
 D(c,0,h*.45,0,q,h*.9);D(cap,0,h*.93,0,q,.1*h,q if name=='natron' else q*.42)
 D(w,0,h*.47,0,q*1.015,h*.32);B(cap,0,h*.49,q,q,h*.09,.009)
 if name!='natron':D(m,0,h,0,.024,.05)
 if h>.5:
  B(k,.045,h+.045,0,.19,.04,.05,-.13);line(k,.09,h,.17,h*.48,0,.028);D(k,.17,h*.42,0,.06,.18,.025)
 S(name)
def pot(c,h,fill):
 D(c,0,h/2,0,.134,h,.16);D(fill,0,h,0,.146,.006)
 for i in ss:B(k,.174*i,h*.76,0,.085,.025,.048)
for name,c,h,fill in [('rotkohl',r,.17,p),('schoko',v,.13,'633328'),('kupfer','dc733c',.16,t),('fettbrand',k,.06,g),('schmelz',m,.06,w),('silber_voltaburg',b,.09,v)]:
 pot(c,h,fill)
 if name in ['schmelz','fettbrand']:B(k,.28,.05,0,.29,.03,.05)
 if name=='rotkohl':
  for j in range(10):B('d471bc',.09*cos(j),.177,.09*sin(j),.061,.012,.018,j)
 if name=='schoko':
  D(u,0,.15,0,.115,.05);D('632819',0,.178,0,.105,.01)
  for j in range(3):B(t,.045*(j-1),.19,0,.04,.024,.05)
 if name=='silber_voltaburg':ring('666775',0,.113,.03,.034,.009)
 S(name)
D(a,0,.071,0,.044,.14,.053);D(w,0,.146,0,.053,.008)
for i in range(8):F(w,.033*cos(i),.155+i*.006,.027*sin(i),.006)
D(w,.092,.008,0,.029,.016);S('brause')
F(r,0,.05,0,.055,.053,.05);F('fff0be',0,.052,.025,.048,.05,.015);B(t,0,.109,0,.007,.032,.008,-.25)
for i in ss:F(t,i*.011,.054,.041,.004,.008,.003)
S('apfel')
B(t,0,.012,0,.111,.024,.11);B('edb86a',0,.025,0,.099,.006,.098)
for i in ss:D(o,i*.025,.012,-.048,.038,.024)
S('toast')
for name,c,h,W in [('backpulver',g,.12,.08),('kuehlpack',a,.145,.2),('decke',r,.39,.29),('duenger',l,.67,.48),('gelbersack','ffd536',.87,.56)]:
 z=W*.32 if h>.45 else .024
 B(c,0,h/2,0,W,h,z*2)
 for i in ss:B(c,0,h*(.5+.47*i),0,W*1.07,h*.08,z*1.2)
 B(w,0,h*.53,z,W*.63,.42*h,.009)
 B(c,0,h*.53,z+.006,W*.45,.09*h,.007)
 if name in ['decke','kuehlpack']:B(c,0,h*.53,z+.007,W*.114,.32*h,.007)
 if name=='gelbersack':D(k,0,h,0,.085,.08);D(g,0,h+.09,0,.06,.12,.16)
 S(name)
B(u,0,.01,0,.068,.021,.044);B(r,0,.022,0,.055,.004,.037)
for j in range(3):
 B(o,.049,.004,.014*j,.066,.005,.005);F(r,.082,.004,.014*j,.005)
S('streichholz')
ring(g,0,.014,0,.012,.004);F(a,0,.028,0,.005);S('gold')
B(v,0,.006,0,.156,.009,.014);F(stone,.091,.007,0,.037,.009,.023);S('silber')
D(b,0,.014,0,.02,.028);D(w,0,.097,0,.023,.14,.033);B(a,0,.096,.028,.029,.081,.013);B(b,0,.169,0,.075,.007,.009);S('zahnpasta')
panel(k,0,.08,0,.079,.16);S('handy')
D(m,0,.022,0,.017,.044);F('fff2ae',0,.067,0,.039,.043,.039);S('gluehbirne')
D(g,0,.006,0,.006,.16,n=6,r=Z);D(o,.09,.006,0,.001,.02,.006,r=Z);F(k,.1,.006,0,.002);S('bleistift')
D(m,0,.08,0,.029,.16);D(k,0,.175,0,.029,.05,.05);D(g,0,.201,0,.045,.009);B(r,0,.11,.029,.018,.021,.008);S('lampe')
D(w,0,.024,0,.094,.048);D(u,0,.051,0,.061,.01);F(r,.043,.06,0,.008)
for i in range(8):B(m,.077*cos(i*pi/4),.049,.077*sin(i*pi/4),.015,.005,.008)
S('rauchmelder')
for i in range(3):
 h=.18+i*.06;x=.093*(i-1);D(u,x,h/2,0,.038,h);F(g,x,h+.031,0,.019,.044,.021)
B(t,0,0,0,.38,.032,.16);S('kerze')
for i in range(5):B([w,a,v][i%3],.056*cos(i),.029,.056*sin(i),.053,.06,.054,i*.42)
S('kristall')
# Furniture and kitchen modules
def legs(W,H,Z,c):
 for i in ss:
  for j in ss:B(c,i*W,H/2,j*Z,.084,H,.084)
def tap(x,y,z):
 D(v,x,y+.14,z,.028,.28);B(v,x,y+.28,z+.11,.055,.05,.22);D(v,x,y+.25,z+.2,.028,.09)
def hob(x,y):
 B(k,x,y,0,.62,.034,.55)
 for i in ss:
  for j in ss:
   D(m,x+i*.148,y+.02,j*.127,.109,.015);D(k,x+i*.148,y+.032,j*.127,.085,.014)
def cabinet(x,y,c):
 B(c,x,y/2,0,.68,y,.63);B(w,x,y-.02,0,.69,.05,.68)
 B(m,x,y*.51,.32,.6,y*.83,.028);B(c,x,y*.51,.34,.57,y*.8,.02);B(v,x,y-.15,.37,.31,.033,.036)
def oven(x):
 cabinet(x,.9,v);hob(x,.92);B(k,x,.422,.36,.53,.42,.023);B(m,x,.438,.38,.43,.29,.02)
 for i in range(4):D(k,x-.21+.14*i,.807,.35,.035,.038,r=X)
def sink(x):
 cabinet(x,.9,'42968f');B(v,x,.918,0,.54,.033,.46);B(m,x,.937,0,.45,.014,.37);D(k,x,.948,0,.035,.008);tap(x,.92,-.25)
hob(0,.02);D(b,0,.061,0,.081,.05,.04);S('gasherd')
oven(0);S('herd')
sink(0);S('spuele')
oven(-.69);cabinet(0,.9,'42968f');sink(.69);S('kuechenzeile')
B(m,0,.94,0,.74,1.88,.69)
for y,h in [(.33,.63),(1.27,1.2)]:
 B('b4e2dc',0,y,.31,.72,h,.16);B(v,-.26,y,.414,.038,.39,.07)
for i in range(3):B([r,g,b][i],.15*cos(i),1.6-.13*i,.403,.12,.1,.02,.2*i)
S('kuehlschrank')
for name,col,h in [('tisch',o,.74),('werkbank',m,.92),('theke','268984',.92),('vitrine','534472',.95)]:
 legs(.76,h,.28,col);B(o if name!='vitrine' else a,0,h-.038,0,1.76,.078,.79)
 if name!='tisch':B(col,0,.35,0,1.56,.63,.54)
 if name=='werkbank':
  B(t,0,1.3,-.36,1.67,.82,.055)
  for j in range(5):
   x=.29*(j-2);B([r,b,g,l,m][j],x,1.28,-.29,.058,.42,.07);B(v,x,1.48,-.29,.19,.09,.07)
 if name=='vitrine':
  for j in [-1,0,1]:B(w,j*.49,.67,0,.34,.047,.39);F([a,g,p][j],j*.49,.77,0,.083)
 if name=='theke':
  for j in range(8):B('74bda8',.19*(j-3.5),.36,.28,.14,.53,.025)
 S(name)
for i in ss:B(t,i*.78,.92,0,.075,1.84,.48)
for j in range(5):B(o,0,.09+.425*j,0,1.56,.058,.47)
S('regal')
legs(.21,.45,.21,t);B(o,0,.45,0,.51,.08,.51);B(t,0,.72,-.22,.5,.55,.073);S('stuhl')
B('316384',0,.32,0,1.87,.46,.78);B(b,0,.69,-.32,1.89,.67,.23)
for i in ss:B(a,i*.39,.53,.06,.75,.19,.59);B(b,i*.86,.55,0,.19,.43,.79)
S('sofa')
B(w,0,.058,0,.97,.116,.97);B('cde5ec',0,1,-.46,.96,2,.07)
for i in ss:B(m,i*.45,1,.43,.036,2,.036)
B(v,0,1.98,.43,.93,.039,.037);B(v,0,1.25,-.36,.045,1.46,.05);B(v,0,1.95,-.21,.04,.04,.32);D(m,0,1.91,-.06,.124,.046)
S('dusche')
D(w,0,.2,0,.177,.4,.233);D(v,0,.43,0,.234,.045);D(m,0,.456,0,.17,.009);B(w,0,.44,-.24,.42,.86,.18);D(v,0,.877,-.24,.035,.018);S('toilette')
D(w,0,.35,0,.128,.7);D(w,0,.76,0,.15,.18,.324);D(v,0,.856,0,.257,.012);tap(0,.86,-.25);S('waschbecken')
B('437f83',0,.94,0,.9,1.88,.49)
for i in ss:B('91cfbf',.222*i,.95,.25,.426,1.81,.06);B(m,.073*i,1.28,.302,.038,.38,.047)
B(g,0,1.29,.35,.259,.095,.049);D(k,0,1.29,.38,.031,.023,r=X);S('putzschrank')
# Instruments, experiments
def cell(x=0):
 D(a,x,.068,0,.084,.132,.096)
 for i in ss:B([v,'c27049'][i==1],x+i*.047,.123,0,.027,.194,.027)
for name in ['leitet','galvanik','zitrone']:
 if name=='zitrone':
  F('ffe239',0,.057,0,.106,.064,.061)
  for i in ss:B([v,o][i==1],i*.047,.113,0,.02,.115,.019)
 else:cell()
 for i in ss:line(r if i==1 else k,.048*i,.158 if name=='zitrone' else .217,.016*i,.27,0,.01)
 if name=='galvanik':ring(g,-.044,.088,.082,.026,.008);B(m,0,.293,0,.15,.07,.07)
 else:F(g,0,.291,0,.033)
 S(name)
for i in ss:F(w,.045*i,.127,0,.069,.074,.09);F(u,.047*i,.071,0,.035,.078,.04)
B(m,0,.192,0,.084,.018,.104);B(v,.121,.043,0,.088,.061,.17,.39);S('zahn')
B(m,0,.025,0,.31,.05,.22);D(g,0,.24,0,.019,.46);B(m,0,.44,0,.66,.03,.034)
for i in ss:
 x=i*.28
 for j in ss:line(v,x,.44,x+.104*j,.16,0,.009)
 D(m,x,.15,0,.088,.034,.121)
 for j in range(6):F(stone,x+.06*cos(j),.193+.013*sin(j),.042*sin(j),.041)
S('stahlwolle')
B(b,0,.056,0,.49,.11,.29);B(m,0,.195,-.128,.49,.32,.043)
for j,c in enumerate([r,'fa8734',g,l,a,b,p]):
 x=(j-3)*.06;B(c,x,.251,-.097,.057,.125,.02);D(c,x,.123,.02,.024,.094);D(w,x,.184,.02,.025,.031)
S('becken')
D(v,0,.99,0,.023,1.96);D(m,0,.04,0,.28,.052);B(v,0,1.96,0,.45,.03,.03)
B(w,.16,1.72,0,.192,.424,.075);B(a,.16,1.638,.012,.188,.23,.069);line(a,.16,1.52,.27,.68,0,.014);S('infusion')
for name,c in [('alu',v),('sammelbox',l),('pfand',b),('tanke',r)]:
 h=1.89 if name in ['pfand','tanke'] else 1.05
 B(c,0,h/2,0,.84,h,.66);B(w,0,h*.93,0,.89,.12,.69)
 if h>1.5:panel(m,0,1.41,.349,.64,.38)
 if name=='tanke':
  B(g,0,.64,.337,.84,.19,.025)
  for i in ss:
   line(k,i*.4,1.44,i*.61,.37,0,.053);line(k,i*.61,.37,i*.7,1.12,0,.055);B(m,i*.664,1.15,0,.086,.32,.092,i*.39)
  B(r,0,2.14,0,2.35,.17,1.38);B(v,0,1.98,0,.26,.23,.23)
 elif name=='sammelbox':
  B(k,0,h,0,.41,.026,.15)
  for i in ss:B(w,.104*i,.49,.34,.126,.32,.033);B(k,.104*i,.67,.34,.058,.051,.035)
 else:D(k,0,.79,.34,.162,.061,r=X)
 S(name)
D(m,0,.48,0,.34,.96);D(k,0,1.36,0,.104,.99);panel(k,0,.51,.329,.45,.55)
for i in [-1,0,1]:D(g,.1*i,.44,.38,.072,.264-.067*abs(i),0)
S('kamin')
D(m,0,1.22,0,.068,2.44);B(k,.29,2.44,0,.68,.094,.1);D(g,.55,2.23,0,.17,.41,.22);D(k,.55,2.46,0,.27,.13,.09);S('laterne')
B(k,0,.83,0,.075,1.66,.08);B(r,0,1.39,0,.6,.6,.05,pi/4);B(g,0,1.39,.033,.514,.514,.028,pi/4);B(k,0,1.46,.06,.063,.272,.023);F(k,0,1.23,.065,.041);S('muehle')
for i in ss:B(m,i*.92,.66,0,.093,1.32,.08)
B(k,0,1.4,0,2.33,.91,.14)
for j,char in enumerate('NEON'):
 x=(j-1.5)*.54;c=[a,'ff6cba',g,a][j]
 for i in ss:
  if char!='E' or i<0:B(c,x+i*.178,1.4,.09,.053,.54,.052)
  if char!='N':B(c,x,1.4+i*.27,.09,.4,.054,.052)
 if char=='N':line(c,x-.178,1.67,x+.178,1.13,.09,.051)
 if char=='E':B(c,x,1.4,.09,.32,.054,.052)
S('neon')
for i in ss:B(m,i*.77,.68,0,.06,1.36,.07)
B(k,0,1.48,0,2.16,1,.063)
for j in range(7):
 for i in range(18):
  if j==0 and 0<i<17 or 0<j<3 and 1<i<12:continue
  B([r,g,l,a,p][min(i//4,4)],(i-8.5)*.113,1.82-.114*j,.044,.099,.098,.016)
S('atom')
# Vehicles and street scenes
def bike(c):
 for i in ss:ring(k,.61*i,.34,0,.32,.052);line(m,.61*i,.34,.39*i,.94,0,.042)
 for x,y,q,h in [(-.61,.34,0,.32),(0,.32,.4,.82),(-.39,.82,.39,.82),(-.39,.82,0,.32),(-.61,.34,-.39,.82)]:line(c,x,y,q,h,0,.057)
 B(k,-.39,.94,0,.27,.078,.15);B(m,.4,.97,0,.17,.052,.44);D(v,0,.33,0,.104,.09,r=X)
bike('b3592f');S('rost')
bike(l);B(w,-1.34,.73,0,.49,1.46,.46);panel(b,-1.34,1.16,.244,.37,.31);line(k,-1.34,.85,-.37,.39,.24,.046);B(m,-.16,.54,.04,.32,.107,.116,-.18);S('ladesaeule')
for name,c,L in [('katalysator',r,2.85),('streu',g,3.2),('wasserstoff',a,4.7)]:
 B(c,0,.66,0,L,.63,1.32)
 for i in ss:
  for j in ss:
   D(k,i*L*.32,.336,j*.66,.332,.19,r=X);D(v,i*L*.32,.336,j*.76,.162,.026,r=X)
  B(w,L/2,.72,i*.42,.068,.19,.28)
 if name=='streu':
  B(o,.94,1.35,0,1.18,.92,1.28);B(m,1,1.46,0,1.13,.45,1.31);B(m,-.68,1.14,0,1.68,.46,1.29)
  F(w,-.73,1.37,0,.85,.39,.58);B(g,1.84,.27,0,.13,.52,1.68,-.32)
 elif name=='wasserstoff':
  B(w,0,1.44,0,L,1.08,1.31);B(b,0,1.56,0,L+.03,.61,1.34)
  for j in range(7):B(m,(j-3)*.708,1.56,0,.063,.67,1.37)
  for i in ss:D(a,0,2.1,i*.29,.16,2.4,r=Z)
 else:
  B(m,-.16,1.23,0,1.79,.65,1.21);B(r,-.16,1.56,0,1.87,.11,1.28);B(r,-.13,1.23,0,.088,.67,1.25)
  D(v,-.37,.28,.52,.123,.53,r=Z);D(m,-1,.28,.52,.056,.94,r=Z)
 S(name)
shape([(i*1.23,.54,j*.57) for i in ss for j in ss]+[(i*.91,0,j*.26) for i in ss for j in ss]+[(1.64,.52,0)],b,(0,0,0))
B(u,0,.548,0,2.39,.04,1.06)
for i in ss:B(t,i*.54,.64,0,.26,.084,1.09);B(w,0,.48,i*.56,2.46,.093,.063)
B(m,-1.24,.44,0,.26,.54,.42);B(v,-1.35,.24,.21,.23,.15,.13);S('boot')
for i in ss:
 B(t,i*.69,.82,0,.18,1.64,.18)
 for j in range(5):B(v,0,.19+j*.3,0,1.64,.042,.04)
S('zaun')
for i in ss:
 B('b86842',0,.66,i*.59,2.94,.085,.104)
 for j in [-1,0,1]:B(t,j*1.36,.37,i*.59,.1,.76,.1)
 for j in ss:line(t,0,.11,j*1.34,.67,i*.59,.077)
B(stone,0,.104,0,2.94,.2,1.19);S('bruecke')
B(u,0,.58,0,1.68,1.16,1.14)
for i in ss:B('46a489',.49*i,1.47,0,1.2,.105,1.5,-i*.58)
B('205959',0,1.79,0,.11,.12,1.56);B(b,0,.65,.58,.54,.56,.05);S('kupferdach')
for j in range(5):B(t,(j-2)*.43,.07,0,.19,.14,1.43)
for i in ss:B(m,0,.19,i*.5,2.25,.13,.083);B(k,i*.287,.68,.5,.067,.91,.068)
D(t,0,.99,.5,.17,.57,.34);D('ff7825',0,1.28,.5,.31,.019);D(g,0,.498,.5,.032,.49);S('thermit')
for i in ss:
 B(m,i*.82,1,0,.13,2,.29);B(g,i*.82,2.06,0,.33,.2,.39)
B(g,0,2.19,0,2.42,.22,.33);D(k,0,1.63,0,.042,.99);D(r,0,1.06,0,.43,.21,.26)
for j in range(5):B(stone,.42*cos(j),.25,.39*sin(j),.51,.21,.24,j)
S('magnet')
for name in ['hochofen','destillation','biogas']:
 if name=='biogas':
  D(l,0,.63,0,1.19,1.26,n=16);F('86be49',0,1.24,0,1.35,.76,1.35);D(w,0,1.21,0,1.23,.105,n=16);D(m,1.36,1.19,0,.155,2.38)
 else:
  D(stone,0,1.84,0,.65,3.68,.45)
  for i in range(6):D(r if name=='hochofen' else g,0,.37+.56*i,0,.676-.03*i,.116)
  for i in ss:D(m,i*.83,1.48,0,.116,2.96);B(m,i*.48,2.87,0,.78,.22,.22)
  if name=='hochofen':B(k,0,.47,.65,.64,.59,.19);B(g,0,.37,.75,.49,.28,.03)
  else:
   for j in range(4):B(v,.87,.7+j*.51,0,1.37,.107,.15);D(b,1.52,.38+j*.51,0,.138,.72)
 S(name)
D(v,0,1.51,0,.13,3.02,.083)
for j in range(3):
 h=j*tau/3;B(w,.59*cos(h),3+.59*sin(h),.14,1.21,.117,.077,h)
F(b,0,3,.17,.145);B(m,.75,.52,0,.92,1.04,.64);panel(v,.75,.74,.34,.7,.42)
for i in ss:D(a,.75+i*.17,.26,.39,.093,.44)
S('elektrolyse')
legs(1.23,2.24,.43,t);B('65432e',0,1.14,0,2.39,1.89,.59)
for j in range(13):B(o if j%3 else a,(j-6)*.18,1.14,.309,.031,1.84,.04)
for y in [.29,1.13,2.02]:B(t,0,y,.392,2.48,.095,.1)
B(m,0,2.24,0,2.88,.18,1.37);B(a,0,.1,0,2.77,.19,1.18);S('gradier')
B(l,0,.54,0,1.39,1.08,.67);B(w,0,1.06,0,1.47,.085,.69)
for i in ss:B(u,.617*i,1.61,-.22,.076,1.21,.07)
B(w,0,2.16,0,1.64,.22,.91)
for W,H in [(.42,.14),(.14,.42)]:B(r,0,2.15,.49,W,H,.07)
for j in [-1,0,1]:bottle(w,j*.26,1.11,0,.245,[l,r,b][j+1])
S('apotheke')
D(stone,0,.53,0,.21,1.06);D(v,0,1,0,.21,.21,.45);D(a,0,1.11,0,.41,.023);tap(0,1.08,-.32);D(a,0,1.21,-.12,.017,.19);S('sprudel')
for i in ss:B(m,.31*i,.38,0,.058,.81,.062,-i*.24)
D(k,0,.74,0,.25,.32,.5)
for j in range(7):F(k if j%2 else red,.24*sin(j),.91,.24*cos(j),.118)
for j in range(9):B(v,0,1.01,(j-4)*.085,.94,.021,.025)
S('grill')
# Water, plants and outdoor samples
for j in range(3):
 x=(j-1)*.31;h=1.09-.26*abs(j-1);line(m,0,0,x,h,0,.009);F([g,r,p][j],x,h,0,.199,.27,.198);F(w,x-.067,h+.08,.16,.031)
S('helium')
tap(-.16,0,0);line(a,-.16,.22,-.11,.01,.199,.014);F(r,.05,.148,.2,.129,.163,.123);S('ballon')
B(w,0,.17,0,1.71,.34,1.42);B(a,0,.348,0,1.53,.036,1.21)
for i in ss:D(m,i*.214,.61,.58,.03,.54)
for j in range(3):B(v,0,.39+j*.18,.58,.45,.042,.054)
S('chlor')
for name in ['eis','oel','plastik','wasserlaeufer']:
 D('50bace',0,.036,0,.94,.072,n=16)
 if name=='eis':
  for j in range(5):D(w,.51*cos(j*1.25),.12,.51*sin(j*1.25),.35,.17,n=6)
 if name=='oel':
  for j,c in enumerate([p,'239d97',g,k]):F(c,.045*j,.077+j*.01,0,.817-.125*j,.019,.61-j*.089)
 if name=='plastik':
  for j in range(4):bottle([r,v,a,w][j],.48*cos(j*1.6),.07,.48*sin(j*1.6),.28,b)
  B(g,0,.101,0,.47,.045,.36)
 if name=='wasserlaeufer':
  F(k,0,.14,0,.23,.067,.067);F(t,.214,.14,0,.064)
  for i in ss:
   for j in [-1,0,1]:
    cyl(k,j*.24,.125,i*.241,.014,.61,n=5,r=(pi/2,0,j*.57))
 S(name)
for name in ['stollen','tropfstein','tropfen']:
 for i in ss:
  F(stone,i*1.04,.93,0,.77,1.22,.69);F(m,i*.61,1.87,0,.97,.65,.76)
 if name=='stollen':
  B(k,0,.87,-.13,1.41,1.74,.34)
  for i in ss:B(t,i*.62,.89,.41,.162,1.79,.16);B(v,i*.39,.057,.69,.07,.094,1.37)
  B(o,0,1.68,.41,1.71,.19,.24)
 elif name=='tropfstein':
  for j in range(6):D(u,(j-2.5)*.264,1.47,.31,.015,.83+.33*sin(j*2),.178)
 else:
  for j in range(6):B([a,'a6efff',b][j%3],(j-2.5)*.23,1,.49,.24,2.14+.23*sin(j),.27)
  for j in range(8):F(w,.67*cos(j),.24+.16*sin(j*4),.79,.23)
 S(name)
for name in ['kochsalz','koehler','kompost','ameisen']:
 c=dict(kochsalz=w,koehler='453c39',kompost=t,ameisen='87522c')[name]
 D(c,0,.53,0,1.05,1.06,.22,14)
 for j in range(12):
  y=.17+.24*(j%4);q=1-.78*y
  F([c,o if name!='kochsalz' else v,c][j%3],q*cos(j*2),y,q*sin(j*2),.145,.094,.119)
 if name=='koehler':
  D(k,0,1,0,.17,.75)
  for j in range(3):F(stone,.12*j,1.48+.23*j,0,.14+j*.033)
 if name=='kompost':
  for j in range(3):
   for i in ss:B(o,i*.87,.15+j*.19,0,.083,.15,1.82);B(o,0,.15+j*.19,i*.87,1.79,.15,.082)
 if name=='ameisen':
  for j in range(4):
   for i in range(3):F(k,(j-1.5)*.18,.19+.15*j+.032*i,.86-.097*j-i*.024,.029)
 S(name)
for j in range(5):
 x=.396*sin(j*1.26);z=.39*cos(j*1.26);F(l,x,.429,z,.47,.46,.49)
 for i in range(4):F([b,'769afa','8280ce',a][i],x+.118*cos(i*1.57),.824+.092*sin(j),z+.12*sin(i*1.57),.147)
F(b,0,1,0,.26);S('hortensie')
D('49382d',0,.11,0,1.05,.22);F('346c66',0,.219,0,.71,.041,.59)
for j in range(9):
 x=.843*cos(j);z=.81*sin(j);D(l,x,.43,z,.023,.55);D(t,x,.742,z,.052,.23)
S('moor')
legs(.44,.62,.214,k);F(w,0,.84,0,.85,.45,.45);F(k,-.21,.95,.26,.312,.315,.23);F(k,.28,1.06,-.13,.236)
F(w,.748,1.06,0,.362,.362,.34);F('ffaaa4',1.004,.96,0,.193,.165,.271)
for i in ss:F(k,.945,1.16,.216*i,.048);F(t,.7,1.27,.31*i,.116,.073,.177);D(u,.69,1.413,.18*i,.078,.199,0)
S('kuehe')
B(t,0,.89,0,.109,1.78,.111);B(o,.34,1.72,0,.79,.095,.1);D(k,.6,1.41,0,.015,.59);B('eaa98b',.6,1.066,0,.46,.41,.39);S('leckstein')
D(m,0,.72,0,.035,1.44);D(m,0,.03,0,.34,.06);F(a,0,1.39,0,.229,.234,.19);B(g,0,.911,0,.52,.76,.26);B(k,0,.911,.139,.026,.76,.017)
for i in ss:B(g,i*.366,.951,0,.196,.714,.22,i*.38);B(m,i*.13,.773,.15,.129,.048,.03,i*.27)
S('regenjacke')
B(w,0,.46,0,.91,.92,.72);B('bce5ef',0,.811,.25,.836,.32,.5)
D('50b994',0,1.089,.31,.069,.235);F(w,0,1.213,.31,.079)
for j in range(4):B('509b89',.14*cos(j*1.57),.995,.3+.08*sin(j*1.57),.049,.021,.085,j)
S('flasche')
D(v,0,1,0,.054,2);panel(b,0,1.21,.057,.52,.37)
for j in [-1,0,1]:F(w,j*.32,2.16,0,.41,.43-.16*abs(j),.31)
S('wolke')
