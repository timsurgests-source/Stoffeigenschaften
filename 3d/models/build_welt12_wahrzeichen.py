"""Landmarks, horizons and sailboats for worlds 1 and 2. Helpers adapted from build_wahrzeichen.py. Python 3 + NumPy, metres, Y up."""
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
        for path,values in (m or []):
            channels.append(dict(sampler=len(samplers),target=dict(node=i,path=path)))
            samplers.append(dict(input=add(np.linspace(0,4,len(values)),'SCALAR'),output=add(values,'VEC4' if path=='rotation' else 'VEC3')))
    mats=[dict(pbrMetallicRoughness=dict(metallicFactor=.18,roughnessFactor=.48)),dict(extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(metallicFactor=0))]
    mats.append(dict(name='Glass',alphaMode='BLEND',doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,.20],metallicFactor=.03,roughnessFactor=.14)))
    g=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,extensionsUsed=['KHR_materials_unlit'],buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=acc)
    if channels:g['animations']=[dict(name='Idle',channels=channels,samplers=samplers)]
    s=json.dumps(g,separators=(',',':'),allow_nan=False).encode();s+=b' '*(-len(s)%4);buf.extend(bytes(-len(buf)%4))
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    print(world,len(data));assert len(data)<400000
    out=Path(__file__).parent/'wahrzeichen';out.mkdir(exist_ok=True)
    (out/(world+'.glb')).write_bytes(data)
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
import random
rng=random.Random(44)
sea='087c9d'; blue='2064ac'; teal='0bc6bb'; snow='fff9e6'; red='e74737'; brass='ae542d'; mint='87eab1'
T=np.linspace(0,1,49)
def beam(x,y,z,r,h,c,t=None,n=10):
    rod((x,y,z),(x,y+h,z),r,c,t,n)
def band(x,y,z,r,w,c,n=18):
    line([V([x,y,z])+circle(tau*i/n)*r for i in range(n+1)],w,c,5)
def drift(name,p,r,c,fn,phase=0,cycles=2,lit=True):
    # Hide reset between two successive zero-size samples.
    f=[(i*cycles+phase)%48/48 for i in range(49)]
    motion=[('translation',[fn(q) for q in f]),
            ('scale',[[max(.0001,min(1,q*9,(1-q-cycles/48)*9))]*3 for q in f])]
    part(name,p,motion,lit)
    ball(V(p),r,c,8)
def bubbles(prefix,x,y,z,h,count,spread):
    for j in range(count):
        a=j*2.4
        def at(q):return [x+spread*cos(a+q)*(1-.66*q),y+h*q,z+spread*sin(a+q)*(1-.66*q)]
        drift(prefix+str(j),at(0),.044+.014*(j%3),'adffff',at,2*j*5)
def glass(name):
    part(name,light=2)
