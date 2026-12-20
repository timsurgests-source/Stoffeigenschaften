"""Generate the nine plaza sculptures. Python 3 + NumPy, metres, Y up."""
from pathlib import Path
import numpy as np
import struct,json
from math import *
V=np.array
Y=V([0,1.,0])
X=V([1.,0,0])
Z=V([0,0,1.])
gold='ffc454'; copper='dc703d'; dark='213451'; slate='475b79'; ice='deeff8'; aqua='5bfaff'; glow='fff599'
def unit(v):return v/np.linalg.norm(v)
def circle(a):return cos(a)*X+sin(a)*Z
def part(name,p=(0,0,0),motion=None,light=False):
    global obj
    obj=(name,V(p,dtype=float),motion,light,[],[],[],[])
    parts.append(obj)
def face(c,*points,norm=None):
    _,p,_,_,pos,ns,cs,idx=obj
    k=len(pos)
    if norm is None:norm=[unit(np.cross(points[1]-points[0],points[2]-points[0]))]*len(points)
    pos.extend(V(points)-p);ns.extend(norm)
    rgb=V(list(bytes.fromhex(c)))/255
    cs.extend([np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)]*len(points))
    for j in range(2,len(points)):idx.extend([k,k+j-1,k+j])
def rod(a,b,r,c,t=None,n=10):
    a=V(a);b=V(b);d=unit(b-a);u=unit(np.cross(d,X if abs(d[0])<.9 else Y));v=np.cross(d,u)
    if t is None:t=r
    for i in range(n):
        m,l=[cos(h)*u+sin(h)*v for h in (tau*i/n,tau*(i+1)/n)]
        A,B,C,D=a+r*m,a+r*l,b+t*l,b+t*m
        if r:face(c,a,B,A)
        if t:face(c,b,D,C)
        if r*t:face(c,A,B,C,D)
        elif r:face(c,A,B,C)
        else:face(c,A,C,D)
def disk(y,h,r,c,t=None,n=16):rod(Y*y,Y*(y+h),r,c,t,n)
def ball(p,r,c,n=12):
    # Shared latitude vertices and analytic normals
    _,o,_,_,pos,ns,cs,idx=obj
    k=len(pos);m=n//2
    rgb=V(list(bytes.fromhex(c)))/255
    for j in range(m+1):
        for i in range(n):
            a=pi*j/m;d=Y*cos(a)+circle(tau*i/n)*sin(a)
            pos.append(p+d*r-o);ns.append(unit(d/r));cs.append(((rgb+.055)/1.055)**2.4)
            if j<m:
                l=k+j*n+i;h=k+j*n+(i+1)%n
                if j:idx.extend([l,h,l+n])
                if j<m-1:idx.extend([h,h+n,l+n])
def box(p,w,h,d,c,a=0):
    axes=[circle(a)*w/2,Y*h/2,circle(a+pi/2)*d/2]
    for i in range(3):
        q,u,v=axes[i:]+axes[:i]
        for s in [-1,1]:
            b=p+s*q;face(c,b-u-s*v,b+u-s*v,b+u+s*v,b-u+s*v)
def line(points,r,c,n=6):
    for a,b in zip(points,points[1:]):rod(a,b,r,c,n=n)
