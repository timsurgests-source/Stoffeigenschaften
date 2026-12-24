# Tiere im Hafen: Koerper aus weich verschmolzenen Ellipsoiden und Kegeln (Abstandsfunktion -> Netz), dazu kleine Bewegungen. Schreibt tier_roh/<name>.glb,
# danach wie bei den Figuren: figuren.mjs, figuren.py ziel=tiere, packen.mjs.   Aufruf: tiere.py [name …]      Einheit Meter, y hoch, Blick nach +z
import numpy as np,json,struct,os,sys,math
from skimage.measure import marching_cubes
from multiprocessing import Pool
lin=lambda c:np.asarray(c,float)**2.2
def dreh(rx=0,ry=0,rz=0):
    a,b,c=np.radians([rx,ry,rz]);X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return Y@X@Z
def quat(rx=0,ry=0,rz=0):
    M=dreh(rx,ry,rz);w=math.sqrt(max(0,1+M[0,0]+M[1,1]+M[2,2]))/2
    if w>.05:return [(M[2,1]-M[1,2])/(4*w),(M[0,2]-M[2,0])/(4*w),(M[1,0]-M[0,1])/(4*w),w]
    v,W=np.linalg.eigh(np.array([[M[0,0]-M[1,1]-M[2,2],0,0,0],[M[1,0]+M[0,1],M[1,1]-M[0,0]-M[2,2],0,0],[M[2,0]+M[0,2],M[2,1]+M[1,2],M[2,2]-M[0,0]-M[1,1],0],[M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1],M[0,0]+M[1,1]+M[2,2]]])/3);q=W[:,3];return (q*np.sign(q[3] or 1)).tolist()
class Teil:                                                  # ein starres Teil (Knochen) mit eigenem Drehpunkt
    def __init__(s,name,ort=(0,0,0),eltern=None,fein=.005,farbig=None,weich=.006):s.n,s.o,s.e,s.h,s.f,s.w=name,np.array(ort,float),eltern,fein,farbig,weich;s.t=[];s.k=[]
    def ell(s,c,r,farbe,k=.02,rx=0,ry=0,rz=0,fin=0,sp=0):    # Ellipsoid; sp=1: auch gespiegelt
        for v in ((1,-1) if sp else (1,)):s.t.append(('e',np.array([c[0]*v,c[1],c[2]],float),np.array(r,float),dreh(rx,ry*v,rz*v),lin(farbe),k,fin))
        return s
    def keg(s,a,b,ra,rb,farbe,k=.02,fin=0,sp=0):             # Kegel mit runden Enden
        for v in ((1,-1) if sp else (1,)):s.t.append(('k',np.array([a[0]*v,*a[1:]],float),np.array([b[0]*v,*b[1:]],float),(ra,rb),lin(farbe),k,fin))
        return s
    def kugel(s,c,r,farbe,fin=7,sp=1,n=8):                   # kleine genaue Kugel (Augen)
        for v in ((1,-1) if sp else (1,)):s.k.append((np.array([c[0]*v,*c[1:]],float),np.broadcast_to(np.array(r,float),3),lin(farbe),fin,n))
        return s
    def d(s,P):
        D=np.full(len(P),9.);W=np.full(len(P),1e-12);C=np.zeros((len(P),3));fb=np.full(len(P),9.);F=np.zeros(len(P))
        for q in s.t:
            if q[0]=='e':
                p=(P-q[1])@q[3];k0=np.linalg.norm(p/q[2],axis=1);k1=np.linalg.norm(p/q[2]**2,axis=1)+1e-9;d=np.where(k0<1e-4,-q[2].min(),k0*(k0-1)/k1)
            else:
                ab=q[2]-q[1];t=np.clip((P-q[1])@ab/(ab@ab),0,1);d=np.linalg.norm(P-q[1]-t[:,None]*ab,axis=1)-(q[3][0]+(q[3][1]-q[3][0])*t)
            k=max(q[5],1e-4);h=np.clip(.5+.5*(D-d)/k,0,1);D=D*(1-h)+d*h-k*h*(1-h);w=np.exp(-np.clip(d,-.02,.2)/s.w);W+=w;C+=w[:,None]*q[4];n=d<fb;fb[n]=d[n];F[n]=q[6]
        return D,C/W[:,None],F
    def netz(s):
        V=[];N=[];C=[];F=[];I=[];n=0
        if s.t:
            lo=np.min([q[1]-q[2].max() if q[0]=='e' else np.minimum(q[1],q[2])-max(q[3]) for q in s.t],0)-3*s.h;hi=np.max([q[1]+q[2].max() if q[0]=='e' else np.maximum(q[1],q[2])+max(q[3]) for q in s.t],0)+3*s.h
            ax=[np.arange(lo[i],hi[i]+s.h,s.h) for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);sh=G.shape[:3];G=G.reshape(-1,3);D=np.concatenate([s.d(G[a:a+400000])[0] for a in range(0,len(G),400000)]).reshape(sh)
            v,i,_,_=marching_cubes(D,0,spacing=(s.h,)*3);v=v+lo;e=s.h*.6;g=np.stack([s.d(v+np.eye(3)[a]*e)[0]-s.d(v-np.eye(3)[a]*e)[0] for a in range(3)],1);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
            a=v[i];fl=np.einsum('ij,ij->i',np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),g[i].sum(1))<0;i=i.copy();i[fl]=i[fl][:,[0,2,1]];_,c,f=s.d(v)
            if s.f:c=lin(np.clip(s.f(v,g,c**(1/2.2)),0,1))
            V.append(v);N.append(g);C.append(c);F.append(f);I.append(i);n=len(v)
        for c,r,col,fin,m in s.k:
            t,p=np.meshgrid(np.linspace(0,math.pi,m-1),np.linspace(0,2*math.pi,m+1),indexing='ij');u=np.stack([np.sin(t)*np.cos(p),np.cos(t),np.sin(t)*np.sin(p)],-1).reshape(-1,3);w=m+1
            i=np.array([x for a in range(m-2) for b in range(m) for x in ([a*w+b,a*w+b+1,(a+1)*w+b],[a*w+b+1,(a+1)*w+b+1,(a+1)*w+b])]);V.append(c+u*r);N.append(u/r/np.linalg.norm(u/r,axis=1,keepdims=True));C.append(np.broadcast_to(col,u.shape));F.append(np.full(len(u),fin));I.append(i+n);n+=len(u)
        return np.concatenate(V),np.concatenate(N),np.concatenate(C),np.concatenate(F),np.concatenate(I)