def flask():
    start(teal)
    disk(1.05,.14,1.31,sea,1.2)
    disk(1.19,.12,1.2,ice,1.14)
    disk(1.31,.11,1.14,gold,1.21)
    # Sea-green contents with a bright meniscus.
    disk(1.42,.22,1.09,sea,1.13,32)
    disk(1.64,.86,1.13,teal,.774,32)
    disk(2.5,.047,.774,aqua,.755,32)
    for i in range(6):
        y=2.68+i*.155
        x=1.19-(y-1.64)*.427
        rod((0,y,x),(.27 if i%2==0 else .15,y,x-.02),.019,ice,n=6)
    for a in [.91,2.38,4.23,5.51]:
        rod(circle(a)*1.2+1.64*Y,circle(a)*.41+3.46*Y,.021,ice,n=5)
    for y,r,h,c in [(1.42,1.225,.07,sea),(3.46,.445,.1,sea),(3.56,.441,.047,gold),(4.33,.487,.1,ice),(4.43,.47,.045,gold)]:
        disk(y,h,r,c,n=24)
    disk(4.475,.045,.36,sea,n=20)
    # Four framed medallions. The local Z direction is outward.
    for j in range(4):
        a=j*pi/2
        def pt(x,y,d=0):return Y*(.705+y)+circle(a+pi/2)*(1.53+d)+circle(a)*x
        def tile(x,y,z,w,h,d,c):box(pt(x,y,z),w,h,d,c,a)
        rod(pt(0,0,-.31),pt(0,0,-.05),.509,gold,n=20)
        rod(pt(0,0,-.05),pt(0,0),.452,dark,n=20)
        if j==0:
            ball(pt(0,-.206,.05),V([.315,.058,.17]),aqua)
            tile(-.04,.037,.105,.357,.36,.19,'6ecdf8')
            tile(-.04,.192,.21,.356,.049,.02,ice)
            tile(-.171,.071,.21,.043,.175,.02,ice)
            ball(pt(.226,-.063,.104),V([.047,.082,.05]),aqua,8)
        if j==1:
            tile(0,-.132,.058,.368,.245,.097,teal)
            for s in [-1,1]:
                rod(pt(s*.183,-.25,.12),pt(s*.24,.133,.12),.024,ice,n=6)
            rod(pt(-.18,-.25,.12),pt(.18,-.25,.12),.023,ice,n=6)
            tile(-.039,.176,.108,.16,.16,.149,snow)
            for i in range(5):tile(.098*sin(i*3.8),.048-i*.05,.143,.05-i*.006,.044-i*.006,.033,snow)
        if j==2:
            tile(0,-.178,.08,.17,.182,.142,slate)
            for y in [-.24,-.18,-.12]:tile(0,y,.163,.185,.022,.03,ice)
            ball(pt(0,.087,.11),.205,copper)
            for i in range(5):
                h=.21+i*.67
                rod(pt(.263*cos(h),.073+.25*sin(h),.07),pt(.316*cos(h),.073+.316*sin(h),.07),.016,gold,n=5)
            f=pt(0,.087,.158)
            part('Leitfaehigkeit',f,[('scale',[[.94+.045*sin(tau*5*q)+.015*cos(tau*13*q)]*3 for q in T])],True)
            ball(f,.206,glow)
            part('Magnetrahmen')
        if j==3:
            line([pt(.192*cos(i*pi/10),-.045-.192*sin(i*pi/10),.095) for i in range(11)],.074,red)
            for s in [-1,1]:
                tile(.192*s,.044,.095,.15,.207,.142,red if s==1 else blue)
                tile(.192*s,.205,.095,.15,.111,.142,ice)
    glass('Erlenmeyer')
    disk(1.49,.15,1.197,aqua,n=32)
    disk(1.64,1.83,1.197,aqua,.407,32)
    disk(3.47,.86,.407,aqua,n=24)
    bubbles('Blase',0,2.55,0,1.62,9,.49)
    for j in range(8):
        def at(q):return (1.145-.36*q)*circle(j*pi/4+.063*sin(tau*q))+(1.635+.89*q)*Y
        drift('Sprudel'+str(j),at(0),.061+.014*(j%3),'f6ffff',at,6*j)

    save('kolbenhausen_wahrzeichen')