def save(world):
    buf=bytearray();views=[];acc=[];nodes=[];meshes=[];channels=[];samplers=[]
    def add(data,ty='VEC3',indices=False):
        a=np.array(data,dtype='<u2' if indices else '<f4')
        buf.extend(bytes(-len(buf)%4));views.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        acc.append(dict(bufferView=len(views)-1,componentType=5123 if indices else 5126,count=len(a),type=ty,min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist()))
        return len(acc)-1
    for i,(name,p,m,light,pos,ns,cs,idx) in enumerate(parts):
        unique,rev=np.unique(np.column_stack((pos,ns,cs)).round(6),axis=0,return_inverse=True)
        pos,ns,cs=np.hsplit(unique,3);idx=rev.ravel()[idx]
        assert len(pos)<65536 and np.isfinite(ns).all()
        nodes.append(dict(name=name,mesh=i,translation=p.tolist()))
        meshes.append(dict(primitives=[dict(attributes=dict(POSITION=add(pos),NORMAL=add(ns),COLOR_0=add(cs)),indices=add(idx,'SCALAR',True),material=int(light))]))
        if m:
            path,values=m
            channels.append(dict(sampler=len(samplers),target=dict(node=i,path=path)))
            samplers.append(dict(input=add(np.linspace(0,4,len(values)),'SCALAR'),output=add(values,'VEC4' if path=='rotation' else 'VEC3')))
    mats=[dict(pbrMetallicRoughness=dict(metallicFactor=.18,roughnessFactor=.48)),dict(extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(metallicFactor=0))]
    g=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,extensionsUsed=['KHR_materials_unlit'],buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=acc)
    if channels:g['animations']=[dict(name='Idle',channels=channels,samplers=samplers)]
    s=json.dumps(g,separators=(',',':'),allow_nan=False).encode();s+=b' '*(-len(s)%4);buf.extend(bytes(-len(buf)%4))
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    print(world,len(data));assert len(data)<400000
    out=Path(__file__).parent/'wahrzeichen';out.mkdir(exist_ok=True)
    (out/(world+'_wahrzeichen.glb')).write_bytes(data)
    parts.clear()
parts=[]
def start(color):
    part('Sockel')
    disk(0,.19,1.59,dark,1.54);disk(.19,.08,1.5,gold)
    disk(.27,.44,1.42,slate,1.19);disk(.71,.09,1.25,color)
    disk(.8,.19,1.36,dark,1.42);disk(.99,.06,1.4,gold)
    for i in range(8):
        a=tau*i/8;v=circle(a)
        rod(v*1.428+.29*Y,v*1.21+.69*Y,.064,gold,n=5)
        ball(v*1.43+.9*Y,.065,color,8)
def spin(axis):return 'rotation',[[*(axis*sin(a)),cos(a)] for a in np.linspace(0,pi,9)]
start(aqua)
disk(1.05,.72,.95,slate,.54)
disk(1.72,3.2,.43,dark)
for y in [1.68,1.89,4.52,4.7]:disk(y,.12,.76,gold)
for i in range(4):
    v=circle(i*pi/2)*.94
    rod(v+Y*1.05,v*.48+Y*1.8,.12,copper)
    rod(v*.49+Y*2,v*.49+Y*4.54,.06,aqua)
line([Y*(2.03+2.42*i/64)+circle(i*pi/8)*.74 for i in range(65)],.115,copper,7)
disk(4.82,.39,.39,ice,.19);ball(Y*5.31,.37,gold)
for i in range(7):
    v=circle(i*tau/7);p=Y*(5.6+.26*(i%3))+v*.81
    part('Funke'+str(i),p,('scale',[[.62+.38*cos(i*4+j*pi/2)]*3 for j in range(17)]),True)
    for d in [X,Y*1.8,Z]:
        for s in [-1,1]:rod(p,p+s*.21*d,.068,glow if i%2 else aqua,0,5)
save('funkenstadt')
start('ffa438')
for y,h,r,t,c in [(1.05,.36,1,.65,copper),(1.41,1.03,.65,.49,dark),(2.44,.14,.76,.76,gold),(2.58,.85,.7,1.76,copper),(3.43,.17,1.8,1.8,dark),(3.6,.09,1.78,1.74,gold)]:disk(y,h,r,c,t)
for i in range(12):
    v=circle(i*pi/6)
    rod(.7*v+2.56*Y,1.76*v+3.46*Y,.064,gold)
    ball(1.79*v+3.52*Y,.08,'ff812b',8)