def glb(name,teile,clips):                                   # clips: {Name: {(Teil, 'r'|'t'|'s'): [(Zeit, Werte), …]}}   r = Grad (x,y,z), t = Versatz, s = Groesse
    bin_=bytearray();ac=[];bv=[]
    def pack(a,typ,ct,norm=False):
        while len(bin_)%4:bin_.append(0)
        bv.append(dict(buffer=0,byteOffset=len(bin_),byteLength=a.nbytes));bin_.extend(a.tobytes());ac.append(dict(bufferView=len(bv)-1,componentType=ct,count=len(a) if a.ndim>1 or typ=='SCALAR' else len(a),type=typ,**({'normalized':True} if norm else {})));return len(ac)-1
    ix={t.n:i for i,t in enumerate(teile)};nodes=[];mesh=[];ges=0
    for t in teile:
        q=dict(name=t.n,translation=[round(float(x),5) for x in t.o]);k=[ix[u.n] for u in teile if u.e==t.n]
        if k:q['children']=k
        if t.t or t.k:
            v,n,c,f,i=t.netz();c4=np.concatenate([np.clip(c,0,1)*65535,np.full((len(c),1),65535)],1).astype(np.uint16);f4=np.zeros((len(f),4),np.uint8);f4[:,0]=f
            mesh.append(dict(primitives=[dict(attributes=dict(POSITION=pack(v.astype(np.float32),'VEC3',5126),NORMAL=pack(n.astype(np.float32),'VEC3',5126),COLOR_0=pack(c4,'VEC4',5123,True),_FINISH=pack(f4,'VEC4',5121)),indices=pack(i.astype(np.uint32).reshape(-1),'SCALAR',5125))]));q['mesh']=len(mesh)-1;ges+=len(i)
        nodes.append(q)
    an=[]
    for cn,spur in clips.items():
        S=[];K=[]
        for (tn,p),kf in spur.items():
            z=np.array([a for a,_ in kf],np.float32);w=np.array([quat(*b) if p=='r' else (teile[ix[tn]].o+np.array(b) if p=='t' else np.broadcast_to(np.maximum(b,1e-3),3)) for _,b in kf],np.float32)
            if p=='r':
                for j in range(1,len(w)):
                    if w[j]@w[j-1]<0:w[j]*=-1
            S.append(dict(input=pack(z,'SCALAR',5126),output=pack(w,'VEC4' if p=='r' else 'VEC3',5126)));K.append(dict(sampler=len(S)-1,target=dict(node=ix[tn],path={'r':'rotation','t':'translation','s':'scale'}[p])))
        an.append(dict(name=cn,samplers=S,channels=K))
    J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[i for i,t in enumerate(teile) if t.e is None])],nodes=nodes,meshes=mesh,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(bin_))],animations=an)
    j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);bin_+=b'\0'*(-len(bin_)%4);os.makedirs('tier_roh',exist_ok=True)
    open(f'tier_roh/{name}.glb','wb').write(struct.pack('<III',0x46546C67,2,20+len(j)+8+len(bin_))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bin_),0x004E4942)+bin_);print(name,'Teile',len(teile),'Dreiecke',ges)
mix=lambda a,b,t:a+(b-a)*t[...,None]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
puls=lambda x,m,b:np.clip(1-np.abs(x-m)/b,0,1)
fleck=lambda x,m,b,w=.004:np.clip((b-np.abs(x-m))/w+.5,0,1)      # weich begrenzter Streifen
def rausch(p,f):                                             # weiches Rauschen 0..1
    q=p*f;i=np.floor(q).astype(int);u=q-i;u=u*u*(3-2*u);a=0
    for k in range(8):
        o=np.array([k&1,k>>1&1,k>>2]);j=i+o;h=np.sin(j@np.array([127.1,311.7,74.7]))*43758.5453;a=a+(h-np.floor(h))*np.prod(np.where(o,u,1-u),1)
    return a
