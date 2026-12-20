"""Generate the nine layered horizon scenes. Python 3 + NumPy. Y up, town at +Z."""
import json, struct, random
from pathlib import Path
from math import sin, cos, pi, tau
import numpy as np

out = Path(__file__).resolve().parent/'wahrzeichen'
out.mkdir(parents=True,exist_ok=True)
steel='405774'
navy='263852'
ivory='fff1c8'
white='f4ffff'
ice='8cc5df'
gold='ffbe43'
red='e94d3b'
mint='45d9c1'
blue='267baf'
pine='22796b'
lime='96ce55'
dark='151931'
wood='a25533'
orange='ff6824'
U=random.uniform

def start(world):
    global parts, name
    name=world
    random.seed(world)
    parts={'Terrain':([],[],[],[],None)}

def motion(key,p,kind,phase=0):
    global active
    active=key
    parts[key]=([],[],[],[],(p,kind,phase))

def fixed():
    global active
    active='Terrain'

fixed()
def face(pts,c):
    v,n,k,ix,_=parts[active]
    a,b,d=map(np.asarray,pts[:3])
    normal=np.cross(b-a,d-a)
    normal=normal/np.linalg.norm(normal)
    rgb=np.round(255*(np.array(list(bytes.fromhex(c)))/255.)**2.2).astype(int).tolist()+[255]
    j=len(v)
    for i in range(2,len(pts)):
        ix.extend([j,j+i-1,j+i])
    v.extend(pts)
    n.extend([normal]*len(pts))
    k.extend([rgb]*len(pts))

def loft(rows,cols):
    for i,(l,h) in enumerate(zip(rows,rows[1:])):
        c=cols[i%len(cols)]
        for j in range(len(l)):
            face([l[j-1],h[j-1],h[j],l[j]],c[j%len(c)] if isinstance(c,list) else c)
    face(rows[0],cols[0][0] if isinstance(cols[0],list) else cols[0])
    face(rows[-1][::-1],cols[-1][0] if isinstance(cols[-1],list) else cols[-1])

def lathe(x,y,z,profile,cols,n=10,s=1):
    loft([[(x+r*cos(a*tau/n),y+h,z+r*sin(a*tau/n)*s) for a in range(n)] for h,r in profile],cols)

def cyl(x,y,z,r,h,c,t=None,n=9,s=1):
    lathe(x,y,z,[(0,r),(h,r if t is None else t)],[c],n,s)

def dome(x,y,z,r,h,c,n=8):
    lathe(x,y,z,[(0,.62*r),(.26*h,r),(.63*h,.96*r),(.9*h,.65*r),(h,.25*r)],[c],n)

def box(x,y,z,w,h,d,c,top=1):
    loft([[(x+a*w*f,y+b,z+e*d*f) for a,e in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
          for b,f in [(0,1),(h,top)]],[c])

def beam(a,b,r,c,t=None,n=5):
    u=np.array(b)-np.array(a)
    v=np.cross(u,[0,1,0] if abs(u[1])<.95*np.linalg.norm(u) else [0,0,1])
    v=v/np.linalg.norm(v)
    w=np.cross(v,u)/np.linalg.norm(u)
    loft([[p+f*(v*cos(i*tau/n)+w*sin(i*tau/n)) for i in range(n)] for p,f in [(a,r),(b,t or r)]],[c])

def save():
    data=bytearray()
    g=dict(asset={'version':'2.0','generator':'Stoffmon Horizons'},meshes=[],nodes=[],scenes=[{'nodes':[]}],scene=0,
           materials=[dict(name='Farben',pbrMetallicRoughness={'metallicFactor':0,'roughnessFactor':.86})],
           accessors=[],bufferViews=[])
    def add(arr,dt='f'):
        ar=np.array(arr,dtype=dt)
        assert np.isfinite(ar).all()
        i=len(g['accessors'])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=ar.nbytes))
        data.extend(ar.tobytes())
        data.extend(bytes(-len(data)%4))
        a=dict(bufferView=i,componentType={'f':5126,'H':5123,'B':5121}[dt],count=len(ar),
               type='SCALAR' if ar.ndim==1 else 'VEC'+str(ar.shape[1]))
        if dt=='B': a['normalized']=True
        if dt=='f':
            a.update(min=ar.reshape(len(ar),-1).min(axis=0).tolist(),max=ar.reshape(len(ar),-1).max(axis=0).tolist())
        g['accessors'].append(a)
        return i
    anim=dict(name='Idle',channels=[],samplers=[])
    bounds=[]
    for i,(key,(v,n,c,ix,m)) in enumerate(parts.items()):
        node=dict(name=key,mesh=i)
        v=np.asarray(v).copy()
        v[:,1]=np.maximum(v[:,1],0)
        bounds.extend(v)
        if m:
            p,kind,ph=m
            v=v-p
            node['translation']=p
            t=np.linspace(0,1,33)
            def track(path,values):
                anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=path)))
                anim['samplers'].append(dict(input=add(t*8),output=add(values)))
            if kind=='wind':
                track('rotation',[[0,0,sin(pi*q*2),cos(pi*q*2)] for q in t])
            if kind=='float':
                track('translation',[p+np.array([.75*sin(tau*q),.68*sin(tau*q+ph),0]) for q in t])
            if kind=='flame':
                track('scale',[[1,1+.17*sin(tau*q*7+ph),1] for q in t])
            if kind=='steam':
                f=(t*2+ph)%1
                track('translation',[p+np.array([2*q*q,5*q,0]) for q in f])
                track('scale',[[max(.001,sin(pi*q))]*3 for q in f])
        attrs=dict(POSITION=add(v),NORMAL=add(n),COLOR_0=add(c,'B'))
        g['meshes'].append(dict(primitives=[dict(attributes=attrs,indices=add(ix,'H'),material=0)]))
        g['nodes'].append(node)
        g['scenes'][0]['nodes'].append(i)
    if anim['channels']:g['animations']=[anim]
    g['buffers']=[dict(byteLength=len(data))]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    raw=struct.pack('<4s4I',b'glTF',2,28+len(js)+len(data),len(js),0x4e4f534a)
    raw+=js+struct.pack('<I4s',len(data),b'BIN\0')+data
    span=np.ptp(bounds,axis=0)
    print(name,len(raw),span.round(1),len(anim['channels']))
    assert 40<=span[0]<=60 and abs(np.min(bounds,axis=0)[1])<1e-6 and len(raw)<400000
    (out/(name+'_kulisse.glb')).write_bytes(raw)