def fountain():
    start(aqua)
    disk(1.05,.15,1.729,sea,1.79,32)
    disk(1.2,.1,1.78,teal,n=32)
    band(0,1.3,0,1.735,.061,gold,24)
    for x,z,r in [(-1,.37,.548),(.11,-.57,.711),(.95,.43,.592),(1.24,-.43,.384)]:
        beam(x,1.25,z,r,.176,dark,r*.93)
        beam(x,1.426,z,r*.93,.069,ice)
    # Porcelain funnel with a paper liner and retained solids.
    x,z=-1,.37
    beam(-1.41,1.49,.15,.046,1.82,brass)
    rod((-1.41,2.85,.15),(-1,2.85,.37),.038,gold)
    beam(x,1.495,z,.315,.226,blue,.33)
    beam(x,1.72,z,.328,.04,aqua)
    band(x,2.027,z,.339,.022,ice,12)
    beam(x,2.41,z,.068,.313,ice)
    beam(x,2.72,z,.072,.6,ice,.497,16)
    beam(x,3.32,z,.499,.108,snow,.546,16)
    beam(x,3.428,z,.488,.018,'ba8758',n=16)
    for i in range(12):
        ball(V([x+.326*cos(i*2.4),3.459,z+.315*sin(i*2.4)]),.058+(i%3)*.016,brass if i%2 else slate,8)
    # Distillation flask, heat source, ascending vapour path, downward condenser.
    x,z=.11,-.57
    beam(x,1.495,z,.449,.412,slate,.39)
    beam(x,1.91,z,.42,.099,gold)
    beam(x,2.009,z,.31,.173,copper,.26)
    for (y,r),(top,t) in zip([(2.18,.065),(2.28,.302),(2.48,.493),(2.61,.547)],[(2.28,.302),(2.48,.493),(2.61,.547),(2.71,.568)]):
        beam(x,y,z,r,top-y,blue,t,20)
    beam(x,2.71,z,.568,.028,aqua)
    for y in [3.19,3.91]:beam(x,y,z,.218,.088,gold)
    beam(x,4.02,z,.195,.16,brass,.222)
    A=V([x,3.984,z]);B=V([1.24,3.208,-.43])
    vec=B-A
    for q in [.16,.83]:
        P=A+vec*q
        rod(P-.037*unit(vec),P+.037*unit(vec),.19,gold,n=12)
        rod(P,P+V([.098,.257,0]),.054,sea)
    rod(B,B-.252*Y,.083,ice)
    beam(1.24,1.495,-.43,.278,.365,teal,.314)
    beam(1.24,1.86,-.43,.31,.032,aqua)
    band(1.24,2.36,-.43,.32,.022,ice,12)
    # Evaporation pan with exposed salt.
    x,z=.95,.43
    beam(x,1.495,z,.332,.42,slate,.248)
    beam(x,1.92,z,.27,.078,copper)
    beam(x,1.998,z,.292,.191,gold,.57,16)
    beam(x,2.19,z,.55,.044,snow,n=16)
    beam(x,2.234,z,.504,.014,aqua,n=16)
    for i in range(14):
        d=.097*sqrt(i)
        box(V([x+d*cos(i*2.4),2.279+.087*(i%3),z+d*sin(i*2.4)]),.126,.15,.137,ice if i%3==0 else snow,i)
    glass('Gefaesse')
    beam(-1,1.5,.37,.32,.531,aqua,.344)
    beam(1.24,1.5,-.43,.303,.86,aqua,.326)
    ball(V([.11,2.776,-.57]),.61,aqua,20)
    beam(.11,3.19,-.57,.189,.842,ice)
    rod(A,B,.081,ice)
    rod(A+.16*vec,A+.83*vec,.169,aqua,n=16)
    for j in range(4):
        drift('Dampf'+str(j),A,.058,snow,lambda q:A-(1-q)*1.245*Y,12*j)
    for j in range(3):
        drift('Kondensation'+str(j),A,.051,aqua,lambda q:A+vec*q,16*j)
    for j,(x,z,y,h) in enumerate([(-1,.37,2.41,.655),(1.24,-.43,2.956,1.065)]):
        p=V([x,y,z])
        drift(['Filtrat','Destillat'][j],p,V([.046,.078,.046]),aqua,lambda q:p-h*q*q*Y,0,4)
    for j in range(4):
        p=V([.95+.19*cos(j*2),2.414,.43+.15*sin(j*2)])
        drift('Schwaden'+str(j),p,V([.071,.11,.08]),ice,lambda q:p+q*Y+.094*sin(6*q)*X,12*j,1,False)
    save('salzhafen_wahrzeichen')
flask()
fountain()
def hills():
    part('Talwald')
    for i,(x,z,r,h) in enumerate([(-17,-3,10,6),(15,-4,12,7),(-6,-5,9,4),(5,-4,8,3),(-17,1,7,3),(13,1,9,3.8),(0,1,11,2)]):
        beam(x,0,z,r,h*.4,['32896c','5da657','80b758'][i%3],.81*r,12)
        beam(x,h*.4,z,.81*r,.43*h,'78b956',r*.48,12)
        beam(x,h*.83,z,.48*r,.17*h,'a5d663',r*.18,12)
    for i in range(53):
        x=rng.uniform(-23,23)
        if abs(x+10)<2 or abs(x-10)<2:continue
        z=rng.uniform(3.1,5.7)
        y=max(0,(1-abs(abs(x)-15)/9)*2.56)
        h=rng.uniform(2,4.35)
        beam(x,0,z,.16,y+h*.48,brass,n=5)
        for k in range(2):
            beam(x,y+h*(.22+.27*k),z,h*(.293-.061*k),h*.58,['177663','43a467'][k],.018,6)
    # Church with clock on the skyline.
    x=-10
    box(V([x,4.67,1]),2.32,6.65,2.13,snow)
    box(V([x,7.88,1]),2.57,.29,2.45,gold)
    beam(x,8.02,1,1.93,4.16,sea,.06,4)
    ball(V([x,12.24,1]),.227,gold,8)
    rod((x,6.68,2.06),(x,6.68,2.22),.795,dark,n=12)
    rod((x,6.68,2.22),(x,6.68,2.26),.65,snow,n=12)
    line([(x,7.2,2.32),(x,6.68,2.32),(x+.36,6.53,2.32)],.068,dark)
    for j in [-1,1]:
        box(V([x+j*.48,4.93,2.084]),.346,1.28,.074,sea)
    # Turbine, one revolution per Idle cycle.
    beam(10,1,1,.49,9.3,ice,.172)
    rod((10,10.3,1),(10,10.3,2),.34,ice)
    p=V([10.,10.3,2.1])
    part('Windrad',p,[spin(Z)])
    for i in range(3):
        q=V([cos(i*tau/3),sin(i*tau/3),0])
        rod(p,p+q*1.05,.121,ice,.32,6)
        rod(p+q*1.05,p+q*4.29,.32,snow,.122,6)
        rod(p+q*4.29,p+q*4.76,.122,red,.062,6)
    ball(p,.473,sea)
    save('kolbenhausen_kulisse')