def kette(t,q,r0,r1,farbe,k=.006):                           # glatter Schlauch durch die Punkte q (Schwanz)
    q=np.array(q,float);e=np.concatenate([[2*q[0]-q[1]],q,[2*q[-1]-q[-2]]]);P=[]
    for i in range(len(q)-1):
        a,b,c,d=e[i:i+4]
        for u in np.arange(0,1,.25):P.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    P.append(q[-1]);n=len(P)-1;R=np.linspace(r0,r1,n+1)
    for i in range(n):t.keg(P[i],P[i+1],R[i],R[i+1],farbe(i/n) if callable(farbe) else farbe,k)
# ---------- Voegel: stehen mit gefalteten Fluegeln, im Flug werden die Schwingen gross und die gefalteten Fluegel klein ----------
WEISS=(.95,.95,.94)
def schwingen(pi,pa,innen,aussen,mal,fein):
    T=[]
    for n,v in (('SchwingeL',1),('SchwingeR',-1)):
        a=Teil(n,(pi[0]*v,pi[1],pi[2]),'Rumpf',fein,mal);b=Teil(n+'2',(pa[0]*v,pa[1],pa[2]),n,fein,lambda p,g,c,v=v:mal(p*np.array([v,1,1])+np.array(pa),g,c))
        for t,l in ((a,innen),(b,aussen)):
            for c,r,ry,f in l:t.ell((c[0]*v,c[1],c[2]),r,f,.012,ry=ry*v)
        T+=[a,b]
    return T
def flug(dauer,hoch,tief,neig,beine):                        # Fluegelschlag: aussen folgt der inneren Haelfte etwas spaeter
    n=9;z=[dauer*i/(n-1) for i in range(n)];w=[hoch+(tief-hoch)*(.5-.5*math.cos(2*math.pi*i/(n-1))) for i in range(n)];u=[-(hoch-tief)*.42*math.sin(2*math.pi*i/(n-1)+.5)-4 for i in range(n)];s={}
    for k,v in (('L',1),('R',-1)):s[('Schwinge'+k,'r')]=[(a,(0,0,b*v)) for a,b in zip(z,w)];s[('Schwinge'+k+'2','r')]=[(a,(0,0,-b*v)) for a,b in zip(z,u)];s[('Schwinge'+k,'s')]=[(0,1),(dauer,1)];s[('Bein'+k,'r')]=[(0,(beine,0,0)),(dauer,(beine,0,0))]
    s[('Falt','s')]=[(0,.001),(dauer,.001)];s[('Rumpf','r')]=[(0,(neig,0,0)),(dauer,(neig,0,0))];s[('Rumpf','t')]=[(a,(0,-.0009*(b-(hoch+tief)/2),0)) for a,b in zip(z,w)];s[('Kopf','r')]=[(0,(-neig*.8,0,0)),(dauer,(-neig*.8,0,0))];s[('Kopf','t')]=[(0,(0,0,0)),(dauer,(0,0,0))];return s
def stand(dauer,kopf,rumpf=((0,(0,0,0)),),kt=((0,(0,0,0)),),bl=((0,(0,0,0)),),br=((0,(0,0,0)),),rt=((0,(0,0,0)),)):
    voll=lambda k:list(k)+([(dauer,k[0][1])] if k[-1][0]<dauer else []);s={('Falt','s'):[(0,1),(dauer,1)],('Kopf','r'):voll(kopf),('Kopf','t'):voll(kt),('Rumpf','r'):voll(rumpf),('Rumpf','t'):voll(rt),('BeinL','r'):voll(bl),('BeinR','r'):voll(br)}
    for k in 'LR':s[('Schwinge'+k,'s')]=[(0,.001),(dauer,.001)];s[('Schwinge'+k,'r')]=[(0,(0,0,0)),(dauer,(0,0,0))];s[('Schwinge'+k+'2','r')]=[(0,(0,0,0)),(dauer,(0,0,0))]
    return s
def ruck(l,z=.10):                                           # ruckartige Kopfwendungen wie bei Voegeln: [(Zeit, Winkel), …]
    a=[(0,l[0][1])]
    for (t0,w0),(t1,w1) in zip(l,l[1:]):a+=[(t1,w0),(t1+z,w1)]
    return a