def steam(key,x,y,z,r):
    for i in range(3):
        motion(key+str(i),[x,y,z],'steam',i*11/32)
        dome(x,y-r*.6,z,r,1.3*r,white,6)
        fixed()

def plant(x,y,z,h,snow=False):
    cyl(x,y,z,.075*h,.4*h,wood,n=5)
    for i in range(2):
        cyl(x,y+(.17+i*.27)*h,z,(.26-.055*i)*h,.56*h,[pine,white if snow else '49a571'][i],.02,6)

start('funkenstadt')
for x,h,z in [(-10,14,0),(-1,20,-2),(8,12,0)]:
    lathe(x,0,z,[(0,4.9),(1,4.85),(h*.4,3.2),(h*.69,2.85),(h*.82,3.1),(h-.6,3.6),(h,3.64),(h+.04,3.23),(h-1,3)],
          [navy,'728ba3','a4bac8',red,ivory,red,ivory,steel],14)
    steam('Dampf'+str(x),x,h,z,2.8)
box(-1,0,4,23,4,5,blue)
box(-1,4,4,24,.5,6,steel)
for x in range(-11,11,2): box(x,1,6.52,1.35,2,.12,ivory)
for x in [-21,20]:
    for s in [-1,1]:
        beam((x+s*2.7,0,3),(x+s*.2,16,3),.25,steel)
    for j in range(4):
        for s in [-1,1]:
            beam((x+s*(2.7-j*.47),j*3,3),(x-s*(2.23-j*.47),j*3+3,3),.13,steel)
    for h in [11,14]:
        box(x,h,3,9,.5,.5,steel)
        for k in [-4,4]: cyl(x+k,h-.8,3,.32,.8,mint)
for h in [10.2,13.2]:
    for k in [-4,4]:
        points=[(-21+k+41*q,h-13*q*(1-q),3) for q in np.linspace(0,1,9)]
        for a,b in zip(points,points[1:]):beam(a,b,.075,navy,n=3)
save()

def mountain(x,z,r,h,snow):
    rows=[]
    for y,rad in [(0,1),(.29,.77),(.6,.44),(.8,.25),(1,.035)]:
        row=[]
        for i in range(9):
            a=i*tau/9
            rr=r*rad*U(.83,1.09)
            row.append((x+rr*cos(a)+y*r*.17,h*(y+U(-.10,.10) if 0<y<1 else y),z+.68*rr*sin(a)))
        rows.append(row)
    loft(rows,[steel,'6b81a2',ice,white] if snow else ['59485a','88636a','b28168','daa174'])