def coast():
    part('Salzklippen')
    for i in range(16):
        x=-23.0+i*3.1
        z=rng.uniform(-3,0)
        h=2+5*(abs(x)/23)**2+rng.random()*2
        r=rng.uniform(3.5,4.66)
        beam(x,0,z,r,.61*h,slate,.843*r,7)
        beam(x,.61*h,z,.843*r,.36*h,'8098ac',.72*r,7)
        beam(x,.97*h,z,.72*r,.057*h,'539981',.69*r,7)
    for i in range(11):
        x=-23+4.62*i
        beam(x,0,3.38,3.62,1.91,'8c9fb1',2.93,7)
    for x,z,h in [(10,2,7),(14,2,8.96),(19,3,7.7),(16,5.4,5.3),(11,6.2,4.43)]:
        beam(x,0,z,h*.68,1.8+h*.55,'bbdeee',h*.37,9)
        beam(x,1.8+h*.55,z,h*.37,h*.45,snow,.31,9)
    box(V([-6,4.61,4]),17,5.75,2.4,'633f3c')
    for i in range(10):
        x=-14.1+1.8*i
        box(V([x,4.78,5.27]),.29,6.19,.44,'b87847')
        rod((x,1.87,6.68),(x,7.68,5.28),.122,brass,n=5)
        for j in range(2):
            box(V([x+.51+.45*j,4.78,5.21]),.059,5.39,.082,'70bebc')
    for y in [2.14,4.67,7.28]:
        box(V([-6,y,5.61]),17.64,.261,.49,'df9b53')
    for j in [-1,1]:
        rod((-15,7.61,4+j*1.2),(3,7.61,4+j*1.2),.34,sea,n=6)
    box(V([-6,7.77,4]),18,.39,3.66,sea)
    box(V([-6,8.081,4]),17.6,.27,2.34,teal)
    box(V([-6,1.986,6.31]),17.64,.19,1.64,aqua)
    save('salzhafen_kulisse')
def boats():
    for i,(x,z,s,c) in enumerate([(-4.3,-1.7,.77,red),(0,.2,1.,sea),(4.38,-2.52,.68,gold)]):
        p=V([x,.271*s,z])
        phase=i*2*pi/3
        angles=[.072*(sin(tau*q+phase)-sin(phase)) for q in T]
        part('Segler'+str(i+1),p,[('rotation',[[sin(h/2),0,0,cos(h/2)] for h in angles]),
                                  ('translation',[p+.04*s*Y*(1-cos(tau*q)) for q in T])])
        def at(a,b,d=0):return p+s*V([a,b-.271,d])
        # Tapered hull with a raised bow and cream gunwale.
        def rim(y,width,length):
            return [at(a*length,y+(.093 if a==1 else 0),b*width) for a,b in [(-.93,-.62),(-.38,-1),(.48,-.86),(1,0),(.48,.86),(-.38,1),(-.93,.62)]]
        rings=[rim(0,.27,1.06),rim(.429,.536,1.526),rim(.502,.54,1.55)]
        for a,b,col in zip(rings,rings[1:],[c,snow]):
            for j in range(7):face(col,a[j-1],b[j-1],b[j],a[j])
        face(dark,*rings[0]);face('d19651',*rings[-1][::-1])
        rod(at(0,.43),at(0,3.49),.042*s,brass)
        rod(at(-1.16,.83),at(1.02,.83),.032*s,brass)
        for side in [-1,1]:
            for j in range(5):
                def sail(k,top):
                    q=k/5
                    return at(side*(.063+1.024*q),(.91+(1-q)*(2.24 if side<0 else 1.74)) if top else .837,.216*sin(pi*q))
                pts=[sail(j,0),sail(j+1,0),sail(j+1,1),sail(j,1)]
                for seq in [pts,pts[::-1]]:face(c if j==3 and side<0 else snow,*seq)
        flag=[at(0,3.46),at(-.68,3.34),at(0,3.175)]
        face(red,*flag);face(red,*flag[::-1])
        for j in [-1,1]:
            ball(at(-.76,.557,.434*j),.104*s,ice,8)
    save('salzhafen_schiffe')
hills()
coast()
boats()
