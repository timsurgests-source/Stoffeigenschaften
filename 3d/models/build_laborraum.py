"""Generate a 12 x 10 m Y-up classroom. Camera at (0,1.75,4.2), facing -Z.
Board centre (0,2.05,-4.92). Tint the Accent node for each world.
No external dependencies. Run with Python 3.
"""
import json,struct
from math import sin,cos,tau,hypot
from pathlib import Path
d=dict(asset=dict(version='2.0',generator='Stoffmon lab'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='Laborraum',translation=[0,0,0],children=[])],meshes=[],accessors=[],bufferViews=[],materials=[dict(name='Enamel',pbrMetallicRoughness=dict(metallicFactor=.06,roughnessFactor=.65))])
buf=bytearray()
groups={}
def group(name):
    global P,N,C,I
    P,N,C,I=groups.setdefault(name,([],[],[],[]))
def face(c,*points):
    a,b,e=points[:3]
    x,y,z=[j-i for i,j in zip(a,b)]
    u,v,w=[j-i for i,j in zip(a,e)]
    q=(y*w-z*v,z*u-x*w,x*v-y*u)
    n=tuple(i/hypot(*q) for i in q)
    k=len(P)
    color=tuple(round(65535*(h/255/12.92 if h<11 else ((h/255+.055)/1.055)**2.4)) for h in bytes.fromhex(c))+(65535,)
    for pt in points:P.append(pt);N.append(n);C.append(color)
    for i in range(2,len(points)):I.extend([(k,),(k+i-1,),(k+i,)])