def moewe():
    G,S,GE,RO=(.60,.65,.70),(.07,.07,.08),(.96,.74,.16),(.85,.60,.55)
    r=Teil('Rumpf',(0,.205,0),None,.0042);r.ell((0,0,-.015),(.070,.072,.150),WEISS,rx=-10).ell((0,.012,.075),(.062,.066,.075),WEISS,.03).ell((0,-.012,-.13),(.045,.035,.08),WEISS,.03).ell((0,-.020,-.205),(.036,.009,.078),WEISS,.02,rx=-8).ell((.032,-.056,.0),(.026,.036,.030),WEISS,.02,sp=1).keg((0,.035,.092),(0,.105,.112),.047,.036,WEISS,.03)
    k=Teil('Kopf',(0,.085,.108),'Rumpf',.0032,weich=.002);k.keg((0,-.012,.0),(0,.035,.006),.037,.034,WEISS).ell((0,.050,.014),(.036,.034,.044),WEISS).ell((0,.042,.036),(.026,.025,.032),WEISS).keg((0,.044,.058),(0,.0405,.098),.0125,.0078,GE,.006,2).ell((0,.0355,.101),(.006,.0085,.006),GE,.004,fin=2).keg((0,.0335,.056),(0,.0325,.092),.0085,.0055,GE,.004,2).ell((0,.0285,.088),(.006,.005,.007),(.80,.16,.08),.002,fin=2)
    a=Teil('Eye',(0,.057,.034),'Kopf');a.kugel((.0312,0,0),(.0062,.0082,.0082),(.90,.78,.36)).kugel((.0348,0,.0008),(.0036,.0052,.0052),(.03,.03,.03)).kugel((.0378,.0026,.0028),.0013,(1,1,1),6,n=5)
    f=Teil('Falt',(0,0,0),'Rumpf',.0042,lambda p,g,c:mix(mix(c,np.array(WEISS),(puls(p[:,2]+p[:,1]*.5,-.118,.016)*(p[:,1]<.02))[:,None][:,0]),np.array(WEISS),puls(p[:,2],-.205,.008)*(c[:,0]<.3)))
    f.ell((.056,.016,-.040),(.021,.046,.130),G,.02,rx=-8,sp=1).ell((.036,.044,-.018),(.038,.028,.098),G,.03,rx=-8,sp=1).keg((.050,.006,-.13),(.012,-.004,-.262),.021,.006,S,.012,sp=1)
    mal=lambda p,g,c:mix(mix(np.where((g[:,1]<0)[:,None],np.array(WEISS)*.97,np.array(G)),np.array(WEISS),ss(-.052,-.066,p[:,2]+p[:,0]*.10)*(p[:,0]<.36)),np.array(S),ss(.40,.45,p[:,0]+p[:,2]*.3)*(1-puls(p[:,0],.575,.016)))
    s=schwingen((.045,.040,.030),(.235,.006,.022),[((.11,0,-.018),(.150,.0095,.064),-6,G),((.19,.001,-.018),(.090,.0085,.056),-4,G),((.10,.004,.022),(.15,.013,.020),-5,G)],[((.155,0,-.030),(.205,.0070,.042),14,G),((.035,.001,-.020),(.085,.0080,.054),4,G),((.10,.003,.004),(.13,.010,.016),10,G)],mal,.0042)
    b=[Teil('Bein'+n,(.032*v,.155,.0),None,.0028).keg((0,0,0),(0,-.070,-.010),.0075,.0062,RO,.004,2).keg((0,-.070,-.010),(.001*v,-.148,.004),.0062,.0056,RO,.004,2).ell((.003*v,-.1505,.030),(.023,.0045,.033),RO,.008,fin=2) for n,v in (('L',1),('R',-1))]
    glb('moewe',[r,k,a,f,*s,*b],dict(
        Idle=stand(9.0,ruck([(0,(0,0,0)),(1.6,(0,42,0)),(3.1,(4,-18,0)),(4.4,(0,-55,0)),(6.2,(8,10,8)),(7.6,(0,0,0))],.16)),
        Putz=stand(3.2,[(0,(0,0,0)),(.45,(12,136,0)),(.8,(20,142,6)),(1.1,(12,134,0)),(1.45,(22,144,6)),(1.8,(12,134,0)),(2.3,(16,140,4)),(2.75,(0,0,0))],kt=[(0,(0,0,0)),(.45,(.006,-.008,0)),(2.3,(.006,-.008,0)),(2.75,(0,0,0))]),
        Ruf=stand(2.2,[(0,(0,0,0)),(.3,(38,0,0)),(.55,(-34,0,0)),(.8,(-24,0,0)),(1.05,(-36,0,0)),(1.3,(-24,0,0)),(1.55,(-36,0,0)),(1.9,(0,0,0))],rumpf=[(0,(0,0,0)),(.3,(10,0,0)),(.6,(-6,0,0)),(1.55,(-6,0,0)),(1.9,(0,0,0))]),
        Flug=flug(.42,34,-22,10,78),Gleit=flug(3.2,13,8,4,78)))