for snow in [True,False]:
    start('kristalltal' if snow else 'erzberg')
    for x,z,r,h in [(-17,0,10,14),(-9,-5,13,22),(2,-6,15,28),(14,-2,12,18),(20,1,7,10),(-1,2,10,13)]:
        mountain(x,z,r,h,snow)
    for j in range(19):
        x=U(-24,24)
        if not snow and min(abs(x-k) for k in [-15,0,16])<4:continue
        plant(x,0,U(5,9),U(2,6),snow)
    if not snow:
        for x,z in [(-15,7),(0,9),(16,7)]:
            box(x,0,z-2,5,4.3,4,dark)
            for s in [-1,1]:
                box(x+s*2.35,0,z,.65,5,1,wood)
                beam((x+s*2,3,z+.1),(x+s*.8,4.3,z+.1),.29,'e2a35a')
                box(x+s,0,z+2,.16,.29,5,steel)
            for j in range(5):box(x,0,z+j,3,.16,.4,wood)
            box(x,4.1,z,6,.83,1.25,'c67c45')
            box(x,3.5,z+.4,.49,.8,.42,gold)
    save()

start('glutheim')
for x in [-17,16]: mountain(x,-3,10,11,False)
lathe(0,0,0,[(0,20),(4,14),(11,8),(17,5),(18,4.7),(18.1,3.6),(17.3,3.5)],
      ['41354a','5e4054','813f42',red,orange,gold],16)
for j in range(7):
    a=j*tau/7+.13
    p=[]
    for y,r in [(18,4.75),(17,5),(14,6.5),(11,8),(8,10.6),(4,14),(2,17),(.5,19.5)]:
        a+=U(-.14,.14)
        p.append((r*cos(a),y,r*sin(a)))
    for l,b in zip(p,p[1:]):
        beam(l,b,.64,orange)
        beam((l[0],l[1]+.5,l[2]),(b[0],b[1]+.5,b[2]),.3,gold)
for j in range(11):
    x,z=U(-2,2),U(-2,2)
    motion('Glut'+str(j),[x,17.4,z],'flame',j)
    cyl(x,17.4,z,U(.45,1.1),U(1,4),[gold,orange][j%2],.03,7)
    fixed()
save()

start('neonstadt')
for j,(x,h) in enumerate(zip(range(-24,25,4),[8,14,11,21,15,24,17,28,21,13,18,12,8])):
    z=U(-5,3)
    c=['59ffff','ff54ae','ffdb59','998bff'][j%4]
    box(x,0,z,4.1,h,5,[navy,steel,'3b3965'][j%3])
    box(x,h,z,4.3,.5,5.25,c)
    box(x,h+.5,z,3,1.6,4,navy,.76)
    if j%2:
        cyl(x,h+2,z,.2,3,c,.04)
        dome(x,h+4.8,z,.25,.5,c)
    for s in [-1,1]:box(x+s*1.72,0,z+2.52,.17,h,.15,c)
    for k in range(1,h,2):
        box(x,k,z+2.5,2.5,.53,.14,c if k%4==1 else '6698bd')
for x in range(-21,22,6):
    h=U(3,8)
    cyl(x,0,7,3,h,steel)
    for dy in [0,-1,-2]:cyl(x,h+dy,7,3.1,.35,mint)
save()

start('voltaburg')
box(0,0,0,24,7,9,'b7b2c6')
box(0,6.8,0,24,.6,9.5,navy)
for x in range(-10,11,2):box(x,7.4,4,1.1,1,1,ivory)
box(0,0,4.6,4.3,5,.3,wood)
for x,h,z in [(-11,11,3),(11,11,3),(-6,14,-2),(6,14,-2),(0,18,-2)]:
    cyl(x,0,z,2.8,h,ivory,n=10)
    cyl(x,h-1,z,3.2,1,steel)
    cyl(x,h,z,3.6,5,'404d98',.19,10)
    dome(x,h+4.8,z,.41,.8,gold)
    for k in [-1,0,1]:
        box(x+k*1.35,h-4,z+(2.6 if not k else 2.2),.56,2,1,blue)
cyl(0,23,-2,.2,4,steel,.04)
for k in [-1,1]:beam((0,24,-2),(k,26,-2),.11,gold)
for x,h in [(-21,13),(20,16)]:
    cyl(x,0,5,.78,h,white,.36)
    motion('Rotor'+str(x),[x,h,6],'wind')
    beam((x,h,4.65),(x,h,6.55),.71,steel)
    dome(x,h-.6,6.56,.6,1.2,gold)
    for j in range(3):
        a=j*tau/3+.21
        def at(r,d=0):return (x+r*cos(a)-d*sin(a),h+r*sin(a)+d*cos(a),6)
        beam(at(0),at(1.7),.24,white,.61)
        beam(at(1.7),at(6,.5),.61,white,.22)
        beam(at(6,.5),at(7,.6),.22,red,.11)
    fixed()