def box(c,x,y,z,w,h,t):
    pts=[(x+i*w/2,y+j*h/2,z+k*t/2) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
    for f in [(0,2,3,1),(4,5,7,6),(0,4,6,2),(1,3,7,5),(2,6,7,3),(0,1,5,4)]:face(c,*(pts[i] for i in f))
def cyl(c,x,y,z,r,h,top=None,n=12):
    def ring(a,b):return [(x+a*sin(tau*i/n),b,z+a*cos(tau*i/n)) for i in range(n)]
    base=ring(r,y-h/2);cap=ring(top if top else r,y+h/2)
    face(c,*cap);face(c,*reversed(base))
    for j in range(n):face(c,base[j-1],base[j],cap[j],cap[j-1])
white='f4f4e9';dark='21364b';steel='96b4bf';wood='bf8051';teal='137e84';glass='b3eaf1';yellow='ffbf36';red='dc4035';green='158161'
colors=['12b8cf','e97241','9a69cd','f9b631','45ba87']
group('Room')
box('e8f0ec',0,1.7,-5,12,3.4,.06)
box(white,0,3.4,0,12,.06,10)
for x in [-6,6]:
    box('cbdedd',x,1.7,0,.06,3.4,10)
    box(dark,x*.99,.1,0,.07,.2,10)
for i in range(12):
    for j in range(10):box(['c4d2d1','dce5df'][(i+j)%2],i-5.5,-.033,j-4.5,.997,.06,.997)
for x in [-3.6,0,3.6]:
    for z in [-2,1.7]:
        box(steel,x,3.32,z,2.1,.12,.48);box('fff9cc',x,3.25,z,2,.028,.4)
for x in [-4.7,-2.62,2.55,4.65]:
    box(white,x,2.1,-4.95,1.64,1.98,.08)
    for i in [-1,1]:
        for j in [-1,1]:box('99dce9',x+.388*i,2.1+.46*j,-4.89,.718,.858,.05)
group('Board')
box(wood,0,2.05,-4.925,3.57,1.46,.08)
box('24453a',0,2.05,-4.876,3.4,1.3,.018)
box(wood,0,1.31,-4.8,3.66,.08,.28)
box(white,.51,1.368,-4.73,.19,.035,.038)
group('Accent')
for x in [-5.91,5.91]:box(teal,x,1.06,0,.05,.18,9.96)
box(teal,0,1.06,-4.92,12,.18,.06)
for x in [-1.4,0,1.4]:box(teal,x,.798,-.604,1.36,.092,1.39)
group('Workbench')
box(dark,0,.065,-.6,4.22,.13,1.28)
box('307b82',0,.46,-.6,4.22,.74,1.32)
box('243449',0,.88,-.6,4.44,.095,1.53)
box('526575',0,.937,-.6,4.46,.034,1.55)
for i in range(6):
    x=(i-2.5)*.695
    for j in range(2):
        box('e2e8dd',x,.26+.322*j,.069,.657,.299,.043)
        box(steel,x,.32+.322*j,.119,.29,.042,.063)
group('Burner')
cyl(dark,-1.62,1,-.38,.165,.09,.13)
cyl(steel,-1.62,1.216,-.38,.046,.36)
cyl('d29848',-1.62,1.1,-.38,.063,.071)
cyl(dark,-1.62,1.403,-.38,.049,.015)
for j in range(2):box(dark,-1.62,1.106,-.315,.026,.038,.012)
group('Glassware')
for i,(x,r,z,col) in enumerate([(-1.04,.132,-.46,colors[0]),(-.39,.162,-.65,colors[2]),(.13,.116,-.42,colors[4])]):
    cyl(glass,x,.967,z,r,.026)
    cyl(col,x,1.064,z,r,.17,r if i==0 else .109)
    if i==0:
        cyl(glass,x,1.24,z,r,.18)
        for t in range(5):box(white,x,1.06+t*.052,z+.134,.063 if t%2 else .036,.011,.01)
    else:cyl(glass,x,1.212,z,.11,.13,.054);cyl(glass,x,1.38,z,.054,.21);cyl(white,x,1.48,z,.066,.025)
group('Rack')
for h in [.98,1.21]:box(wood,.821,h,-.285,.91,.049,.222)
for x in [.402,1.24]:box('95613c',x,1.112,-.285,.047,.299,.21)
for j,c in enumerate(colors):
    x=.529+.145*j
    cyl(c,x,1.094,-.285,.044,.18)
    cyl(glass,x,1.271,-.285,.044,.175)
    cyl(white,x,1.362,-.285,.054,.026)
group('Balance')
box(white,1.68,1.027,-.6,.59,.144,.49)
cyl(steel,1.68,1.127,-.63,.213,.049)
box(dark,1.61,1.04,-.35,.305,.078,.018)
for x in [1.54,1.61,1.68]:box('46e0c8',x,1.04,-.339,.031,.048,.009)
for x,c in [(1.83,red),(1.91,green)]:box(c,x,1.04,-.35,.05,.05,.024)
group('Cabinet')
for x in [-5.34,-2.58]:box(dark,x,1.49,-4.05,.087,2.96,.79)
for j in range(5):
    y=.12+j*.657;box(wood,-3.96,y,-4.05,2.83,.08,.865)
    if j<4:
        for i in range(6):
            x=-5.04+.433*i;z=-3.94
            c=colors[(i+2*j)%5]
            cyl('865035',x,y+.211,z,.136,.343)
            cyl(white,x,y+.226,z,.14,.181)
            cyl(c,x,y+.405,z,.092,.084)
            box(c,x,y+.244,z+.143,.12,.039,.01)
group('Hood')
box(steel,3.92,1.42,-3.93,2.57,2.84,1.48)
box('e5f4ed',3.92,1.748,-3.176,2.31,1.404,.06)
box(dark,3.92,1.039,-3.05,2.59,.099,.6)
for x in [3.35,4.49]:box(white,x,.554,-3.16,1.1,.784,.074);box(dark,x,.811,-3.11,.29,.05,.06)
box(teal,3.92,2.655,-3.155,2.5,.286,.116)
for i,c in enumerate([green,yellow,red]):box(c,3.01+.151*i,2.658,-3.09,.088,.088,.025)
cyl(steel,3.92,3.108,-3.98,.443,.565)
for x in [2.782,5.062]:box(dark,x,1.82,-2.87,.08,1.48,.08)
box(glass,3.92,2.212,-2.87,2.25,.601,.039)
box(steel,3.92,1.904,-2.86,2.36,.066,.092)
group('Safety')
box(green,4.8,2.014,-1.868,1.166,.89,.316)
for w,h in [(.524,.149),(.149,.524)]:box(white,4.8,2.014,-1.701,w,h,.028)
cyl(red,5.35,.601,-1.27,.206,1.116)
cyl(white,5.35,.705,-1.27,.21,.328)
cyl(dark,5.35,1.22,-1.27,.073,.162)
box(red,5.398,1.31,-1.27,.411,.059,.093)
box(dark,5.635,.875,-1.27,.057,.813,.07)
cyl(green,4.16,.5,-1.24,.104,1)
cyl(green,4.16,1,-1.24,.129,.232,.406)
cyl(white,4.16,1.124,-1.24,.38,.034)
for x in [4.01,4.31]:cyl(steel,x,1.218,-1.24,.041,.201);cyl(green,x,1.319,-1.24,.065,.044)
def acc(rows,fmt,typ,component,limits=False):
    buf.extend(bytes(-len(buf)%4));start=len(buf)
    for row in rows:buf.extend(struct.pack('<'+fmt,*row))
    i=len(d['accessors'])
    d['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(buf)-start))
    a=dict(bufferView=i,componentType=component,type=typ,count=len(rows))
    if limits:a.update(min=list(map(min,zip(*rows))),max=list(map(max,zip(*rows))))
    if fmt=='4H':a['normalized']=True
    d['accessors'].append(a);return i
for name,(P,N,C,I) in groups.items():
    att=dict(POSITION=acc(P,'3f','VEC3',5126,True),NORMAL=acc(N,'3f','VEC3',5126),COLOR_0=acc(C,'4H','VEC4',5123),_FINISH=acc([(0,0,0,0)]*len(P),'4B','VEC4',5121))
    d['nodes'][0]['children'].append(len(d['nodes']))
    d['nodes'].append(dict(name=name,mesh=len(d['meshes']),translation=[0,0,0]))
    d['meshes'].append(dict(name=name,primitives=[dict(attributes=att,indices=acc(I,'H','SCALAR',5123),material=0)]))
d['buffers']=[dict(byteLength=len(buf))]
buf.extend(bytes(-len(buf)%4))
b=json.dumps(d,separators=(',',':')).encode();b+=b' '*(-len(b)%4)
Path(__file__).with_name('laborraum.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(b)+len(buf)+28,len(b),b'JSON')+b+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