def taube():
    G,D,H,R=(.44,.48,.55),(.20,.21,.25),(.53,.56,.62),(.74,.30,.27)
    hals=lambda p,g,c:mix(mix(c,np.array((.18,.38,.32)),puls(p[:,1],.054,.026)*.75*(p[:,2]>.0)),np.array((.42,.30,.42)),puls(p[:,1],.024,.022)*.6*(p[:,2]>.03))
    r=Teil('Rumpf',(0,.125,0),None,.0032,hals);r.ell((0,0,-.008),(.050,.050,.092),G,rx=-22).ell((0,.006,.040),(.044,.048,.048),G,.02).ell((0,-.024,-.082),(.030,.024,.050),H,.02,rx=-18).ell((0,-.046,-.140),(.024,.0065,.056),D,.012,rx=-20).ell((.022,-.046,.0),(.016,.024,.018),G,.012,sp=1).keg((0,.024,.050),(0,.080,.058),.034,.022,G,.02)
    k=Teil('Kopf',(0,.070,.056),'Rumpf',.0022,weich=.0015);k.keg((0,-.008,.0),(0,.022,.004),.0235,.019,(.36,.41,.46)).ell((0,.030,.008),(.020,.0195,.024),(.42,.47,.54)).keg((0,.027,.028),(0,.0215,.047),.0052,.0030,(.18,.18,.20),.003,2).ell((0,.0315,.031),(.0048,.0036,.0046),WEISS,.002,fin=2)
    a=Teil('Eye',(0,.034,.015),'Kopf');a.kugel((.0184,0,0),(.0030,.0050,.0050),(.86,.40,.12)).kugel((.0200,0,.0004),(.0020,.0030,.0030),(.03,.02,.02)).kugel((.0216,.0012,.0014),.0007,(1,1,1),6,n=5)
    q=lambda p:p[:,2]*.94+p[:,1]*.55
    f=Teil('Falt',(0,0,0),'Rumpf',.0032,lambda p,g,c:mix(c,np.array(D)*.8,np.clip(2.2*np.maximum(puls(q(p),-.050,.0085),puls(q(p),-.079,.0085))-.6,0,1)*(np.abs(p[:,0])>.028)));f.ell((.041,.008,-.028),(.0135,.034,.084),H,.012,rx=-20,sp=1).ell((.024,.034,-.012),(.026,.019,.062),H,.02,rx=-22,sp=1).keg((.035,-.012,-.082),(.013,-.034,-.146),.0145,.0045,D,.008,sp=1)
    mal=lambda p,g,c:mix(np.where((g[:,1]<0)[:,None],np.array((.78,.80,.83)),np.array(H)),np.array(D),np.maximum(ss(.215,.25,p[:,0]),np.maximum(puls(p[:,2],-.036,.007),puls(p[:,2],-.052,.006))*(p[:,0]<.17)*(g[:,1]>0)))
    s=schwingen((.034,.028,.020),(.125,.003,.008),[((.060,0,-.014),(.080,.0068,.048),-4,H),((.105,.001,-.012),(.050,.0060,.042),0,H)],[((.074,0,-.022),(.106,.0052,.034),17,H),((.018,.001,-.018),(.048,.0058,.041),5,H)],mal,.0032)
    b=[]
    for n,v in (('L',1),('R',-1)):
        t=Teil('Bein'+n,(.021*v,.088,.0),None,.0019).keg((0,0,0),(0,-.083,.002),.0052,.0040,R,.003,2)
        for x,z in ((-.012,.026),(0,.031),(.012,.026),(0,-.018)):t.keg((0,-.0835,.002),(x,-.0850,z),.0036,.0024,R,.003,2)
        b.append(t)
    nick=lambda n,w,d,k:stand(d,[(0,(-14*k,0,0))]+[x for i in range(n) for x in ((d*(i+.35)/n,(24,0,0)),(d*(i+.55)/n,(42,0,0)),(d*(i+.80)/n,(20,0,0)))],rumpf=[(0,(0,0,0)),(d*.12,(w,0,0)),(d*.88,(w,0,0))],kt=[(0,(0,0,0)),(d*.12,(0,-.012,.014)),(d*.88,(0,-.012,.014))])
    glb('taube',[r,k,a,f,*s,*b],dict(
        Idle=stand(7.0,ruck([(0,(0,0,0)),(.9,(0,38,0)),(1.9,(0,38,14)),(2.6,(0,-30,0)),(3.9,(6,-52,0)),(5.0,(0,14,-10)),(6.1,(0,0,0))],.08)),
        Walk=stand(.52,[(0,(4,0,0)),(.13,(-3,0,0)),(.26,(4,0,0)),(.39,(-3,0,0))],kt=[(0,(0,0,.013)),(.17,(0,.001,-.010)),(.26,(0,0,.013)),(.43,(0,.001,-.010))],rumpf=[(0,(3,3,2)),(.26,(3,-3,-2))],bl=[(0,(-30,0,0)),(.26,(30,0,0)),(.39,(-4,0,0))],br=[(0,(30,0,0)),(.13,(-4,0,0)),(.26,(-30,0,0))]),
        Pick=nick(3,34,1.9,1),Flug=flug(.19,52,-34,14,70)))