save()

start('wolkenfels')
for j,(x,y,z,r) in enumerate([(-19,4,0,7),(-8,12,-4,6),(4,6,0,8),(20,8,-2,6),(-1,15,-5,2.4),(14,2,1,2.3)]):
    if y>4:motion('Insel'+str(j),[x,y,z],'float',j)
    lathe(x,y,z,[(0,.06*r),(.35*r,.61*r),(.81*r,r),(.97*r,r),(1.05*r,.8*r)],[navy,'886e76',pine,lime],9)
    for k in [-1,0,1]:plant(x+k*r*.45,y+r,z+U(-1,1),r*U(.45,.84))
    fixed()
for x in [-22,-15,8,15]:
    dome(x,0,3,3,2.1,white)
x,y,z=9,18,3
motion('Ballon',[x,y,z],'float',2)
box(x,y,z,1.68,1.4,1.68,wood)
box(x,y+1.25,z,1.8,.26,1.8,gold)
for s in [-1,1]:
    for t in [-1,1]:
        beam((x+s*.7,y+1,z+t*.7),(x+s*1.32,y+4,z+t*1.32),.077,navy)
lathe(x,y+3,z,[(0,1),(.5,1.25),(2.6,3.1),(4.5,3.8),(6.1,3.4),(7.5,2.2),(8,.7)],
      [gold]+[[red,ivory,orange,ivory]]*4+[gold],16)
fixed()
save()

start('sauerbrunn')
for x in [-22,-18,18,22]:
    plant(x,0,-1,U(7,14))
for x,w,h in [(-10,11,8),(10,11,8),(0,10,11)]:
    box(x,0,0,w,h,7,'efbf82')
    box(x,h-.3,0,w+1,.65,8,ivory)
    box(x,h+.35,0,w+1,2.6,8,pine,.55)
    for j in range(-2,3):
        box(x+j*1.95,.5,3.5,1.25,h-1.6,.25,blue)
        cyl(x+j*1.95,0,4,.3,h,ivory,n=6)
    box(x,h-.6,4,w,.8,1.1,ivory)
lathe(0,12,0,[(0,4.3),(2,4.3),(2.45,4.5),(4.8,3.5),(6,1.6),(6.5,.51)],[ivory,gold,pine,mint,pine],12)
cyl(0,18,0,.19,2,gold)
dome(0,19,0,.5,1,gold)
for i,x in enumerate([-16,-6,6,16]):
    lathe(x,0,8,[(0,5.4),(.85,5),(.89,4.6),(.98,4.5)],[steel,ivory,mint],10,.66)
    for k in range(6):
        dome(x+4.6*cos(k*1.1),0,8+3*sin(k*1.1),U(.6,1.15),U(1,1.6),steel,5)
    steam('Quelle'+str(i),x,1.8,8,1.52)
save()

start('kettenstadt')
for x,h in [(-21,12),(-16,18),(-10,10),(0,16),(7,22),(14,13),(21,15)]:
    r=U(1.5,2.55)
    cyl(x,0,0,r,h,'98a6bf')
    dome(x,h-.58,0,r,2.1,'98a6bf')
    for j in range(2,h,4):
        cyl(x,j,0,r+.25,.66,orange if j%8==2 else navy)
    for s in [-1,1]:
        box(x+.65*s,0,r,.12,h,.17,navy)
    for j in range(1,h):box(x,j,r,1.3,.085,.12,steel)
for x,h in [(-14,21),(13,19),(19,23)]:
    for i in range(6):cyl(x,h*i/6,-4,1.05,h/6,[red,ivory][i%2])
    steam('Schlot'+str(x),x,h,-4,1.8)
for i in range(3):
    beam((-24,2+i,4),(24,2+i,4),.37,[gold,blue,red][i])
    for x in [-24,24]:cyl(x,0,4,.41,i+2.2,[gold,blue,red][i])
for x in [-17,-10,5,14]:
    cyl(x,0,7,3.2,4,ivory)
    cyl(x,4,7,3.3,1,steel,.78)
    cyl(x,2,7,3.25,.44,red)
cyl(-4,0,3,1.65,23,steel,.56)
cyl(-4,22,3,1.03,1.2,red)
for i,c in enumerate([orange,gold,ivory]):
    motion('Fackel'+str(i),[-4,23,3],'flame',i)
    beam((-4,23,3+i*.58),(-2.2-.5*i,29-i*1.35,3+i*.58),1.42-.41*i,c,.08,7)
    fixed()
save()