for i in range(10):
    v=circle(i*2.4);p=3.68*Y+v*(.94 if i<7 else .35)
    part('Flamme'+str(i),p,('scale',[[1,1+.17*sin(j*pi/4+i*3),1] for j in range(17)]),True)
    h=1.16+.5*sin(i*3.4) if i<7 else 2.21
    c=['ff5029','ff9821','ffce42'][i%3]
    b=p+Y*h*.34+.13*v;d=p+Y*h*.66-.12*v
    rod(p,b,.34,c,.46,7);rod(b,d,.46,c,.24,7);rod(d,p+Y*h+.25*v,.24,c,0,7)
save('glutheim')
start('ffab36')
for s in [-1,1]:
    for t in [-1,1]:
        rod([1.13*s,1.05,.74*t],[.44*s,5.08,.32*t],.135,slate,n=6)
        for j in range(3):
            y=1.14+j*1.16
            rod([s*(1.12-.2*j),y,t*(.73-.12*j)],[-s*(.92-.2*j),y+1.16,t*(.61-.12*j)],.06,copper)
    box([0,4.88,s*.39],2.96,.29,.26,gold)
    rod([s*1.28,1.05,.74],[s*1.28,5.05,.74],.035,dark)
box([0,4.66,0],3.24,.14,1.3,dark)
p=Y*5.05+Z*.74
part('Seilrad',p,spin(Z))
for i in range(24):
    a=i*pi/12;v=X*cos(a)+Y*sin(a);w=X*cos(a+pi/12)+Y*sin(a+pi/12)
    rod(p+1.28*v,p+1.28*w,.124,copper,n=8)
    if i%3==0:rod(p,p+1.27*v,.074,gold)
rod(p-.85*Z,p+.2*Z,.28,slate);ball(p+.21*Z,.16,gold)
save('erzberg')
start('ff70de')
for s in [-1,1]:
    box([1.13*s,1.66,0],.25,1.25,.32,slate)
    box([1.13*s,1.66,.17],.09,1.23,.04,aqua)
box([0,3.55,0],3.98,2.96,.28,dark)
for y in [2.07,5.03]:box([0,y,0],4,.074,.34,gold)
part('Periodensystem',light=True)
# La and Ac in group 3, Ce-Lu and Th-Lr displaced below.
cells=[]
for j in range(7):
    for i in range(18):
        if (j==0 and i not in (0,17)) or (j in (1,2) and 2<=i<12):continue
        cells.append((i,j,['ff6777','ffbc57','56baff','82efad','fff37a','d49bff'][0 if i==0 else 1 if i==1 else 2 if i<12 else 3 if i<16 else 4 if i==16 else 5]))
for j in [7,8]:
    for i in range(3,17):cells.append((i,j+.46,'f87ec8' if j==7 else 'a684ff'))
assert len(cells)==118
for i,j,c in cells:
    for s in [-1,1]:box([s*(i-8.5)*.208,4.76-.285*j,s*.15],.181,.244,.019,c)
save('neonstadt')
start('9b7bff')
disk(1.05,.48,.86,ice,.38)
for s in [-1,1]:
    for t in [-1,1]:rod([s*.43,1.14,t*.43],[s*.43,1.8,t*.43],.061,ice)
for i in range(4):
    for j in range(4):
        for k in range(4):
            p=Y*1.79+.86*(V([i,j,k])-V([1.5,0,1.5]))
            na=(i+j+k)%2==0
            ball(p,.25 if na else .375,'9b7bff' if na else '4fd16a',8)
            for u,q in zip([i,j,k],[X,Y,Z]):
                if u<3:rod(p,p+.86*q,.032,ice,n=4)