def ente(name,kopf,ring,brust,koerper,fluegel,heck,schnabel,flecken):
    fl=(lambda p,g,c:np.clip(c*(1+flecken*(np.sin(p[:,2]*210+np.sin(p[:,1]*160)*1.4)*np.cos(p[:,0]*150+p[:,1]*190)))[:,None],0,1))
    def rf(p,g,c):
        c=mix(c,np.array(fluegel)*.82,ss(.35,.8,g[:,1])*(p[:,2]<.09)*(p[:,2]>-.20));c=mix(c,np.array(brust),ss(.055,.085,p[:,2]+(p[:,1]-.03)*.25)*(p[:,1]<.105));c=fl(p,g,c)
        return mix(c,np.array(WEISS),(np.abs(p[:,1]-.112)<.007).astype(float)) if ring else c
    r=Teil('Rumpf',(0,0,0),None,.0050,rf);r.ell((0,.03,-.02),(.095,.085,.185),koerper).ell((0,.035,.11),(.075,.075,.085),koerper,.03).ell((0,.060,-.17),(.055,.044,.095),heck,.03,rx=16).ell((0,.086,-.240),(.036,.010,.055),WEISS if ring else heck,.015,rx=20).keg((0,.07,.135),(0,.150,.152),.046,.033,kopf,.025)
    if ring:r.keg((0,.092,-.205),(0,.122,-.228),.008,.006,(.05,.06,.06),.004).keg((0,.122,-.228),(0,.128,-.206),.006,.004,(.05,.06,.06),.004)
    k=Teil('Kopf',(0,.128,.150),'Rumpf',.0036,(lambda p,g,c:mix(fl(p,g,c),np.array((.20,.13,.08)),(np.abs(p[:,1]-.076)<.005)*(p[:,2]>.0)*(p[:,2]<.056)*.8)) if not ring else None,.0025);n=2 if ring else 0
    k.keg((0,-.008,.0),(0,.050,.008),.035,.036,kopf,fin=n).ell((0,.068,.016),(.036,.035,.046),kopf,fin=n).ell((0,.060,.040),(.026,.026,.030),kopf,fin=n).ell((0,.050,.084),(.0185,.0085,.034),schnabel,.008,rx=6,fin=2).ell((0,.056,.062),(.014,.012,.020),schnabel,.008,fin=2)
    a=Teil('Eye',(0,.079,.034),'Kopf');a.kugel((.0315,0,0),(.0050,.0068,.0068),(.05,.03,.02)).kugel((.0358,.0024,.0022),.0014,(1,1,1),6,n=5)
    def ff(p,g,c):
        y=p[:,1]+(p[:,2]+.105)*.2;return mix(mix(fl(p,g,c),np.array(WEISS),fleck(p[:,2],-.105,.038)*fleck(y,.042,.021)),np.array((.13,.22,.62)),fleck(p[:,2],-.105,.028)*fleck(y,.042,.0145))
    f=Teil('Falt',(0,0,0),'Rumpf',.0045,ff);f.ell((.076,.060,-.045),(.024,.044,.140),fluegel,.02,rx=6,sp=1).ell((.045,.092,-.03),(.045,.026,.125),fluegel,.03,rx=4,sp=1).keg((.062,.078,-.15),(.018,.100,-.245),.020,.006,np.array(fluegel)*.6,.012,sp=1)
    z=lambda d,kr,rr=((0,(0,0,0)),),rt=((0,(0,0,0)),):{('Kopf','r'):list(kr)+[(d,kr[0][1])],('Rumpf','r'):list(rr)+[(d,rr[0][1])],('Rumpf','t'):list(rt)+[(d,rt[0][1])]}
    glb(name,[r,k,a,f],dict(Idle=z(8.0,ruck([(0,(0,0,0)),(1.7,(0,34,0)),(3.6,(5,-26,0)),(5.6,(0,0,0))],.35)),Swim=z(1.1,[(0,(3,0,0)),(.55,(-3,0,0))],[(0,(0,2.5,1.5)),(.55,(0,-2.5,-1.5))]),
        Tauch=z(4.6,[(0,(0,0,0)),(.5,(30,0,0)),(1.0,(10,0,0)),(3.4,(10,0,0)),(3.9,(-6,0,0))],[(0,(0,0,0)),(.35,(20,0,0)),(.95,(86,0,0)),(1.5,(80,0,5)),(2.1,(88,0,-5)),(2.7,(80,0,4)),(3.3,(86,0,0)),(3.9,(8,0,0))],[(0,(0,0,0)),(.35,(0,.01,0)),(.95,(0,.015,0)),(3.3,(0,.015,0)),(3.9,(0,-.01,0))])))
def tiger(dunkel,staerke):                                   # Tigerzeichnung: Streifen quer zum Koerper, unten hell
    return lambda p,g,c:mix(c,np.array(dunkel),staerke*ss(.25,.8,np.sin(p[:,1]*92+np.sin(p[:,0]*38)*1.3+p[:,2]*34))*(c[:,2]<.62)*ss(-.6,.1,g[:,1]+.4*np.abs(g[:,0])))
def stirn(dunkel):                                           # Kopf: drei Striche auf der Stirn, zwei an den Wangen
    return lambda p,g,c:mix(c,np.array(dunkel),.8*(c[:,2]<.62)*np.maximum(ss(.35,.8,np.cos(p[:,0]*300))*(np.abs(p[:,0])<.028)*ss(.070,.082,p[:,1])*(p[:,2]>-.03)*(p[:,1]<.112),ss(.3,.8,np.sin(p[:,1]*190+1.5))*ss(.040,.050,np.abs(p[:,0]))*(p[:,1]<.062)*(p[:,2]<.045)))
def katzenkopf(pivot,F,W,P,eltern='Rumpf',schlaf=False,mal=None):
    k=Teil('Kopf',pivot,eltern,.0036,mal,.0035);k.keg((0,-.02,-.004),(0,.03,.006),.050,.048,F,.02).ell((0,.050,.010),(.057,.049,.054),F,.02).ell((.024,.031,.040),(.030,.025,.027),F,.015,sp=1).ell((.0115,.022,.064),(.0165,.0135,.0155),W,.008,sp=1).ell((0,.010,.056),(.015,.011,.014),W,.008).ell((0,.0335,.0770),(.0068,.0046,.0055),P,.002,fin=2).ell((.038,.098,.0),(.0215,.036,.0095),F,.014,rz=-13,rx=4,sp=1).ell((.0385,.095,.0078),(.0125,.025,.0050),(.86,.58,.52),.003,rz=-13,rx=4,sp=1)
    if schlaf:k.keg((.015,.0460,.0640),(.025,.0415,.0672),.0027,.0027,(.08,.05,.05),.001,sp=1).keg((.025,.0415,.0672),(.036,.0465,.0605),.0027,.0024,(.08,.05,.05),.001,sp=1);return [k]
    a=Teil('Eye',(0,.052,.0570),'Kopf');a.kugel((.0262,0,0),(.0135,.0140,.0080),(.72,.74,.24),7,n=10).kugel((.0272,0,.0062),(.0040,.0100,.0030),(.02,.02,.02),7).kugel((.0308,.0048,.0080),.0021,(1,1,1),6,n=5);return [k,a]