save('kristalltal')
start(aqua)
box([0,1.2,0],3.58,.3,1.52,slate)
for s in [-1,1]:
    p=s*.91*X
    for y,h,r,c in [(1.35,.17,.752,dark),(1.52,1.37,.68,'c7e4f0' if s<0 else '358fea'),(2.89,.12,.74,ice)]:
        rod(p+y*Y,p+(y+h)*Y,r,c,n=16)
    for j in range(4):box(p+(1.78+j*.26)*Y+.68*Z,.23 if j%2 else .36,.04,.03,ice)
    box(s*1.17*X+2.68*Y,.29,1.81,.32,'8894a8' if s<0 else copper)
    box(p+1.23*Y+.77*Z,.34,.06,.04,ice)
    if s>0:box(p+1.23*Y+.77*Z,.06,.22,.04,ice)
    line([[s*1.17,3.55,0],[s*1.17,4.22,0],[s*.23,4.22,0]],.056,dark if s<0 else 'd83942')
    ball([s*1.17,4.22,0],.061,gold,8)
line([[-.59,2.8,.14],*[[.59*cos(i*pi/16),3.12+.59*sin(i*pi/16),.14] for i in range(16,-1,-1)],[.59,2.8,.14]],.123,ice,9)
disk(4.09,.34,.26,slate)
for y in [4.1,4.23,4.36]:disk(y,.06,.29,gold)
part('Lampe',light=True)
ball(Y*4.86,.51,glow,18)
for i in range(7):
    v=Y*sin(i*pi/6)+X*cos(i*pi/6)
    rod(Y*4.86+.64*v,Y*4.86+.88*v,.047,gold)
save('voltaburg')
start(aqua)
disk(1.05,.51,.98,ice,.52);disk(1.56,1.95,.32,slate,.16)
for i in range(5):disk(1.58+.24*i,.09,.55-.06*i,aqua)
p=3.63*Y
part('H2O',p,spin(Y))
ball(p,.85,'e8403a',24)
for s in [-1,1]:
    a=radians(52.25);q=p+1.81*(s*sin(a)*X-cos(a)*Y)
    rod(p,q,.145,ice);ball(q,.53,'f5f5f5',18)
save('wolkenfels')
start('cb81ff')
disk(1.05,.59,1.29,ice,1.79);disk(1.64,.15,1.84,gold)
disk(1.79,1.27,.45,slate,.24);disk(2.97,.45,.37,ice,1.03);disk(3.42,.09,1.07,gold)
disk(3.51,.64,.19,slate);ball(Y*4.17,.23,gold)
part('wasser')
disk(1.79,.035,1.74,'ffffff');disk(3.51,.035,.99,'ffffff')
for i in range(8):
    v=circle(i*pi/4)
    line([v*(.85+.68*t)+Y*(3.53+.49*t-2.2*t*t) for t in np.linspace(0,1,9)],.06,'ffffff')
    line([v*(.16+.63*t)+Y*(4.17+1.14*t-1.78*t*t) for t in np.linspace(0,1,9)],.044,'ffffff')
    ball(1.53*v+Y*1.84,[.16,.09,.16],'ffffff',8)
save('sauerbrunn')
start('efa259')
disk(1.05,.55,.88,slate,.47);disk(1.6,1.41,.2,gold,.13)
for y in [1.61,1.85,2.09,2.33]:disk(y,.09,.56-.23*(y-1.61),dark)
# Tetrahedral zigzag tilted up 48 degrees
a=radians(48);u=cos(a)*X+sin(a)*Y;v=-sin(a)*X+cos(a)*Y
part('Hexan',Y*3.47,spin(Y))
C=[]
for i in range(6):
    s=(-1)**i
    p=Y*3.47+1.007*((i-2.5)*sqrt(2/3)*u-s*v/sqrt(12))
    ball(p,.35,'2b2b2b',14)
    if i:rod(C[-1],p,.081,slate)
    C.append(p)
    hs=[-s*v/sqrt(3)+j*sqrt(2/3)*Z for j in [-1,1]]
    if i in (0,5):hs.append(s*(v/sqrt(3)-sqrt(2/3)*u))
    for h in hs:
        q=p+.74*h;rod(p,q,.061,ice);ball(q,.194,'f5f5f5',10)
save('kettenstadt')