def katze_sitzt():
    F,W,P=(.86,.50,.20),(.96,.93,.88),(.86,.50,.46);t=tiger((.62,.28,.08),.85);r=Teil('Rumpf',(0,0,0),None,.0050,t)
    r.ell((0,.105,-.065),(.102,.102,.115),F).ell((.074,.078,-.025),(.044,.076,.092),F,.02,rx=-12,sp=1).keg((.070,.022,-.01),(.068,.019,.080),.022,.020,W,.015,sp=1).keg((0,.13,-.05),(0,.262,.022),.094,.066,F,.03).ell((0,.225,.045),(.052,.078,.052),W,.02).keg((.036,.20,.050),(.033,.035,.084),.030,.0185,F,.02,sp=1).ell((.033,.019,.100),(.0215,.0170,.030),W,.012,sp=1).keg((0,.265,.026),(0,.315,.044),.058,.050,F,.03)
    s=Teil('Schweif',(0,.040,-.150),'Rumpf',.0044,t);kette(s,[(0,0,0),(.075,-.012,-.022),(.135,-.016,.030),(.150,-.018,.100),(.118,-.019,.160),(.066,-.019,.184)],.0255,.0185,lambda u:F if u<.8 else W)
    glb('katze_sitzt',[r,*katzenkopf((0,.308,.040),F,W,P,mal=stirn((.62,.28,.08))),s],dict(Idle={('Rumpf','s'):[(0,1),(1.9,(1.012,1.004,1.02)),(3.8,1)],('Schweif','r'):[(0,(0,0,0)),(1.0,(0,5,0)),(1.35,(0,-7,0)),(1.7,(0,4,0)),(2.4,(0,0,0)),(3.8,(0,0,0))],('Kopf','r'):[(0,(0,0,0)),(1.9,(2,0,0)),(3.8,(0,0,0))]},
        Putz={('Rumpf','s'):[(0,1),(3.0,1)],('Schweif','r'):[(0,(0,0,0)),(3.0,(0,0,0))],('Kopf','r'):[(0,(0,0,0)),(.4,(40,30,10)),(.75,(50,34,12)),(1.1,(38,30,10)),(1.45,(50,34,12)),(1.8,(38,30,10)),(2.15,(50,34,12)),(2.6,(0,0,0)),(3.0,(0,0,0))]}))
def katze_schlaeft():
    F,W,P=(.36,.36,.38),(.93,.92,.90),(.80,.50,.48);t=tiger((.17,.17,.19),.8);r=Teil('Rumpf',(0,0,0),None,.0050,t)
    r.ell((0,.072,-.010),(.150,.074,.125),F).ell((.080,.074,-.030),(.082,.074,.085),F,.03).ell((-.075,.068,-.005),(.070,.066,.080),F,.03).keg((-.03,.030,.095),(-.115,.026,.100),.026,.022,W,.015).keg((.105,.030,.045),(.045,.024,.125),.026,.022,W,.015)
    s=Teil('Schweif',(.135,.035,-.030),'Rumpf',.0044,t);kette(s,[(0,0,0),(.036,-.008,.070),(.012,-.010,.140),(-.050,-.010,.180),(-.110,-.008,.186)],.0265,.0200,F)
    glb('katze_schlaeft',[r,*katzenkopf((-.045,.052,.062),F,W,P,schlaf=True,mal=stirn((.17,.17,.19))),s],dict(Idle={('Rumpf','s'):[(0,1),(1.7,(1.012,1.045,1.012)),(2.1,(1.012,1.045,1.012)),(4.6,1)],('Kopf','r'):[(0,(4,-12,14)),(1.9,(2,-12,14)),(4.6,(4,-12,14))],('Schweif','r'):[(0,(0,0,0)),(2.6,(0,0,0)),(2.9,(0,5,0)),(3.3,(0,-1,0)),(4.6,(0,0,0))]}))
def hase():
    F,W,D=(.60,.47,.33),(.90,.86,.80),(.36,.27,.19);fe=lambda p,g,c:np.clip(c*(.86+.28*rausch(p*np.array([1,1,.45]),105))[:,None],0,1)
    r=Teil('Rumpf',(0,.120,-.02),None,.0044,lambda p,g,c:mix(fe(p,g,c),np.array(W),ss(-.25,-.85,g[:,1])*.8));r.ell((0,0,-.02),(.070,.080,.122),F,rx=-14).ell((.044,-.032,-.052),(.040,.060,.068),F,.02,sp=1).ell((0,.002,.072),(.050,.056,.054),F,.03).ell((0,.012,-.146),(.024,.028,.022),W,.006)
    k=Teil('Kopf',(0,.052,.082),'Rumpf',.0034,lambda p,g,c:mix(fe(p,g,c),np.array(D),ss(.150,.185,p[:,1])),.003);k.keg((0,-.012,-.012),(0,.028,.016),.040,.036,F).ell((0,.040,.030),(.038,.038,.050),F).ell((.010,.024,.068),(.017,.016,.018),(.80,.72,.60),.008,sp=1).ell((0,.034,.0855),(.006,.0045,.005),(.62,.36,.32),.002,fin=2).ell((.019,.120,-.006),(.0145,.062,.0085),F,.010,rx=-10,rz=-9,sp=1).ell((.0195,.118,.0020),(.0085,.048,.0045),(.86,.64,.56),.002,rx=-10,rz=-9,sp=1)
    a=Teil('Eye',(0,.050,.044),'Kopf');a.kugel((.0325,0,0),(.0058,.0092,.0092),(.10,.05,.03)).kugel((.0376,.0034,.0030),.0018,(1,1,1),6,n=5)
    v=Teil('Vorn',(0,.078,.055),None,.0034,fe).keg((.021,.0,0),(.021,-.060,.016),.0165,.0105,F,.006,sp=1).ell((.021,-.069,.026),(.0110,.0090,.018),W,.006,sp=1);h=Teil('Hinten',(0,.066,-.055),None,.0036,fe).keg((.046,-.040,-.035),(.046,-.052,.050),.0150,.0125,F,.008,sp=1).ell((.046,-.055,.058),(.0135,.0105,.018),W,.006,sp=1)
    n=((0,(0,0,0)),);z=lambda d,kr=n,rr=n,rt=n,vr=n,hr=n,vt=n,ht=n:{(t,p):list(q)+([(d,q[0][1])] if q[-1][0]<d else []) for t,p,q in (('Kopf','r',kr),('Rumpf','r',rr),('Rumpf','t',rt),('Vorn','r',vr),('Hinten','r',hr),('Vorn','t',vt),('Hinten','t',ht))}
    glb('hase',[r,k,a,v,h],dict(Idle=z(6.4,ruck([(0,(0,0,0)),(1.4,(-4,24,0)),(2.8,(-6,-20,5)),(4.6,(0,0,0))],.22)),Fress=z(2.4,[(0,(44,0,0)),(.2,(48,0,0)),(.4,(44,0,0)),(.6,(48,0,0)),(.8,(44,2,0)),(1.2,(38,0,0)),(1.5,(47,-3,0)),(1.8,(43,0,0)),(2.1,(48,0,0))],[(0,(13,0,0))],[(0,(0,-.012,.006))]),
        Hop=z(.46,[(0,(6,0,0)),(.14,(-8,0,0)),(.30,(10,0,0))],[(0,(10,0,0)),(.13,(-16,0,0)),(.30,(14,0,0))],[(0,(0,-.012,0)),(.18,(0,.100,0)),(.36,(0,.010,0))],[(0,(-10,0,0)),(.10,(-55,0,0)),(.26,(-30,0,0)),(.36,(18,0,0))],[(0,(0,0,0)),(.08,(48,0,0)),(.20,(62,0,0)),(.34,(-38,0,0))],[(0,(0,0,0)),(.18,(0,.105,.012)),(.36,(0,.0,.0))],[(0,(0,0,0)),(.18,(0,.090,-.012)),(.36,(0,.012,.02))])))
def fisch():
    R,S=(.17,.31,.40),(.86,.89,.92);r=Teil('Rumpf',(0,0,0),None,.0030,lambda p,g,c:mix(mix(c,np.array(R)*.45,(np.sin(p[:,2]*230+np.sin(p[:,1]*180)*1.2)>.25)*ss(.004,.016,p[:,1])*.9),np.array((.10,.12,.14)),(np.abs(p[:,2]-.080)<.0022)*(np.abs(p[:,1])<.018)*.6),.004)
    r.ell((0,.004,.030),(.0215,.0345,.112),R,fin=2).ell((0,-.007,.034),(.0218,.0310,.106),S,.004,fin=4).ell((0,.0,-.070),(.0110,.0185,.060),R,.02,fin=2).ell((0,.034,.005),(.0024,.017,.030),R,.004,rx=20,fin=2).ell((0,-.032,-.02),(.0024,.013,.022),S,.004,rx=-20,fin=2).ell((.022,-.010,.055),(.0026,.008,.024),S,.003,rx=20,ry=-22,sp=1,fin=2)
    a=Teil('Auge',(0,.006,.112),'Rumpf');a.kugel((.0140,0,0),(.0040,.0066,.0066),(.90,.86,.62)).kugel((.0168,0,0),(.0022,.0040,.0040),(.02,.02,.02))
    f=Teil('Flosse',(0,0,-.122),'Rumpf',.0024).ell((0,.020,-.020),(.0022,.0105,.034),R,.004,rx=38,fin=2).ell((0,-.020,-.020),(.0022,.0105,.034),R,.004,rx=-38,fin=2)
    glb('fisch',[r,a,f],dict(Idle={('Rumpf','r'):[(0,(0,7,0)),(.11,(0,-7,0)),(.22,(0,7,0))],('Flosse','r'):[(0,(0,-26,0)),(.11,(0,26,0)),(.22,(0,-26,0))]}))
ALLE=dict(moewe=moewe,taube=taube,erpel=lambda:ente('erpel',(.05,.30,.17),1,(.36,.20,.13),(.70,.70,.69),(.56,.53,.50),(.10,.11,.11),(.86,.78,.22),.05),ente=lambda:ente('ente',(.60,.47,.33),0,(.56,.40,.26),(.60,.45,.31),(.50,.37,.26),(.52,.39,.27),(.84,.50,.18),.26),katze_sitzt=katze_sitzt,katze_schlaeft=katze_schlaeft,hase=hase,fisch=fisch)
def eins(n):ALLE[n]()
if __name__=='__main__':
    L=sys.argv[1:] or list(ALLE)
    with Pool(4) as p:p.map(eins,L,1)
